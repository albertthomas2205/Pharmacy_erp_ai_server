import time
from app.core.celery_app import celery_app
from app.core.celery_app import celery_app
from app.core.config import REDIS_URL
import redis
import json
# Standard redis client for synchronous Celery worker
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)
from app.core.websocket import manager

@celery_app.task(bind=True, name="app.tasks.invoice_tasks.scan_invoice")
def scan_invoice(process_id: str):
    time.sleep(15)
    result= {
    "invoice_extract": {
        "invoice_details": {
        "supplier": "AYYAPPA AGENCIES",
        "customer": "BAWAA MEDICALS",
        "report_date": "2025-10-08T00:00:00",
        "grn_number": "SS030973",
        "invoice_amount": 12878.0,
        "discount_amount": 638.42
        },
        "line_items": [
        {
            "product_code": "DOLO650",
            "product_name": "DOLO 650",
            "batch_number": "DOBS1949",
            "purchase_quantity": 10,
            "purchase_free_quantity": 0,
            "expiry_date": "2027-03-31T00:00:00",
            "mrp": 30.74,
            "purchase_price": 25.50,
            "hsn_code": 30045010,
            "tax": "GST-12%",
            "purchase_unit": 15,
            "igst": 0
        }
        ]
    }
    }
    payload = {
        "process_id": process_id, 
        "event": "Invoice Extract DONE",
        "timestamp": time.time(),
        "data": result
    }

    # Publish to the global channel
    redis_client.publish("global_process_updates", json.dumps(payload))
    return result

