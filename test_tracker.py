import unittest
import os
import tempfile
import json
import sqlite3
import csv
from tracker import parse_charger_data, get_status_badge, format_telegram_alert, save_to_csv, save_to_sqlite

SAMPLE_HTML = r'''
<html>
<body>
<script>self.__next_f.push([1,"...\"station_name\":\"UK | Rudrapur | Hotel Rudra Continental\"...\"plugin_details\":[{\"charger_id\":57137,\"price\":22,\"connectors\":[{\"display_id\":1,\"connector_id\":16348,\"connector_type\":\"CCS-2\",\"availability\":true,\"connector_status\":\"available\",\"error_message\":\"Faulted\"},{\"display_id\":2,\"connector_id\":16349,\"connector_type\":\"CCS-2\",\"availability\":false,\"connector_status\":\"charging\",\"error_message\":\"Charging\"}],\"type\":\"DC\",\"power_rating\":120,\"charger_name\":\"TCZ UK | Rudrapur | Hotel Rudra Continental 1\",\"last_used_on\":\"10/11/2026\"}],\"review_stats\":{}..."])</script>
</body>
</html>
'''

class TestTracker(unittest.TestCase):

    def test_parse_charger_data(self):
        record = parse_charger_data(SAMPLE_HTML)
        self.assertEqual(record["station_id"], "8632")
        self.assertEqual(record["station_name"], "UK | Rudrapur | Hotel Rudra Continental")
        self.assertEqual(record["charger_name"], "TCZ UK | Rudrapur | Hotel Rudra Continental 1")
        self.assertEqual(record["power_kw"], 120)
        self.assertEqual(record["charger_type"], "DC")
        self.assertEqual(record["connector_1_status"], "available")
        self.assertTrue(record["connector_1_available"])
        self.assertEqual(record["connector_2_status"], "charging")
        self.assertFalse(record["connector_2_available"])

    def test_get_status_badge(self):
        self.assertIn("Available", get_status_badge("available", True))
        self.assertIn("Charging", get_status_badge("charging", False))
        self.assertIn("Preparing", get_status_badge("preparing", False))
        self.assertIn("Faulted", get_status_badge("faulted", False))

    def test_format_telegram_alert(self):
        record = parse_charger_data(SAMPLE_HTML)
        msg = format_telegram_alert(record, is_status_change=True, prev_state={"connector_1_status": "charging", "connector_2_status": "available"})
        self.assertIn("EV CHARGER STATUS CHANGED", msg)
        self.assertIn("Connector 1", msg)
        self.assertIn("Connector 2", msg)
        self.assertIn("Available", msg)
        self.assertIn("Charging", msg)

    def test_csv_and_sqlite_export(self):
        record = parse_charger_data(SAMPLE_HTML)
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "test.csv")
            db_path = os.path.join(tmpdir, "test.db")

            save_to_csv(record, csv_path)
            self.assertTrue(os.path.exists(csv_path))

            with open(csv_path, "r", encoding="utf-8") as f:
                reader = list(csv.DictReader(f))
                self.assertEqual(len(reader), 1)
                self.assertEqual(reader[0]["connector_1_status"], "available")
                self.assertEqual(reader[0]["connector_2_status"], "charging")

            save_to_sqlite(record, db_path)
            self.assertTrue(os.path.exists(db_path))

            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT connector_1_status, connector_2_status FROM charger_logs")
            rows = cursor.fetchall()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0], ("available", "charging"))
            conn.close()

if __name__ == "__main__":
    unittest.main()
