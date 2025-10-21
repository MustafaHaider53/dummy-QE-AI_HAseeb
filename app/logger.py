import logging
import sys

# Create a custom logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# StreamHandler for console output
stream_handler = logging.StreamHandler(sys.stdout)
log_formatter = logging.Formatter(
    "%(asctime)s [%(processName)s: %(process)d] [%(threadName)s: %(thread)d] [%(levelname)s] %(name)s: %(message)s"
)
stream_handler.setFormatter(log_formatter)
logger.addHandler(stream_handler)

# Optional: FileHandler for logging to a file
file_handler = logging.FileHandler('app.log')  # Logs to a file
file_handler.setFormatter(log_formatter)
logger.addHandler(file_handler)

# Log app startup
logger.info('API is starting up')
