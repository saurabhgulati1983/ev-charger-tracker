# ⚡ Statiq EV Charger Status Tracker

Automated status tracker for the **TCZ UK | Rudrapur** EV Charging Station ([Hotel Rudra Continental, Station ID: 8632](https://www.statiq.in/uk-rudrapur-hotel-rudra-continental-ev-charging-station-id-8632?longLat=79.389541,28.975838)).

Runs every **15 minutes** via **GitHub Actions**, logs Connector 1 & Connector 2 status into a CSV/SQLite database, and sends instant alerts to **Telegram**.

---

## 🌟 Features

- **Automated 15-Minute Polling:** Powered by GitHub Actions cron (`*/15 * * * *`).
- **Dual Connector Tracking:** Tracks Connector 1 and Connector 2 (CCS-2, 120 kW DC).
- **Persistent Storage:**
  - `data/ev_charger_status.csv`: Clean CSV log updated and committed back to the repository on each run.
  - `data/ev_charger_status.db`: SQLite database for SQL queries and analytics.
- **Telegram Notifications:**
  - `CHANGE_ONLY` mode: Sends alerts only when connector status changes (e.g. from Available 🟢 to Charging ⚡). Prevents alert fatigue.
  - `ALWAYS` mode: Sends a status update every 15 minutes.
- **Zero Third-Party Dependencies:** Written in standard Python 3. Runs within seconds on GitHub Actions.

---

## 📁 Repository Structure

```
ev-charger-tracker/
├── .github/
│   └── workflows/
│       └── tracker.yml          # GitHub Actions 15-min cron workflow
├── data/
│   ├── ev_charger_status.csv    # 15-min CSV log
│   ├── ev_charger_status.db     # SQLite database
│   └── last_state.json          # State file to detect status transitions
├── tracker.py                   # Main tracking script
├── test_tracker.py              # Unit tests
├── requirements.txt             # Dependency notes (standard library)
├── .gitignore
└── README.md
```

---

## 🚀 Quick Setup Guide

### 1. Push this Repository to GitHub
In your terminal, navigate to this folder and run:

```bash
cd ev-charger-tracker
git init
git add .
git commit -m "Initial commit: EV Charger Tracker"
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO_NAME>.git
git push -u origin main
```

---

### 2. Enable GitHub Actions Write Permissions (Crucial ⚠️)
GitHub Actions needs permission to commit the updated CSV back to your repository:
1. Open your repository on GitHub.
2. Go to **Settings** > **Actions** > **General**.
3. Scroll down to **Workflow permissions**.
4. Select **"Read and write permissions"**.
5. Click **Save**.

---

### 3. (Optional) Set Up Telegram Notifications
If you want Telegram alerts:

#### A. Create a Telegram Bot
1. Open Telegram and search for [@BotFather](https://t.me/BotFather).
2. Send `/newbot` and follow the prompts to choose a name and username.
3. BotFather will provide an **API Token** (e.g., `7123456789:ABCdef...`).

#### B. Find Your Telegram Chat ID
1. Search for [@userinfobot](https://t.me/userinfobot) on Telegram and press `/start`.
2. It will reply with your numerical **Id** (e.g., `123456789`).
3. Send a message like `/start` or `hi` to your newly created bot so it can message you.

#### C. Add Secrets in GitHub
1. In your GitHub repo, go to **Settings** > **Secrets and variables** > **Actions**.
2. Click **New repository secret** and add:
   - `TELEGRAM_BOT_TOKEN`: Your bot token from BotFather.
   - `TELEGRAM_CHAT_ID`: Your chat ID from userinfobot.
3. *(Optional)* Go to the **Variables** tab and set `NOTIFY_MODE` to `ALWAYS` if you prefer a message every 15 minutes instead of only on status change.

---

### 4. Triggering & Monitoring
- **Automatic:** The workflow will run automatically every 15 minutes.
- **Manual Test:**
  1. Go to the **Actions** tab on GitHub.
  2. Click **EV Charger Status Tracker** in the left sidebar.
  3. Click **Run workflow** > **Run workflow**.
  4. Once complete, check `data/ev_charger_status.csv` in your repository!

---

## 📊 CSV & Database Output Format

Columns recorded in `data/ev_charger_status.csv`:

| Column | Example | Description |
|---|---|---|
| `timestamp_utc` | `2026-11-10 05:34:05Z` | UTC timestamp |
| `timestamp_ist` | `2026-11-10 11:04:05 IST` | Indian Standard Time |
| `station_id` | `8632` | Statiq station ID |
| `station_name` | `UK \| Rudrapur \| Hotel Rudra Continental` | Station display name |
| `charger_name` | `TCZ UK \| Rudrapur \| Hotel Rudra Continental 1` | Charger unit name |
| `power_kw` | `120` | Power rating in kW |
| `charger_type` | `DC` | Charger type |
| `connector_1_id` | `16348` | Connector 1 hardware ID |
| `connector_1_status` | `available` | Current status (`available`, `charging`, `preparing`, etc.) |
| `connector_1_available` | `True` | Boolean availability flag |
| `connector_2_id` | `16349` | Connector 2 hardware ID |
| `connector_2_status` | `charging` | Current status |
| `connector_2_available` | `False` | Boolean availability flag |
| `last_used_on` | `10/11/2026` | Last usage date reported by station |

---

## 💻 Running Locally

To test or run locally on your machine:

```bash
python tracker.py
```

To run with Telegram alerts locally:
```bash
# Windows PowerShell
$env:TELEGRAM_BOT_TOKEN="your_bot_token"
$env:TELEGRAM_CHAT_ID="your_chat_id"
python tracker.py
```
