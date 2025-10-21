# settings.py
from . import config
from functools import lru_cache

@lru_cache
def get_settings():
    return config.Settings()

@lru_cache
def firebase_config():
    return config.firebase_config()

