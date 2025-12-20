import json
import time
import redis
from sqlalchemy import select
from app.core.celery_app import celery_app
from app.core.config import REDIS_URL
from app.core.database_sync import SessionLocalSync
from app.models.models import (
    Process,
    ProcessStatus,
    BlisterScan,
    MedicineDetailsExtract,
    DummyInvoice
)

redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)


# @celery_app.task(bind=True, name="app.tasks.dummy_invoice_tasks.generate_dummy_invoice")
# def generate_dummy_invoice(self, process_id: str):
#     """
#     Aggregates verified blister + medicine data
#     Generates a dummy invoice JSON
#     """

#     db = SessionLocalSync()
#     try:
#         process = db.get(Process, process_id)
#         if not process or process.is_deleted:
#             raise ValueError("Invalid process")

#         # Fetch verified data
#         blisters = db.execute(
#             select(BlisterScan).where(
#                 BlisterScan.process_id == process_id,
#                 BlisterScan.verified == True,
#                 BlisterScan.is_deleted == False
#             )
#         ).scalars().all()

#         medicines = db.execute(
#             select(MedicineDetailsExtract).where(
#                 MedicineDetailsExtract.process_id == process_id,
#                 MedicineDetailsExtract.verified == True,
#                 MedicineDetailsExtract.is_deleted == False
#             )
#         ).scalars().all()

#         if not blisters or not medicines:
#             raise ValueError("Verification incomplete")

#         if len(blisters) != len(medicines):
#             raise ValueError("Blister and medicine count mismatch")

#         # Build invoice
#         items = []
#         for b, m in zip(blisters, medicines):
#             items.append({
#                 "medicine_name": b.medicine_name,
#                 "batch_number": b.batch_number,
#                 "expiry_date": b.expiry_date,
#                 "unit_count": b.unit_count,
#                 "mrp": b.mrp,
#                 "hsn_code": m.hsn_code,
#                 "gst_percent": m.gst_percent,
#                 "schedule": m.schedule
#             })

#         invoice_json = {
#             "process_id": process_id,
#             "item_count": len(items),
#             "items": items
#         }

#         # Persist invoice
#         invoice = DummyInvoice(
#             process_id=process_id,
#             invoice_json=invoice_json
#         )
#         db.add(invoice)

#         # Update process status
#         process.status = ProcessStatus.COMPLETED
#         db.commit()

#         # Broadcast success
#         redis_client.publish(
#             "global_process_updates",
#             json.dumps({
#                 "process_id": process_id,
#                 "event": "DUMMY_INVOICE_CREATED",
#                 "data": invoice_json
#             })
#         )

#         return invoice_json

#     except Exception as exc:
#         db.rollback()

#         redis_client.publish(
#             "global_process_updates",
#             json.dumps({
#                 "process_id": process_id,
#                 "event": "INVOICE_FAILED",
#                 "error": str(exc)
#             })
#         )
#         raise exc

#     finally:
#         db.close()


@celery_app.task(
    bind=True,
    name="app.tasks.dummy_invoice_tasks.generate_dummy_invoice",
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3, "countdown": 5}
)
@celery_app.task(
    bind=True,
    name="app.tasks.dummy_invoice_tasks.generate_dummy_invoice",
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3, "countdown": 5}
)
def generate_dummy_invoice(self, process_id: str):

    db = SessionLocalSync()
    try:
        # 🔹 Validate process
        process = db.get(Process, process_id)
        if not process or process.is_deleted:
            raise ValueError("Invalid process")

        # 🔹 Fetch VERIFIED data (ALWAYS fresh)
        blisters = db.execute(
            select(BlisterScan).where(
                BlisterScan.process_id == process_id,
                BlisterScan.verified.is_(True),
                BlisterScan.is_deleted.is_(False)
            )
        ).scalars().all()

        medicines = db.execute(
            select(MedicineDetailsExtract).where(
                MedicineDetailsExtract.process_id == process_id,
                MedicineDetailsExtract.verified.is_(True),
                MedicineDetailsExtract.is_deleted.is_(False)
            )
        ).scalars().all()

        if not blisters or not medicines:
            raise ValueError("Verification incomplete")

        if len(blisters) != len(medicines):
            raise ValueError("Blister and medicine count mismatch")

        # 🔹 Build invoice items
        items = []
        for b, m in zip(blisters, medicines):
            items.append({
                "medicine_name": b.medicine_name,
                "batch_number": b.batch_number,
                "expiry_date": b.expiry_date,
                "unit_count": b.unit_count,
                "mrp": b.mrp,
                "hsn_code": m.hsn_code,
                "gst_percent": m.gst_percent,
                "schedule": m.schedule
            })

        invoice_json = {
            "process_id": process_id,
            "item_count": len(items),
            "items": items
        }

        # 🔹 Check existing invoice
        invoice = db.execute(
            select(DummyInvoice)
            .where(
                DummyInvoice.process_id == process_id,
                DummyInvoice.is_deleted.is_(False)
            )
        ).scalar_one_or_none()

        if invoice:
            # 🔁 UPDATE existing invoice
            invoice.invoice_json = invoice_json
            event = "DUMMY_INVOICE_UPDATED"
        else:
            # ➕ CREATE new invoice
            invoice = DummyInvoice(
                process_id=process_id,
                invoice_json=invoice_json
            )
            db.add(invoice)
            event = "DUMMY_INVOICE_CREATED"

        # 🔹 Update process status
        process.status = ProcessStatus.COMPLETED

        db.commit()

        # 🔹 Broadcast
        redis_client.publish(
            "global_process_updates",
            json.dumps({
                "process_id": process_id,
                "event": event,
                "data": invoice_json
            })
        )

        return invoice_json

    except Exception as exc:
        db.rollback()
        raise exc

    finally:
        db.close()

