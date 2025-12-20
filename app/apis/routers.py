

from fastapi import APIRouter, UploadFile, Depends, HTTPException,File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import uuid4
from typing import Optional, List
import os
from app.core.database import get_db
from app.models.models import (
    Process, ProcessStatus,
    BlisterScan, MedicineDetailsExtract, DummyInvoice
)
from PIL import Image
from app.schemas.schemas import BlisterVerifySchema,MedicineVerifySchema
from app.models.models import BlisterImage

from app.tasks.blister_tasks import scan_blister
from app.tasks.medicine_tasks import lookup_medicine
from app.tasks.dummy_invoice_tasks import generate_dummy_invoice
from app.tasks.cleanup_tasks import soft_delete_process


router = APIRouter(prefix="/api")


UPLOAD_DIR = "media/blister_images"
MAX_MP = 5  # 5 megapixels

os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/process/start")
async def start_process(
    process_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    if process_id:
        res = await db.execute(
            select(Process).where(
                Process.id == process_id,
                Process.is_deleted == False
            )
        )
        if not res.scalar_one_or_none():
            raise HTTPException(404, "Process not found")
        return {"process_id": process_id}

    process_id = str(uuid4())
    process = Process(
        id=process_id,
        status=ProcessStatus.SCANNING
    )
    db.add(process)
    await db.commit()

    return {"process_id": process_id}


# @router.post("/blister/scan")
# async def scan_blister_api(
#     process_id: str,
#     image: UploadFile
# ):
#     # image save logic omitted
#     scan_blister.delay(process_id)

#     return {
#         "status": "BLISTER_SCAN_QUEUED",
#         "process_id": process_id
#     }


@router.post("/blister/scan")
async def scan_blister_api(
    process_id: str,
    image: UploadFile = File(...)
):
    # ---------- Validate image ----------
    try:
        img = Image.open(image.file)
        width, height = img.size
        megapixels = (width * height) / 1_000_000
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image file")

    if megapixels > MAX_MP:
        raise HTTPException(
            status_code=413,
            detail="Image size exceeds 5 megapixels"
        )

    # ---------- Save image ----------
    image.file.seek(0)
    filename = f"{uuid4().hex}_{image.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as f:
        f.write(await image.read())

    img_url = f"/{file_path.replace(os.sep, '/')}"

    # ---------- Trigger Celery ----------
    scan_blister.delay(
        process_id=process_id,
        img_url=img_url
    )

    return {
        "status": "BLISTER_SCAN_QUEUED",
        "process_id": process_id,
        "image_url": img_url,
        "megapixels": round(megapixels, 2)
    }



@router.get("/blister/results/{process_id}")
async def get_blister_results(
    process_id: str,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(
        select(BlisterScan).where(
            BlisterScan.process_id == process_id,
            BlisterScan.is_deleted == False
        )
    )
    return res.scalars().all()

@router.put("/blister/{blister_id}/verify")
async def verify_blister(
    blister_id: int,
    payload: BlisterVerifySchema,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(
        select(BlisterScan).where(
            BlisterScan.id == blister_id,
            BlisterScan.is_deleted == False
        )
    )
    blister = res.scalar_one_or_none()
    if not blister:
        raise HTTPException(404, "Blister not found")

    for k, v in payload.model_dump().items():
        setattr(blister, k, v)

    blister.verified = True

    await db.commit()
    return {"status": "BLISTER_VERIFIED"}

@router.post("/medicine/lookup")
async def lookup_medicine_api(
    process_id: str,
    blister_id:str,
    medicine_name: str
):
    lookup_medicine.delay(process_id,blister_id,medicine_name)

    return {"status": "MEDICINE_LOOKUP_QUEUED"}


@router.get("/medicine/results/{process_id}")
async def get_medicine_results(
    process_id: str,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(
        select(MedicineDetailsExtract).where(
            MedicineDetailsExtract.process_id == process_id,
            MedicineDetailsExtract.is_deleted == False
        )
    )
    return res.scalars().all()


@router.put("/medicine/{medicine_id}/verify")
async def verify_medicine(
    medicine_id: int,
    payload: MedicineVerifySchema,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(
        select(MedicineDetailsExtract).where(
            MedicineDetailsExtract.id == medicine_id,
            MedicineDetailsExtract.is_deleted == False
        )
    )
    med = res.scalar_one_or_none()
    if not med:
        raise HTTPException(404, "Medicine not found")

    for k, v in payload.model_dump().items():
        setattr(med, k, v)

    med.verified = True
    await db.commit()

    return {"status": "MEDICINE_VERIFIED"}

@router.post("/invoice/generate")
async def generate_invoice(process_id: str):
    generate_dummy_invoice.delay(process_id)
    return {"status": "INVOICE_GENERATION_QUEUED"}

@router.get("/invoice/{process_id}")
async def get_invoice(
    process_id: str,
    db: AsyncSession = Depends(get_db)
):
    res = await db.execute(
        select(DummyInvoice).where(
            DummyInvoice.process_id == process_id,
            DummyInvoice.is_deleted == False
        )
    )
    invoice = res.scalar_one_or_none()
    if not invoice:
        raise HTTPException(404, "Invoice not found")

    return invoice.invoice_json

@router.delete("/process/{process_id}")
async def delete_process(process_id: str):
    soft_delete_process.delay(process_id)
    return {"status": "PROCESS_DELETE_QUEUED"}


