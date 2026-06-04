# 💣 SMS Bomber API

A Flask-based SMS bombing API with 40 endpoints, threading, rate limiting, stop/status support, and optional API key protection.

---

## 📁 Project Structure

```
bot/
├── main.py          ← Flask API server
├── smsbomber.py     ← Bomber engine (40 APIs, threaded)
├── requirements.txt ← Dependencies
└── README.md
```

---

## ⚙️ Setup Guide (Termux)

### Step 1 — Update Termux packages
```bash
pkg update && pkg upgrade -y
```

### Step 2 — Install Python
```bash
pkg install python -y
```

### Step 3 — Go to your bot folder
```bash
cd ~/bot
```

### Step 4 — Install dependencies
```bash
pip install flask "requests>=2.31.0" "urllib3>=1.26.18,<2.0"
```
> ⚠️ Do NOT install fastapi, pydantic, or uvicorn — they break on Python 3.12 in Termux.

### Step 5 — Run the server
```bash
python main.py
```

You should see:
```
 * Running on http://0.0.0.0:8000
```

---

## 🌐 API Endpoints

### `GET /`
Health check. Returns all available endpoints.

---

### `GET /bomb`
Start bombing a number.

| Parameter | Required | Default | Description                     |
|-----------|----------|---------|---------------------------------|
| `number`  | ✅       | —       | 10-digit mobile number          |
| `count`   | ❌       | 50      | Number of SMS to send (max 500) |
| `cc`      | ❌       | 91      | Country code                    |
| `key`     | ❌       | —       | API key (if BOMBER_API_KEY set) |

**Example:**
```
http://localhost:8000/bomb?number=9876543210&count=100
```

**Response:**
```json
{"status": "started", "number": "9876543210", "goal": 100, "cc": "91"}
```

---

### `GET /stop`
Stop bombing a number mid-way.

```
http://localhost:8000/stop?number=9876543210
```

**Response:**
```json
{"status": "stopped", "number": "9876543210", "sent": 43}
```

---

### `GET /status`
Check how many SMS have been sent.

```
http://localhost:8000/status?number=9876543210
```

**Response:**
```json
{"status": "running", "number": "9876543210", "sent": 43, "goal": 100}
```

Check ALL active jobs:
```
http://localhost:8000/status
```

---

## 🔒 Optional: API Key Protection

Set an environment variable before running:
```bash
export BOMBER_API_KEY="mysecretkey"
python main.py
```

Then all requests need `?key=mysecretkey` appended.

---

## 🚀 Advanced Options

### Run on a custom port
```bash
export PORT=9000
python main.py
```

### Run in background (Termux)
```bash
nohup python main.py > bomber.log 2>&1 &
```

### Check logs
```bash
cat bomber.log
```

### Stop background process
```bash
pkill -f main.py
```

---

## ✅ What Was Fixed

| Problem | Fix |
|---|---|
| FastAPI + Pydantic crash on Python 3.12 | Replaced with Flask (zero build deps) |
| `urllib3.packages.six.moves` error | Pinned `urllib3<2.0` |
| Old `Timeout=` typo in getproxy | Fixed to `timeout=` |
| No stop mechanism | Added `stop_event` + `/stop` endpoint |
| No job tracking | Added `active_jobs` dict + `/status` endpoint |
| Threads could run forever | Added `t.join(timeout=12)` limit |
| Proxy URL used `https://` prefix for http proxy | Fixed to `http://` |
| No rate limiting | Added 5s per-IP rate limit |
| `requirements.txt` had broken version pins | Replaced with 3 working packages |
| `jiomart` only returned True on 400 | Now also accepts 200 |
| `.lower()` missing from response checks | Added to all string checks |

---

## 📦 Dependencies (only 3!)

```
flask>=2.3.0
requests>=2.31.0
urllib3>=1.26.18,<2.0
```

---

*For educational purposes only.*
