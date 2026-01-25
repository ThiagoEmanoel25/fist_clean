import logging
import os
from datetime import datetime

class AuditLogger:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        self.logger = logging.getLogger("AuditLogger")
        self.logger.setLevel(logging.INFO)

        # File handler
        log_file = os.path.join(self.log_dir, f"audit_{datetime.now().strftime('%Y%m%d')}.log")
        file_handler = logging.FileHandler(log_file)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)

        # Avoid adding multiple handlers if instantiated multiple times
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)

    def log_action(self, user: str, action: str, details: str):
        self.logger.info(f"USER: {user} | ACTION: {action} | DETAILS: {details}")

    def log_security_event(self, user: str, event: str):
        self.logger.warning(f"SECURITY_EVENT | USER: {user} | EVENT: {event}")
