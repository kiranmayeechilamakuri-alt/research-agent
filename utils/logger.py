import logging
import os
from datetime import datetime

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

log_file = os.path.join(
    LOG_DIR,
    f"research_agent_{datetime.now():%Y%m%d_%H%M%S}.log"
)

logger = logging.getLogger("ResearchAgent")
logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)-8s | %(message)s",
    "%Y-%m-%d %H:%M:%S"
)

# Console
console = logging.StreamHandler()
console.setFormatter(formatter)

# File
file = logging.FileHandler(
    log_file,
    encoding="utf-8"
)
file.setFormatter(formatter)

logger.addHandler(console)
logger.addHandler(file)