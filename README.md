# ⚡ Statiq EV Charger Status Tracker

Automated status tracker for the **TCZ UK | Rudrapur** EV Charging Station ([Hotel Rudra Continental, Station ID: 8632](https://www.statiq.in/uk-rudrapur-hotel-rudra-continental-ev-charging-station-id-8632?longLat=79.389541,28.975838)).

Runs every **15 minutes** in the cloud via **GitHub Actions** (triggered via `workflow_dispatch` from an external cron service), automatically logs Connector 1 & Connector 2 status into a persistent CSV ledger, and sends an update to **Telegram**.

---

## 🌟 Key Features

- **100% Cloud-Native & Free:** Runs 24/7 on GitHub Actions with zero server setup, zero credit card, and zero hosting costs.
- **Dual-Connector Real-Time Tracking:** Tracks live state for both connectors (`available` 🟢, `charging` ⚡, `finishing` 🟡, `faulted` 🔴).
- **Persistent Version-Controlled CSV Ledger:** Every run appends timestamped data to `data/ev_charger_status.csv` and auto-commits back to the repo.
- **Smart Telegram Notifications:**
  - **`ALWAYS` (Default):** Sends a Telegram status alert on every 15-minute run (highlighting status changes when they occur).
  - **Manual / API Dispatch:** Triggering via **"Run workflow"** or the `workflow_dispatch` API always sends an immediate Telegram message.
  - **`CHANGE_ONLY` Mode (Optional):** Can be configured via `NOTIFY_MODE=CHANGE_ONLY` for non-dispatch runs if you only want alerts on status transitions.
- **External Cron Trigger (`workflow_dispatch`):** Uses `workflow_dispatch` instead of GitHub's native `schedule` cron queue so an external scheduler (such as `cron-job.org` or Upstash QStash) triggers runs immediately every 15 minutes.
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
│       └── tracker.yml          # GitHub Actions workflow_dispatch workflow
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

## 🔗 How to Change or Update the Tracked Charger Link

You can easily change the tracked EV charging station to **any charger in India** without touching a single line of Python code!

### Step 1: Copy the New Station Link from Statiq
1. Open [statiq.in](https://www.statiq.in) in your browser.
2. Search and click on any EV charging station you want to monitor.
3. Copy the full link from your browser's address bar.
   - *Example:* `https://www.statiq.in/uk-rudrapur-hotel-rudra-continental-ev-charging-station-id-8632?longLat=79.389541,28.975838`

### Step 2: Set the Variable in GitHub
1. Open your repository on GitHub.
2. Click **Settings** (top navigation tab).
3. In the left sidebar, click **Secrets and variables** > **Actions**.
4. Click on the **Variables** tab (located next to *Secrets*).
5. Click **New repository variable** (or edit `STATIQ_URL` if it already exists):
   - **Name:** `STATIQ_URL`
   - **Value:** Paste the full station link you copied from Statiq.
6. Click **Add variable** (or **Update**).

**That's it!** On the very next scheduled run (or when you click **Run workflow**), the tracker will automatically start monitoring the new charging station, recording its connectors, power rating, and live availability.

*(Alternative: You can also change the default station permanently in the code by updating `DEFAULT_URL` on line 20 of `tracker.py`).*

---

## 👥 How to Share This Tracker With Anyone (Step-by-Step)

If someone wants to use this tracker for their own car or city with their own Telegram alerts, they can set it up in **under 3 minutes**:

### 1. Send Them Your Repository Link
Send them the link to your GitHub repo:
`https://github.com/saurabhgulati1983/ev-charger-tracker`

### 2. Steps to Deploy (Share this checklist with them):

- [ ] **Step A: Fork the Repo**
  - Click the **Fork** button in the top-right corner of the page.
  - Leave the settings as default and click **Create fork**.

- [ ] **Step B: Enable GitHub Actions**
  - *By default, GitHub pauses automated workflows on newly forked repositories.*
  - In their forked repo, click on the **Actions** tab.
  - Click the green button: **"I understand my workflows, go ahead and enable them"**.

- [ ] **Step C: Enable Write Permissions**
  - Go to **Settings** > **Actions** > **General**.
  - Scroll down to **Workflow permissions**.
  - Select **"Read and write permissions"** and click **Save**.
  *(This is required so GitHub Actions can commit the updated CSV log back to their repo).*

- [ ] **Step D: Create Their Telegram Bot & Get IDs**
  - Open Telegram and message [@BotFather](https://t.me/BotFather) $\rightarrow$ send `/newbot` $\rightarrow$ copy the **Bot Token**.
  - Message [@userinfobot](https://t.me/userinfobot) on Telegram $\rightarrow$ copy their numerical **Chat ID**.
  - **Important:** Search for their new bot in Telegram and tap **Start** (or send `/start` or `hi`) so the bot has permission to message them.

- [ ] **Step E: Add Telegram Secrets to Their Fork**
  - In their forked repo, go to **Settings** > **Secrets and variables** > **Actions**.
  - Under the **Secrets** tab, click **New repository secret**:
    - Name: `TELEGRAM_BOT_TOKEN` | Value: *(their bot token)*
  - Click **New repository secret** again:
    - Name: `TELEGRAM_CHAT_ID` | Value: *(their chat ID)*

- [ ] **Step F: (Optional) Set Their Own Station Link**
  - If they want to track a different station in their city, go to **Settings** > **Secrets and variables** > **Actions** > **Variables** tab.
  - Click **New repository variable**:
    - Name: `STATIQ_URL` | Value: *(their Statiq charger link)*

- [ ] **Step G: Test It!**
  - Go to the **Actions** tab $\rightarrow$ click **EV Charger Status Tracker** $\rightarrow$ click **Run workflow** $\rightarrow$ **Run workflow**.
  - They will instantly receive their first status update on Telegram!

---

## 💡 Troubleshooting & FAQ

### ❓ Why am I not getting automated Telegram messages every 15 minutes?

If clicking **Run workflow** manually sends a message, but the automatic 15-minute timer never runs, check these two common causes:

#### 1. External Cron Service (`cron-job.org` or Upstash QStash) Setup
Because GitHub's `schedule` cron queue can heavily delay or drop 15-minute jobs, the workflow uses `workflow_dispatch:` and is designed to be triggered externally every 15 minutes:
1. Create a **GitHub Personal Access Token (PAT)** with **`actions:write`** permission (Fine-grained PAT scoped to this repo with **Actions: Read and write**).
2. Create a free account on **[cron-job.org](https://cron-job.org)** or **Upstash QStash**.
3. Schedule a job every 15 minutes (`*/15 * * * *`) to send:
   - **URL:** `https://api.github.com/repos/<YOUR_USERNAME>/<YOUR_REPO_NAME>/actions/workflows/<WORKFLOW_ID>/dispatches` (e.g. `tracker.yml` or numeric workflow ID)
   - **HTTP Method:** `POST`
   - **HTTP Headers:**
     - `Authorization`: `Bearer <YOUR_GITHUB_PERSONAL_ACCESS_TOKEN>`
     - `Accept`: `application/vnd.github+json`
     - `User-Agent`: `EV-Tracker`
   - **Request Body (JSON):** `{"ref": "main"}`
4. External triggers fire immediately without sitting in GitHub's low-priority cron queue!

---

#### 2. Notification Mode (`ALWAYS` vs `CHANGE_ONLY`)
By default, the tracker runs in **`ALWAYS`** mode (and `workflow_dispatch` also sends a Telegram alert on every run):
- Every 15-minute run logs a row to `data/ev_charger_status.csv` and sends your current connector status to Telegram.
- If you ever run it locally or outside `workflow_dispatch` and only want alerts on status transitions, set `NOTIFY_MODE` to `CHANGE_ONLY`.

---

### ❓ What if Telegram returns "Error 403: bot can't initiate conversation"?
Telegram has a strict anti-spam privacy policy: **a bot cannot message a user first**.
- Search for your bot username in Telegram.
- Click **Start** (or send `/start` or `hi`).
- Once you send at least one message to the bot, it has permission to message you.

---

### ❓ Why does GitHub Actions fail to push data back to the repo?
If the Action runs but fails at the *Commit and Push Updated Data* step with a permission error:
1. Go to repository **Settings** > **Actions** > **General**.
2. Scroll down to **Workflow permissions**.
3. Select **"Read and write permissions"** and click **Save**.

---

### ❓ Is this completely free?
**Yes.** In a Public repository, GitHub Actions is **100% free with unlimited minutes**. Telegram's Bot API is also 100% free with no subscription or credit card needed.

---

### ❓ How do I run it locally on my computer?
```bash
# Windows PowerShell
$env:TELEGRAM_BOT_TOKEN="your_bot_token"
$env:TELEGRAM_CHAT_ID="your_chat_id"
python tracker.py

# Linux / macOS / WSL
export TELEGRAM_BOT_TOKEN="your_bot_token"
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
