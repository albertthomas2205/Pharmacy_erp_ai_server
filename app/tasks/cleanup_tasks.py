import json
import redis
from sqlalchemy import update
from app.core.celery_app import celery_app
from app.core.config import REDIS_URL
from app.core.database import SessionLocal
from app.models.models import (
    Process,
    BlisterScan,
    MedicineDetailsExtract,
    DummyInvoice
)

redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)


@celery_app.task(bind=True, name="app.tasks.cleanup_tasks.soft_delete_process")
def soft_delete_process(self, process_id: str):
    """
    Soft delete a process and all related records
    """

    db = SessionLocal()
    try:
        process = db.get(Process, process_id)
        if not process:
            return {"status": "PROCESS_NOT_FOUND"}

        # Soft delete process
        process.is_deleted = True

        # Soft delete related tables
        db.execute(
            update(BlisterScan)
            .where(BlisterScan.process_id == process_id)
            .values(is_deleted=True)
        )

        db.execute(
            update(MedicineDetailsExtract)
            .where(MedicineDetailsExtract.process_id == process_id)
            .values(is_deleted=True)
        )

        db.execute(
            update(DummyInvoice)
            .where(DummyInvoice.process_id == process_id)
            .values(is_deleted=True)
        )

        db.commit()

        redis_client.publish(
            "global_process_updates",
            json.dumps({
                "process_id": process_id,
                "event": "PROCESS_SOFT_DELETED"
            })
        )

        return {"status": "PROCESS_SOFT_DELETED"}

    except Exception as exc:
        db.rollback()

        redis_client.publish(
            "global_process_updates",
            json.dumps({
                "process_id": process_id,
                "event": "PROCESS_DELETE_FAILED",
                "error": str(exc)
            })
        )
        raise exc

    finally:
        db.close()
