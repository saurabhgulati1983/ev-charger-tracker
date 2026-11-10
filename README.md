# ⚡ Statiq EV Charger Status Tracker

Automated status tracker for the **TCZ UK | Rudrapur** EV Charging Station ([Hotel Rudra Continental, Station ID: 8632](https://www.statiq.in/uk-rudrapur-hotel-rudra-continental-ev-charging-station-id-8632?longLat=79.389541,28.975838)).

Runs every **15 minutes** in the cloud via **GitHub Actions**, automatically logs Connector 1 & Connector 2 status into a persistent CSV ledger, and sends instant alerts to **Telegram** when the status changes.

---

## 🌟 Key Features

- **100% Cloud-Native & Free:** Runs 24/7 on GitHub Actions with zero server setup, zero credit card, and zero hosting costs.
- **Dual-Connector Real-Time Tracking:** Tracks live state for both connectors (`available` 🟢, `charging` ⚡, `finishing` 🟡, `faulted` 🔴).
- **Persistent Version-Controlled CSV Ledger:** Every run appends timestamped data to `data/ev_charger_status.csv` and auto-commits back to the repo.
- **Smart Telegram Notifications:**
  - **`CHANGE_ONLY` (Default):** Sends an alert only when a connector status actually changes (e.g. from Available $\leftrightarrow$ Charging), avoiding alert fatigue.
  - **Manual Test Override:** Clicking **"Run workflow"** on GitHub always forces an instant Telegram message so you can test on demand.
  - **`ALWAYS` Mode (Optional):** Can be configured to notify on every 15-minute interval if preferred.
- **Congestion-Proof Scheduling:** Uses an offset schedule (`7, 22, 37, 52 * * * *`) to bypass GitHub's peak traffic queue at `:00, :15, :30, :45`.
- **Modular & Portable:** Track *any* other Statiq charging station simply by setting a `STATIQ_URL` repository variable.
- **Zero Third-Party Python Dependencies:** Built entirely with Python 3 standard library modules (`urllib`, `re`, `json`, `csv`, `sqlite3`). Runs in under 5 seconds.

---

## 📱 Sample Telegram Alert

```text
🚨 EV CHARGER STATUS CHANGED
📍 Station: UK | Rudrapur | Hotel Rudra Continental
🔌 Charger: TCZ UK | Rudrapur | Hotel Rudra Continental 1 (120 kW DC)

Connector 1 (CCS-2): ⚡ Charging
Connector 2 (CCS-2): 🟢 Available

Previous: C1: available | C2: charging

🕒 Time: 2026-11-10 12:59:25 IST
🔗 View on Statiq
```

---

## 📁 Repository Structure

```
ev-charger-tracker/
├── .github/
│   └── workflows/
│       └── tracker.yml          # GitHub Actions 15-minute cron workflow
├── data/
│   ├── ev_charger_status.csv    # Permanent 15-min CSV log (tracked in Git)
│   ├── ev_charger_status.db     # SQLite database (generated for local queries)
│   └── last_state.json          # State file to detect connector transitions
├── tracker.py                   # Main tracking & Telegram notification script
├── test_tracker.py              # Unit tests
├── requirements.txt             # Zero-dependency note
├── .gitignore
└── README.md
```

---

## 🚀 Setup & Deployment Guide

### 1. Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit: EV Charger Tracker"
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO_NAME>.git
git push -u origin main
```

---

### 2. Enable GitHub Actions Write Permissions (Crucial ⚠️)
GitHub Actions needs write permission to commit updated CSV logs back to your repo:
1. Open your repository on GitHub.
2. Go to **Settings** > **Actions** > **General**.
3. Under **Workflow permissions**, select **"Read and write permissions"**.
4. Click **Save**.

---

### 3. Set Up Telegram Bot Notifications

#### Step A: Create a Bot
1. Open Telegram and search for [@BotFather](https://t.me/BotFather).
2. Send `/newbot`, name your bot (e.g. `RudrapurEVTrackerBot`), and copy the **API Token** (`7123456789:ABC...`).

#### Step B: Get Your Chat ID & Start the Bot
1. Search for [@userinfobot](https://t.me/userinfobot) on Telegram and tap `/start`.
2. Copy your numerical **Id** (e.g. `123456789`).
3. **Important:** Open a chat with your newly created bot in Telegram and tap **Start** (or send `/start` or `hi`). Telegram strictly prevents bots from messaging users who haven't started a chat first.

#### Step C: Add Secrets in GitHub
1. In your GitHub repository, go to **Settings** > **Secrets and variables** > **Actions**.
2. Click **New repository secret** and add:
   - `TELEGRAM_BOT_TOKEN`: Your API token from BotFather.
3. Click **New repository secret** again and add:
   - `TELEGRAM_CHAT_ID`: Your numerical ID from userinfobot.

*(Optional)* Under the **Variables** tab, you can set `NOTIFY_MODE` to `ALWAYS` if you prefer a ping every 15 minutes regardless of status change.

---

### 4. Test It
1. Go to the **Actions** tab on your GitHub repository.
2. Select **EV Charger Status Tracker** in the left sidebar.
3. Click **Run workflow** > **Run workflow**.
4. Check your Telegram—you will receive an immediate test notification, and a new row will be recorded in `data/ev_charger_status.csv`!

---

## 👥 Sharing With Friends / Tracking Other Stations

This project is completely modular:

### How a Friend Can Deploy It:
1. Click **Fork** on this repository.
2. In their fork, go to the **Actions** tab and click **"I understand my workflows, go ahead and enable them"**.
3. Enable **Read and write permissions** under **Settings** > **Actions** > **General**.
4. Add their own `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` under **Settings** > **Secrets**.

### How to Track a Different Charging Station:
If you or a friend want to track a different Statiq station:
1. Go to **Settings** > **Secrets and variables** > **Actions** > **Variables** tab.
2. Click **New repository variable**.
3. Name: `STATIQ_URL`
4. Value: The web link of any Statiq charging station (e.g., `https://www.statiq.in/...`).
5. No code edits required! The tracker will automatically scrape and report that station.

---

## 💡 Best Practices & FAQ

### Is it completely free?
**Yes.** As long as your repository is set to **Public**, GitHub Actions provides **unlimited free minutes** forever. Your Telegram tokens in GitHub Secrets remain completely encrypted and hidden from the public.

*(Note: On Private repositories, GitHub Free accounts are limited to 2,000 CI minutes/month, and GitHub's scheduler may deprioritize cron execution).*

### What happens if the status does not change?
The tracker will still fetch data every 15 minutes and append a new line to `data/ev_charger_status.csv`. But it will skip sending a duplicate Telegram message so your phone isn't constantly buzzing.

### How do I run it locally?
```bash
# Windows PowerShell
$env:TELEGRAM_BOT_TOKEN="your_token"
$env:TELEGRAM_CHAT_ID="your_chat_id"
python tracker.py

# Linux / macOS / WSL
export TELEGRAM_BOT_TOKEN="your_token"
export TELEGRAM_CHAT_ID="your_chat_id"
python3 tracker.py
```

---

## 📊 CSV Output Format

Columns in `data/ev_charger_status.csv`:

| Field | Example | Description |
|---|---|---|
| `timestamp_utc` | `2026-11-10 07:29:25Z` | UTC timestamp |
| `timestamp_ist` | `2026-11-10 12:59:25 IST` | Indian Standard Time |
| `station_id` | `8632` | Statiq station ID |
| `station_name` | `UK \| Rudrapur \| Hotel Rudra Continental` | Station display name |
| `charger_name` | `TCZ UK \| Rudrapur \| Hotel Rudra Continental 1` | Hardware unit name |
| `power_kw` | `120` | Power rating in kW |
| `charger_type` | `DC` | Fast DC / AC |
| `connector_1_id` | `16348` | Connector 1 ID |
| `connector_1_type` | `CCS-2` | Plug type |
| `connector_1_status` | `charging` | Current state |
| `connector_1_available` | `False` | Availability flag |
| `connector_2_id` | `16349` | Connector 2 ID |
| `connector_2_type` | `CCS-2` | Plug type |
| `connector_2_status` | `available` | Current state |
| `connector_2_available` | `True` | Availability flag |
| `last_used_on` | `10/11/2026` | Last date used |
