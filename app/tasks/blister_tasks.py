

# import time
# import json
# import redis
# import random
# from app.core.celery_app import celery_app
# from app.core.config import REDIS_URL
# from datetime import datetime, timedelta

# # Standard redis client for synchronous Celery worker
# redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

# @celery_app.task(bind=True, name="app.tasks.blister_tasks.scan_blister")
# def scan_blister(self, process_id: str,img_url: str):
#     print(img_url)


#     # Generate Random Mock Data
#     meds = ["Dolo-650", "Pan-40", "Augmentin 625", "Limcee", "Telma-40"]
#     batches = ["DOBS1949", "BATCH-X", "AX-992", "KLS-Q1", "MJP-00"]
    
#     result = {
#       "medicine_name": random.choice(meds),
#       "batch_number": random.choice(batches),
#       "expiry_date": (datetime.now() + timedelta(days=random.randint(300, 700))).strftime("%Y-%m"),
#       "manufacturing_date": (datetime.now() - timedelta(days=random.randint(100, 400))).strftime("%Y-%m"),
#       "price_rs": round(random.uniform(10.5, 500.0), 2),
#       "number_of_tablets": random.choice([10, 15, 30])
#     }
#         # Simulate heavy AI processing
#     time.sleep(35) 

#     payload = {
#         "process_id": process_id, 
#         "event": "BLISTER_DONE",
#         "timestamp": time.time(),
#         "data": result
#     }

#     # Publish to Redis for UI/Socket updates
#     redis_client.publish("global_process_updates", json.dumps(payload))
    
#     return result


import time
import json
import redis
import random
from datetime import datetime, timedelta

from app.core.celery_app import celery_app
from app.core.config import REDIS_URL
from app.core.database import SessionLocal
from app.models.models import BlisterScan, BlisterImage

redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)


# @celery_app.task(
#     bind=True,
#     name="app.tasks.blister_tasks.scan_blister",
#     autoretry_for=(Exception,),
#     retry_kwargs={"max_retries": 3, "countdown": 5}
# )
# def scan_blister(self, process_id: str, img_url: str):
#     print("📸 Processing image:", img_url)

#     db = SessionLocal()
#     try:
#         # ---------- Simulate AI Processing ----------
#         time.sleep(35)

        # meds = ["Dolo-650", "Pan-40", "Augmentin 625", "Limcee", "Telma-40"]
        # batches = ["DOBS1949", "BATCH-X", "AX-992", "KLS-Q1", "MJP-00"]

        # result = {
        #     "medicine_name": random.choice(meds),
        #     "batch_number": random.choice(batches),
        #     "expiry_date": (datetime.now() + timedelta(days=random.randint(300, 700))).strftime("%Y-%m"),
        #     "manufacturing_date": (datetime.now() - timedelta(days=random.randint(100, 400))).strftime("%Y-%m"),
        #     "mrp": round(random.uniform(10.5, 500.0), 2),
        #     "unit_count": random.choice([10, 15, 30]),
        #     "ai_confidence": round(random.uniform(0.70, 0.98), 2)
        # }

#         # ---------- Save BlisterScan ----------
#         blister_scan = BlisterScan(
#             process_id=process_id,
#             medicine_name=result["medicine_name"],
#             batch_number=result["batch_number"],
#             expiry_date=result["expiry_date"],
#             manufacturing_date=result["manufacturing_date"],
#             mrp=result["mrp"],
#             unit_count=result["unit_count"],
#             ai_confidence=result["ai_confidence"],
#             ai_raw_output=result,
#             verified=False
#         )
#         db.add(blister_scan)
#         db.flush()  # 🔹 assigns blister_scan.id without committing

#         # Now blister_scan.id is available
#         blister_image = BlisterImage(
#             blister_scan_id=blister_scan.id,
#             original_image_path=img_url
#         )
#         db.add(blister_image)

#         # Commit both at once
#         db.commit()
#         db.refresh(blister_scan)

#         # ---------- Redis Event ----------
#         payload = {
#             "process_id": process_id,
#             "event": "BLISTER_DONE",
#             "timestamp": time.time(),
#             "blister_scan_id": blister_scan.id,
#             "data": result
#         }

#         redis_client.publish(
#             "global_process_updates",
#             json.dumps(payload)
#         )

#         return result

#     except Exception as e:
#         db.rollback()
#         raise e

#     finally:
#         db.close()

import time
import json
import redis
import random
from datetime import datetime, timedelta

from app.core.celery_app import celery_app
from app.core.config import REDIS_URL
from app.core.database_sync import SessionLocalSync
from app.models.models import BlisterScan, BlisterImage

redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)


@celery_app.task(
    bind=True,
    name="app.tasks.blister_tasks.scan_blister",
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3, "countdown": 5}
)
def scan_blister(self, process_id: str, img_url: str):
    db = SessionLocalSync()  # use sync session here
    try:
        print("📸 Processing image:", img_url)



        # generate random data
        meds = ["Dolo-650", "Pan-40", "Augmentin 625", "Limcee", "Telma-40"]
        batches = ["DOBS1949", "BATCH-X", "AX-992", "KLS-Q1", "MJP-00"]

        result = {
            "medicine_name": random.choice(meds),
            "batch_number": random.choice(batches),
            "expiry_date": (datetime.now() + timedelta(days=random.randint(300, 700))).strftime("%Y-%m"),
            "manufacturing_date": (datetime.now() - timedelta(days=random.randint(100, 400))).strftime("%Y-%m"),
            "mrp": round(random.uniform(10.5, 500.0), 2),
            "unit_count": random.choice([10, 15, 30]),
            "ai_confidence": round(random.uniform(0.70, 0.98), 2)
        }
        
        time.sleep(25)  # simulate AI

        blister_scan = BlisterScan(process_id=process_id, **result, ai_raw_output=result, verified=False)
        db.add(blister_scan)
        db.flush()  # get ID

        blister_image = BlisterImage(
            blister_scan_id=blister_scan.id,
            original_image_path=img_url
        )
        db.add(blister_image)

        db.commit()
        db.refresh(blister_scan)

        # publish redis
        payload = {"process_id": process_id, "event": "BLISTER_DONE", "blister_scan_id": blister_scan.id, "data": result, "image_path": img_url}
        redis_client.publish("global_process_updates", json.dumps(payload))

        return result

    except Exception as e:
        db.rollback()
        print("❌ Celery Task Failed:", e)
        raise e

    finally:
        db.close()
