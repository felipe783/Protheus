import logging
from core.dbPathConfig import BASE_DIR

LOG_PATH = BASE_DIR / "infrastructure" / "logs" / "uploads_logs.log"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)  # a pasta não vem no clone

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)
