from datetime import datetime, timedelta
import threading
import time


def schedule_daily_backup(callback, hour=20, minute=0):
    def worker():
        while True:
            now = datetime.now()
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target <= now:
                target = target + timedelta(days=1)
                target = target.replace(hour=hour, minute=minute, second=0, microsecond=0)
            wait_seconds = (target - now).total_seconds()
            time.sleep(wait_seconds)
            callback()
    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    return thread
