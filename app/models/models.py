from datetime import datetime, timezone
import enum

from sqlalchemy import (
    Integer,
    String,
    Boolean,
    DateTime,
    JSON,
    Float,
    Enum,
    ForeignKey,
    func,
    UniqueConstraint
)
from sqlalchemy.orm import mapped_column, relationship
from app.core.database import Base


class ProcessStatus(enum.Enum):
    SCANNING = "SCANNING"
    AWAITING_VERIFICATION = "AWAITING_VERIFICATION"
    INVOICE_PENDING = "INVOICE_PENDING"
    COMPLETED = "COMPLETED"

class Process(Base):
    __tablename__ = "processes"

    id = mapped_column(String, primary_key=True)
    status = mapped_column(Enum(ProcessStatus), nullable=False)

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at = mapped_column(
        DateTime(timezone=True),
        onupdate=func.now()
    )

    is_deleted = mapped_column(Boolean, default=False)

    # Relationships
    blister_scans = relationship("BlisterScan", back_populates="process")
    medicine_extracts = relationship("MedicineDetailsExtract", back_populates="process")
    dummy_invoice = relationship("DummyInvoice", back_populates="process", uselist=False)



class BlisterScan(Base):
    __tablename__ = "blister_scans"

    id = mapped_column(Integer, primary_key=True)
    process_id = mapped_column(
        ForeignKey("processes.id", ondelete="CASCADE"),
        nullable=False
    )

    medicine_name = mapped_column(String(255), index=True)
    batch_number = mapped_column(String(100), index=True)
    expiry_date = mapped_column(String(7))        # YYYY-MM
    manufacturing_date = mapped_column(String(7))
    mrp = mapped_column(Float)
    unit_count = mapped_column(Integer)

    ai_confidence = mapped_column(Float)
    ai_raw_output = mapped_column(JSON)

    verified = mapped_column(Boolean, default=False)
    verified_by = mapped_column(String(100), nullable=True)

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    is_deleted = mapped_column(Boolean, default=False)

    # Relationships
    process = relationship("Process", back_populates="blister_scans")
    images = relationship("BlisterImage", back_populates="blister_scan")



class BlisterImage(Base):
    __tablename__ = "blister_images"

    id = mapped_column(Integer, primary_key=True) 
    blister_scan_id = mapped_column(
        ForeignKey("blister_scans.id", ondelete="CASCADE"),
        nullable=False
    )

    original_image_path = mapped_column(String, nullable=False)
    yolo_image_path = mapped_column(String, nullable=True)

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    blister_scan = relationship("BlisterScan", back_populates="images")

    
    
    
class MedicineDetailsExtract(Base):
    __tablename__ = "medicine_details_extracts"

    id = mapped_column(Integer, primary_key=True)

    process_id = mapped_column(
        ForeignKey("processes.id", ondelete="CASCADE"),
        nullable=False
    )
    
    blister_scan_id = mapped_column(
        ForeignKey("blister_scans.id", ondelete="CASCADE"),
        nullable=False
    )
    medicine_name = mapped_column(String(255), index=True)
    salt_composition = mapped_column(String(255))
    hsn_code = mapped_column(String(20))
    gst_percent = mapped_column(Float)
    schedule = mapped_column(String(20))

    ai_raw_output = mapped_column(JSON)

    verified = mapped_column(Boolean, default=False)
    verified_by = mapped_column(String(100), nullable=True)

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at = mapped_column(
        DateTime(timezone=True),
        onupdate=func.now()
    )

    is_deleted = mapped_column(Boolean, default=False)

    process = relationship("Process", back_populates="medicine_extracts")
    

class DummyInvoice(Base):
    __tablename__ = "dummy_invoices"
    __table_args__ = (
        UniqueConstraint("process_id", name="uq_dummy_invoice_process"),
    )

    id = mapped_column(Integer, primary_key=True)

    process_id = mapped_column(
        ForeignKey("processes.id", ondelete="CASCADE"),
        nullable=False
    )

    invoice_json = mapped_column(JSON, nullable=False)
    # header + list of 10 medicines

    generated_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    is_deleted = mapped_column(Boolean, default=False)

    process = relationship("Process", back_populates="dummy_invoice")
