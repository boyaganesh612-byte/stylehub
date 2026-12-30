"""
Optional MongoDB Atlas helper for STYLEHUB.
Only connects when MONGO_URI is configured and pymongo is installed.
"""
from django.conf import settings

_client = None


def get_mongo_db():
    """Return a pymongo Database instance if MONGO_URI is configured, else None."""
    global _client
    uri = getattr(settings, 'MONGO_URI', '')
    if not uri:
        return None
    try:
        from pymongo import MongoClient
        if _client is None:
            _client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        return _client[getattr(settings, 'MONGO_DB_NAME', 'stylehub')]
    except Exception:
        return None
