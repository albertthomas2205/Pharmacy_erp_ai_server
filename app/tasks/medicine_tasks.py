
import time
import json
import redis
from app.core.celery_app import celery_app
from app.core.config import REDIS_URL

# Standard redis client for synchronous Celery worker
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

# Master Data Lookup
MEDICINE_DATABASE = {
    "Dolo-650": {
        "salt_composition": "Paracetamol 650 mg",
        "hsn_code": 30045010,
        "gst": "12%",
        "schedule": "Schedule H",
        "default_unit": "Strip",
        "tablets_per_strip": 15
    },
    "Pan-40": {
        "salt_composition": "Pantoprazole 40 mg",
        "hsn_code": 30049099,
        "gst": "12%",
        "schedule": "Schedule H",
        "default_unit": "Strip",
        "tablets_per_strip": 15
    },
    "Augmentin 625": {
        "salt_composition": "Amoxycillin 500 mg + Clavulanic Acid 125 mg",
        "hsn_code": 30041010,
        "gst": "12%",
        "schedule": "Schedule H1",
        "default_unit": "Strip",
        "tablets_per_strip": 10
    },
    "Limcee": {
        "salt_composition": "Vitamin C (Ascorbic Acid) 500 mg",
        "hsn_code": 30045020,
        "gst": "12%",
        "schedule": "OTC",
        "default_unit": "Strip",
        "tablets_per_strip": 15
    },
    "Telma-40": {
        "salt_composition": "Telmisartan 40 mg",
        "hsn_code": 30049099,
        "gst": "12%",
        "schedule": "Schedule H",
        "default_unit": "Strip",
        "tablets_per_strip": 15
    }
}

@celery_app.task(bind=True, name="app.tasks.medicine_tasks.lookup_medicine")
def lookup_medicine(self, process_id: str, verified_name: str):
    # Simulate API/Database lookup delay
    time.sleep(15)
    
    # Retrieve data from our mock master DB or provide default
    medicine_info = MEDICINE_DATABASE.get(verified_name, {
        "salt_composition": "Unknown",
        "hsn_code": 00000000,
        "gst": "12%",
        "schedule": "Unknown",
        "default_unit": "Strip",
        "tablets_per_strip": 10
    })

    result = {
        "medicine_name": verified_name,
        **medicine_info
    }

    # MANDATORY: Wrap the result with the process_id
    payload = {
        "process_id": process_id, 
        "event": "MEDICINE_DETAILS_EXTRACTED",
        "timestamp": time.time(),
        "data": result
    }

    # Publish to the global channel for real-time UI updates
    redis_client.publish("global_process_updates", json.dumps(payload))
    
    return result