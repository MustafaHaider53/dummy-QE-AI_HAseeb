from app.enums import Event
from firebase_admin import db
from app.firebase import sync_init_firebase
from app.logger import logger
class FirebaseClient:
    @classmethod
    def send(cls, event: Event,message: dict,node:str,id:str):
        logger.info(f"sending EVENT : {event} -> MESSAGE: {message} -> NODE: {node} -> ID: {id}")
        sync_init_firebase()
        payload = {
            "event": event.value,
            "message": message,
            "id": id
        }
        ref = db.reference(node)
        ref.push(payload)