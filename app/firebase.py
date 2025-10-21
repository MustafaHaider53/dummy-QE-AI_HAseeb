import firebase_admin as fb_admin
from functools import lru_cache
from app.settings import get_settings, firebase_config
from app.logger import logger
settings = get_settings()
FIREBASE_CONFIG = firebase_config()

def init_firebase():
    logger.info("Initializing Firebase")
    return fb_admin.initialize_app(
        fb_admin.credentials.Certificate(FIREBASE_CONFIG),
        {'databaseURL': settings.FIREBASE_DATABASE_URL}
    )
async def async_init_firebase():
    return init_firebase()

@lru_cache
def sync_init_firebase():
    return init_firebase()