from pydantic import BaseModel

# class BlisterResponse(BaseModel):
#     medicine_name: str
#     batch: str
#     expiry: str
#     qty: int

# from pydantic import BaseModel

# class MedicineLookupResponse(BaseModel):
#     salt: str
#     hsn: str
#     gst: str
# class InvoiceItem(BaseModel):
#     medicine_name: str
#     batch: str
#     qty: int
#     price: float

# class InvoiceResponse(BaseModel):
#     supplier: str
#     total: float
#     items: list[InvoiceItem]


class BlisterVerifySchema(BaseModel):
    medicine_name: str 
    batch_number: str
    expiry_date: str 
    manufacturing_date: str 
    mrp: float
    unit_count: int 


class MedicineVerifySchema(BaseModel):
    salt_composition: str
    hsn_code: str 
    gst_percent: float
    schedule: str
