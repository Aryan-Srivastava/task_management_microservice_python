import os
from datetime import datetime

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "task_completion.log")

def log_task_completion(task_id: int):
    """
    Background task to log task completion.
    """
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
    
    timestamp = datetime.utcnow().isoformat()
    log_entry = f"{task_id} completed at {timestamp}\n"
    
    with open(LOG_FILE, "a") as f:
        f.write(log_entry)
