from celery import Celery
from app.core.config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND

celery_app = Celery(
    "pharmacy",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.blister_tasks",
        "app.tasks.medicine_tasks",
        "app.tasks.invoice_tasks",
        "app.tasks.dummy_invoice_tasks"
    ],
)

celery_app.conf.task_track_started = True
