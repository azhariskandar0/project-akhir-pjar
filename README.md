# 🟢 NetCheck — Simple Network Diagnostics

**NetCheck** is a visual, approachable network diagnostic dashboard built for non-technical users. Unlike complex tools like Wireshark, NetCheck focuses on actionable insights, helping you understand exactly why your internet feels slow and providing simple fixes to get you back up to speed.

---

## 🚀 Features

### 🟢 Real-Time Health Dashboard
*   **Overall Health Score (0-100):** An instant "traffic light" indicator of your connection quality.
*   **Live Latency (Ping):** Real-time monitoring of your connection response time (updated every 3 seconds).
*   **Instant Local WiFi Scan:** Quickly see your WiFi signal strength (dBm) and local router link speed (Mbps) without waiting for a full speed test.
*   **On-Demand Speed Test:** Run a full bandwidth test (Download/Upload) whenever you need it.

### ⚠️ Smart Issue Detection
*   **Automated Diagnostics:** Detects common problems like high latency, slow download speeds, or weak WiFi signals.
*   **Actionable Advice:** Every detected issue comes with a "Suggested Fix" in plain English (e.g., "Move closer to your router" or "Restart your modem").

### 📈 Historical Trends
*   **Data Logging:** Automatically records your network metrics every 60 seconds in a local SQLite database.
*   **Visual Charts:** View your connection stability over time with interactive line charts for latency, WiFi signal, and speed test history.

---

## 🛠️ Tech Stack
*   **Frontend:** [Streamlit](https://streamlit.io/)
*   **Analysis:** [speedtest-cli](https://pypi.org/project/speedtest-cli/), [ping3](https://pypi.org/project/ping3/)
*   **Data:** Pandas, SQLite
*   **Environment:** Python 3.9+

---

## 📦 Local Installation & Setup

Because NetCheck measures your **local** network hardware and signal, it is designed to run locally on your computer.

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/azhariskandar0/project-akhir-pjar.git
    cd network-diagnostics
    ```

2.  **Set up a Virtual Environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the App:**
    ```bash
    streamlit run app.py
    ```

---

## 📂 Project Structure
```text
network-diagnostics/
├── app.py               # Main Streamlit dashboard
├── modules/
│   ├── diagnostics.py   # Health score & issue detection logic
│   ├── speed_test.py    # Latency, Speedtest, and WiFi scanning
│   └── data_storage.py  # SQLite history management
├── requirements.txt     # Python dependencies
└── network_history.db   # Local database (generated on first run)
```

---

## 📝 Roadmap
- [x] Phase 1: Real-time Dashboard & Health Score
- [x] Phase 3: Historical Logs & Charts
- [ ] Phase 2: Active Connection Monitor (Bandwidth by App)
- [ ] standalone executable (.exe/.app) packaging

---

## ⚖️ Privacy
NetCheck runs **100% locally**. No packet data or network metrics ever leave your machine. The history is stored in a private SQLite database on your own hard drive.
