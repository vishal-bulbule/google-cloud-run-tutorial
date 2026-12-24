"""TechTrapture Café nightly report: runs once, prints, exits. That is a Cloud Run job."""
import os
import time

task = os.environ.get("CLOUD_RUN_TASK_INDEX", "0")
print(f"Task {task}: counting today's orders...")
time.sleep(2)
print(f"Task {task}: 142 orders, 3 sold out. Report done.")
