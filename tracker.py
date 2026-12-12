#!/usr/bin/env python3
"""
Statiq EV Charger Tracker
Tracks live status of Connector 1 and Connector 2 for TCZ UK | Haldwani
(Fortune Walkway Mall, Station ID: 8544) every 15 minutes.
Logs to CSV, SQLite, and sends Telegram alerts.
"""

import os
import sys
import re
import json
import csv
import sqlite3
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta

# Configuration
#DEFAULT_URL = "https://www.statiq.in/uk-haldwani-fortune-walkway-mall-ev-charging-station-id-8544?longLat=79.535851,29.245348"
DEFAULT_URL = "https://www.statiq.in/id-3ob5cv-hp-national-fuels-ev-charging-station-id-12786?longLat=79.522918,29.208959"


URL = os.getenv("STATIQ_URL", "").strip() or DEFAULT_URL

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CSV_FILE = os.getenv("CSV_PATH", os.path.join(DATA_DIR, "ev_charger_status.csv"))
DB_FILE = os.getenv("DB_PATH", os.path.join(DATA_DIR, "ev_charger_status.db"))
STATE_FILE = os.getenv("STATE_PATH", os.path.join(DATA_DIR, "last_state.json"))

# Telegram settings
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
NOTIFY_MODE = os.getenv("NOTIFY_MODE", "ALWAYS").upper()

# Timezone: IST (UTC+5:30)
IST_OFFSET = timedelta(hours=5, minutes=30)
IST_TZ = timezone(IST_OFFSET, name="IST")


def fetch_html(url: str, retries: int = 3, timeout: int = 20) -> str:
    """Fetch webpage HTML with retry logic."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    req = urllib.request.Request(url, headers=headers)
    
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="ignore")
        except Exception as e:
            last_err = e
            print(f"[Attempt {attempt}/{retries}] Error fetching {url}: {e}")
    raise RuntimeError(f"Failed to fetch {url} after {retries} attempts: {last_err}")


def parse_charger_data(html: str) -> dict:
    """Extract charger & connector details from Next.js RSC payload."""
    plugin_match = re.search(r'\\\"plugin_details\\\":\s*(\[.*?\])\s*,\s*\\\"review_stats\\\"', html)
    if not plugin_match:
        plugin_match = re.search(r'\"plugin_details\":\s*(\[.*?\])\s*,\s*\"review_stats\"', html)
        
    if not plugin_match:
        raise ValueError("Could not extract plugin_details from the Statiq page.")

    raw_json = plugin_match.group(1).replace(r'\"', '"').replace(r'\/', '/')
    plugins = json.loads(raw_json)

    name_match = re.search(r'\\\"station_name\\\":\\\"(.*?)\\\"', html)
    station_name = name_match.group(1) if name_match else "UK | Rudrapur | Hotel Rudra Continental"

    id_match = re.search(r'\\\"id\\\":(\d+)', html)
    station_id = id_match.group(1) if id_match else "8632"

    now_utc = datetime.now(timezone.utc)
    now_ist = now_utc.astimezone(IST_TZ)

    record = {
        "timestamp_utc": now_utc.strftime("%Y-%m-%d %H:%M:%SZ"),
        "timestamp_ist": now_ist.strftime("%Y-%m-%d %H:%M:%S IST"),
        "station_id": station_id,
        "station_name": station_name,
        "charger_name": "",
        "power_kw": 0,
        "charger_type": "",
        "last_used_on": "",
        "connector_1_id": "",
        "connector_1_type": "",
        "connector_1_status": "unknown",
        "connector_1_available": False,
        "connector_1_message": "",
        "connector_2_id": "",
        "connector_2_type": "",
        "connector_2_status": "unknown",
        "connector_2_available": False,
        "connector_2_message": ""
    }

    if plugins:
        first_plugin = plugins[0]
        record["charger_name"] = first_plugin.get("charger_name", "TCZ UK | Rudrapur | Hotel Rudra Continental 1")
        record["power_kw"] = first_plugin.get("power_rating", 120)
        record["charger_type"] = first_plugin.get("type", "DC")
        record["last_used_on"] = first_plugin.get("last_used_on", "")

        for conn in first_plugin.get("connectors", []):
            display_id = conn.get("display_id")
            if display_id == 1:
                record["connector_1_id"] = str(conn.get("connector_id", ""))
                record["connector_1_type"] = conn.get("connector_type", "")
                record["connector_1_status"] = conn.get("connector_status", "unknown").lower()
                record["connector_1_available"] = bool(conn.get("availability", False))
                record["connector_1_message"] = conn.get("error_message", "")
            elif display_id == 2:
                record["connector_2_id"] = str(conn.get("connector_id", ""))
                record["connector_2_type"] = conn.get("connector_type", "")
                record["connector_2_status"] = conn.get("connector_status", "unknown").lower()
                record["connector_2_available"] = bool(conn.get("availability", False))
                record["connector_2_message"] = conn.get("error_message", "")

    return record


def save_to_csv(record: dict, csv_path: str):
    """Append the record to a CSV file (creates with headers if new)."""
    os.makedirs(os.path.dirname(os.path.abspath(csv_path)), exist_ok=True)
    file_exists = os.path.isfile(csv_path)

    fieldnames = [
        "timestamp_utc",
        "timestamp_ist",
        "station_id",
        "station_name",
        "charger_name",
        "power_kw",
        "charger_type",
        "connector_1_id",
        "connector_1_type",
        "connector_1_status",
        "connector_1_available",
        "connector_1_message",
        "connector_2_id",
        "connector_2_type",
        "connector_2_status",
        "connector_2_available",
        "connector_2_message",
        "last_used_on"
    ]

    with open(csv_path, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(record)
    print(f"Recorded into CSV: {csv_path}")


def save_to_sqlite(record: dict, db_path: str):
    """Save record into SQLite database."""
    try:
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS charger_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp_utc TEXT,
                timestamp_ist TEXT,
                station_id TEXT,
                station_name TEXT,
                charger_name TEXT,
                power_kw REAL,
                charger_type TEXT,
                connector_1_id TEXT,
                connector_1_type TEXT,
                connector_1_status TEXT,
                connector_1_available INTEGER,
                connector_1_message TEXT,
                connector_2_id TEXT,
                connector_2_type TEXT,
                connector_2_status TEXT,
                connector_2_available INTEGER,
                connector_2_message TEXT,
                last_used_on TEXT
            )
        """)

        cursor.execute("""
            INSERT INTO charger_logs (
                timestamp_utc, timestamp_ist, station_id, station_name, charger_name,
                power_kw, charger_type,
                connector_1_id, connector_1_type, connector_1_status, connector_1_available, connector_1_message,
                connector_2_id, connector_2_type, connector_2_status, connector_2_available, connector_2_message,
                last_used_on
            ) VALUES (
                :timestamp_utc, :timestamp_ist, :station_id, :station_name, :charger_name,
                :power_kw, :charger_type,
                :connector_1_id, :connector_1_type, :connector_1_status, :connector_1_available, :connector_1_message,
                :connector_2_id, :connector_2_type, :connector_2_status, :connector_2_available, :connector_2_message,
                :last_used_on
            )
        """, record)

        conn.commit()
        conn.close()
        print(f"Recorded into SQLite DB: {db_path}")
    except Exception as e:
        print(f"Notice: SQLite DB write skipped/warning: {e}")


def get_status_badge(status: str, available: bool) -> str:
    """Format status with clear emoji badge."""
    status_lower = status.lower()
    if "avail" in status_lower or (available and "prep" not in status_lower):
        return "🟢 Available"
    elif "charg" in status_lower:
        return "⚡ Charging"
    elif "prep" in status_lower:
        return "🟡 Preparing"
    elif "fault" in status_lower or "offline" in status_lower or "error" in status_lower:
        return f"🔴 {status.capitalize()}"
    return f"⚪ {status.capitalize()}"


def check_and_update_state(record: dict, state_file: str) -> tuple[bool, dict]:
    """
    Checks if connector status has changed since last run.
    Returns (has_changed, last_state).
    """
    os.makedirs(os.path.dirname(os.path.abspath(state_file)), exist_ok=True)
    last_state = {}
    if os.path.isfile(state_file):
        try:
            with open(state_file, "r", encoding="utf-8") as f:
                last_state = json.load(f)
        except Exception as e:
            print(f"Warning: could not read {state_file}: {e}")

    c1_curr = record["connector_1_status"]
    c2_curr = record["connector_2_status"]
    c1_prev = last_state.get("connector_1_status")
    c2_prev = last_state.get("connector_2_status")

    has_changed = (c1_curr != c1_prev) or (c2_curr != c2_prev)

    new_state = {
        "timestamp_ist": record["timestamp_ist"],
        "connector_1_status": c1_curr,
        "connector_1_available": record["connector_1_available"],
        "connector_2_status": c2_curr,
        "connector_2_available": record["connector_2_available"],
    }
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(new_state, f, indent=2)

    return has_changed, last_state


def send_telegram_message(token: str, chat_id: str, text: str) -> bool:
    """Send alert via Telegram Bot API with detailed diagnostics."""
    if not token:
        print("⚠️ TELEGRAM_BOT_TOKEN is empty! Please check GitHub Secrets.")
        return False
    if not chat_id:
        print("⚠️ TELEGRAM_CHAT_ID is empty! Please check GitHub Secrets.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"✅ Telegram notification sent successfully to chat_id={chat_id}!")
            return True
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        print(f"❌ Telegram API HTTP Error {e.code}: {err_body}")
        if e.code == 403:
            print("💡 TIP: If you see 'bot can't initiate conversation', open your bot in Telegram and tap /start first!")
        elif e.code == 400:
            print("💡 TIP: Verify your TELEGRAM_CHAT_ID is correct (numeric ID from @userinfobot).")
        return False
    except Exception as e:
        print(f"❌ Error sending Telegram notification: {e}")
        return False


def format_telegram_alert(record: dict, is_status_change: bool, prev_state: dict) -> str:
    """Build an informative and aesthetic Telegram alert message."""
    c1_badge = get_status_badge(record["connector_1_status"], record["connector_1_available"])
    c2_badge = get_status_badge(record["connector_2_status"], record["connector_2_available"])

    title = "🚨 <b>EV CHARGER STATUS CHANGED</b>" if is_status_change else "⚡ <b>EV Charger Status Update</b>"

    lines = [
        title,
        f"📍 <b>Station:</b> {record['station_name']}",
        f"🔌 <b>Charger:</b> {record['charger_name']} ({record['power_kw']} kW {record['charger_type']})",
        "",
        f"<b>Connector 1 ({record['connector_1_type'] or 'CCS-2'}):</b> {c1_badge}",
        f"<b>Connector 2 ({record['connector_2_type'] or 'CCS-2'}):</b> {c2_badge}",
    ]

    if is_status_change and prev_state:
        c1_prev = prev_state.get("connector_1_status", "unknown")
        c2_prev = prev_state.get("connector_2_status", "unknown")
        lines.append("")
        lines.append(f"<i>Previous: C1: {c1_prev} | C2: {c2_prev}</i>")

    lines.append("")
    lines.append(f"🕒 <b>Time:</b> {record['timestamp_ist']}")
    lines.append(f"🔗 <a href='{URL}'>View on Statiq</a>")

    return "\n".join(lines)


def main():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Starting EV Charger Tracker check...")
    try:
        html = fetch_html(URL)
        record = parse_charger_data(html)
        
        print("\n=== CURRENT CHARGER STATUS ===")
        print(f"Station:     {record['station_name']} (ID: {record['station_id']})")
        print(f"Charger:     {record['charger_name']} ({record['power_kw']} kW {record['charger_type']})")
        print(f"Connector 1: {record['connector_1_status'].upper()} (Available: {record['connector_1_available']})")
        print(f"Connector 2: {record['connector_2_status'].upper()} (Available: {record['connector_2_available']})")
        print(f"Timestamp:   {record['timestamp_ist']}\n")

        # 1. Save data to CSV
        save_to_csv(record, CSV_FILE)

        # 2. Save data to SQLite database
        save_to_sqlite(record, DB_FILE)

        # 3. Check for status change
        has_changed, prev_state = check_and_update_state(record, STATE_FILE)

        # 4. Handle Telegram Notifications
        # If manually triggered via GitHub Actions 'Run workflow' or FORCE_NOTIFY, ALWAYS send!
        is_manual_trigger = (
            os.getenv("GITHUB_EVENT_NAME") == "workflow_dispatch"
            or os.getenv("FORCE_NOTIFY") == "1"
        )

        should_notify = False
        if is_manual_trigger:
            print("Manual workflow run detected (workflow_dispatch): forcing Telegram alert.")
            should_notify = True
        elif NOTIFY_MODE == "ALWAYS":
            should_notify = True
        elif NOTIFY_MODE == "CHANGE_ONLY":
            if not prev_state:
                print("First run: sending initial status message.")
                should_notify = True
            elif has_changed:
                print("Status change detected: sending alert!")
                should_notify = True
            else:
                print("No change in connector status. Telegram alert skipped (CHANGE_ONLY mode).")

        if should_notify:
            msg = format_telegram_alert(record, is_status_change=has_changed, prev_state=prev_state)
            send_telegram_message(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, msg)

        print("Tracker run finished successfully.")

    except Exception as e:
        print(f"Tracker run failed with error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
