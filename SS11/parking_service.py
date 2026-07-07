from sqlalchemy.orm import Session
from datetime import datetime
from models import ParkingSlotModel
from pydantic import BaseModel,Field
from typing import Any,Optional
from datetime import datetime
from fastapi import HTTPException, status

# Cac class can thiet

class ParkingSlotCreate(BaseModel):
    slot_code:str
    zone_name : str = Field(min_length=3, description="Tên khu vực tối thiểu 3 ký tự")
    max_weight: int = Field(gt=0, description="Tải trọng phải lớn hơn 0")
    is_available: bool = True

class BaseResponse(BaseModel):
    statusCode: int
    message: str
    error: Optional[Any] = None
    data: Optional[Any] = None
    path: str
    timestamp: str

# Tao response
def create_response(statusCode: int, message: str, path: str, error: Any = None, data: Any = None) -> BaseResponse:
    return BaseResponse(
        statusCode=statusCode,
        message=message,
        error=error,
        data=data,
        path=path,
        timestamp=datetime.now().isoformat()
    )


# Ham them moi cho gui xe
def create_parking_slot(db:Session,slot_data:ParkingSlotCreate):
    try:
        existing_slot = db.query(ParkingSlotModel).filter(ParkingSlotModel.slot_code == slot_data.slot_code).first()
        if existing_slot:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã vị trí đỗ xe đã tồn tại"
            )
        new_slot = ParkingSlotModel(
            slot_code=slot_data.slot_code,
            zone_name=slot_data.zone_name,
            max_weight=slot_data.max_weight,
            is_available=slot_data.is_available
        )
        db.add(new_slot)
        db.commit()
        db.refresh(new_slot)
        return new_slot
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise Exception(f"Database error: {str(e)}")
    
def get_all_parking_slots(db: Session):
    return db.query(ParkingSlotModel).all()

def get_parking_slot_by_id(db: Session, slot_id: int):
    slot = db.query(ParkingSlotModel).filter(ParkingSlotModel.id == slot_id).first()
    if not slot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Parking slot not found"
        )
    return slot
