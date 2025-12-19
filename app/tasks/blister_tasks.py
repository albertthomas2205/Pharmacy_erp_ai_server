

import time
import json
import redis
import random
from app.core.celery_app import celery_app
from app.core.config import REDIS_URL
from datetime import datetime, timedelta

# Standard redis client for synchronous Celery worker
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

@celery_app.task(bind=True, name="app.tasks.blister_tasks.scan_blister")
def scan_blister(self, process_id: str):


    # Generate Random Mock Data
    meds = ["Dolo-650", "Pan-40", "Augmentin 625", "Limcee", "Telma-40"]
    batches = ["DOBS1949", "BATCH-X", "AX-992", "KLS-Q1", "MJP-00"]
    
    result = {
      "medicine_name": random.choice(meds),
      "batch_number": random.choice(batches),
      "expiry_date": (datetime.now() + timedelta(days=random.randint(300, 700))).strftime("%Y-%m"),
      "manufacturing_date": (datetime.now() - timedelta(days=random.randint(100, 400))).strftime("%Y-%m"),
      "price_rs": round(random.uniform(10.5, 500.0), 2),
      "number_of_tablets": random.choice([10, 15, 30])
    }
        # Simulate heavy AI processing
    time.sleep(35) 

    payload = {
        "process_id": process_id, 
        "event": "BLISTER_DONE",
        "timestamp": time.time(),
        "data": result
    }

    # Publish to Redis for UI/Socket updates
    redis_client.publish("global_process_updates", json.dumps(payload))
    
    return result
