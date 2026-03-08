import sqlite3
from backend.database import DB_PATH
import threading
import time
import os

# Alert logic for clinical thresholds

_LAST_ALERT_TIMESTAMPS = {}
_ALERT_COOLDOWN_SECONDS = int(os.getenv("ALERT_COOLDOWN_SECONDS", "60"))


def _should_emit_alert(message: str) -> bool:
    now = time.time()
    last_seen = _LAST_ALERT_TIMESTAMPS.get(message)
    if last_seen is not None and (now - last_seen) < _ALERT_COOLDOWN_SECONDS:
        return False
    _LAST_ALERT_TIMESTAMPS[message] = now
    return True

def check_alerts():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT bpm, classification FROM heart_rate_logs ORDER BY timestamp DESC LIMIT 1')
    row = c.fetchone()
    conn.close()
    if not row:
        return
    bpm, classification = row
    if classification in ('Tachycardia', 'Bradycardia') or bpm > 120 or bpm < 50:
        trigger_alert(f'ALERT: {classification} detected! BPM={bpm}')
    # Example: cardiovascular risk
    if bpm > 100:
        trigger_alert('ALERT: Higher cardiovascular risk!')

def trigger_alert(message):
    if not _should_emit_alert(message):
        return

    notify_mode = os.getenv("ALERT_NOTIFY_MODE", "console").strip().lower()

    # Default to console output (stable in headless/service environments)
    if notify_mode != "toast":
        print(message)
        return

    # Optional Windows system notification
    try:
        import win10toast
        toaster = win10toast.ToastNotifier()
        toaster.show_toast('Heart Monitor Alert', message, duration=5, threaded=False)
    except Exception:
        print(message)

# Background alert monitor

def start_alert_monitor(interval=5):
    def monitor():
        while True:
            check_alerts()
            time.sleep(interval)
    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()

# To use: call start_alert_monitor() from processor.py