from flask import Flask, jsonify, request
from threading import Thread
from smsbomber import Bomber
from functools import wraps
import time
import os

app = Flask(__name__)

# ─── Simple in-memory store for active jobs ───────────────────────────────────
active_jobs = {}   # number -> Bomber instance

# ─── Optional API key protection ──────────────────────────────────────────────
API_KEY = os.environ.get("BOMBER_API_KEY", "")   # set env var to enable auth

def require_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if API_KEY:
            key = request.args.get("key", "")
            if key != API_KEY:
                return jsonify({"status": "error", "message": "Invalid API key"}), 401
        return f(*args, **kwargs)
    return decorated

# ─── Rate limit: max 1 request per 5 seconds per IP ──────────────────────────
rate_store = {}
RATE_LIMIT_SECONDS = 5

def rate_limited(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        ip = request.remote_addr
        now = time.time()
        last = rate_store.get(ip, 0)
        if now - last < RATE_LIMIT_SECONDS:
            wait = round(RATE_LIMIT_SECONDS - (now - last), 1)
            return jsonify({"status": "error", "message": f"Rate limited. Wait {wait}s"}), 429
        rate_store[ip] = now
        return f(*args, **kwargs)
    return decorated


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
def home():
    return jsonify({
        "status": "online",
        "message": "SMS Bomber API",
        "endpoints": {
            "GET /bomb"  : "?number=XXXXXXXXXX&count=50&cc=91",
            "GET /stop"  : "?number=XXXXXXXXXX  — stop bombing a number",
            "GET /status": "?number=XXXXXXXXXX  — check SMS count sent",
        }
    })


@app.get("/bomb")
@require_key
@rate_limited
def bomb():
    number = request.args.get("number", "").strip()
    count  = request.args.get("count",  50,  type=int)
    cc     = request.args.get("cc",     "91")

    # ── Validation ────────────────────────────────────────────────────────────
    if not number.isdigit():
        return jsonify({"status": "error", "message": "Number must contain digits only"}), 400

    if len(number) != 10:
        return jsonify({"status": "error", "message": "Number must be 10 digits"}), 400

    if not (1 <= count <= 500):
        return jsonify({"status": "error", "message": "count must be between 1 and 500"}), 400

    if number in active_jobs:
        b = active_jobs[number]
        return jsonify({
            "status": "already_running",
            "sent": b.counter,
            "goal": b.number_of_messege
        })

    # ── Start bombing ─────────────────────────────────────────────────────────
    bomber = Bomber(number, count, cc)
    active_jobs[number] = bomber

    def run_and_cleanup():
        bomber.startBombing()
        active_jobs.pop(number, None)

    t = Thread(target=run_and_cleanup, daemon=True)
    t.start()

    return jsonify({
        "status": "started",
        "number": number,
        "goal":   count,
        "cc":     cc
    })


@app.get("/stop")
@require_key
def stop():
    number = request.args.get("number", "").strip()
    bomber = active_jobs.get(number)
    if not bomber:
        return jsonify({"status": "not_found", "message": "No active job for this number"})
    bomber.stop_event.set()
    active_jobs.pop(number, None)
    return jsonify({
        "status": "stopped",
        "number": number,
        "sent":   bomber.counter
    })


@app.get("/status")
@require_key
def status():
    number = request.args.get("number", "").strip()
    if number:
        bomber = active_jobs.get(number)
        if bomber:
            return jsonify({
                "status": "running",
                "number": number,
                "sent":   bomber.counter,
                "goal":   bomber.number_of_messege
            })
        return jsonify({"status": "idle", "number": number})
    # All active jobs
    return jsonify({
        "active_jobs": {
            num: {"sent": b.counter, "goal": b.number_of_messege}
            for num, b in active_jobs.items()
        }
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=False)
