from fastapi import FastAPI, status, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session

from database import engine, Base, get_db
import parking_service

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    response_obj = parking_service.create_response(
        statusCode=exc.status_code,
        message=exc.detail,
        error="Bad Request" if exc.status_code == 400 else "Not Found",
        path=request.url.path
    )
    return JSONResponse(status_code=exc.status_code, content=response_obj.model_dump())

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    response_obj = parking_service.create_response(
        statusCode=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Dữ liệu đầu vào không hợp lệ",
        error=exc.errors(),
        path=request.url.path
    )
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content=response_obj.model_dump())

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    response_obj = parking_service.create_response(
        statusCode=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Đã xảy ra lỗi hệ thống nội bộ",
        error=str(exc),
        path=request.url.path
    )
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content=response_obj.model_dump())

@app.post("/parking-slots", status_code=status.HTTP_201_CREATED, response_model=parking_service.BaseResponse)
def add_parking_slot(request: Request, slot_data: parking_service.ParkingSlotCreate, db: Session = Depends(get_db)):
    new_slot = parking_service.create_parking_slot(db, slot_data)
    
    return parking_service.create_response(
        statusCode=status.HTTP_201_CREATED,
        message="Thêm vị trí đỗ xe thành công",
        path=request.url.path,
        data={
            "id": new_slot.id,
            "slot_code": new_slot.slot_code,
            "zone_name": new_slot.zone_name,
            "max_weight": new_slot.max_weight,
            "is_available": new_slot.is_available
        }
    )

@app.get("/parking-slots", status_code=status.HTTP_200_OK, response_model=parking_service.BaseResponse)
def get_all_parking_slots_api(request: Request, db: Session = Depends(get_db)):
    slots = parking_service.get_all_parking_slots(db)
    
    return parking_service.create_response(
        statusCode=status.HTTP_200_OK,
        message="Lấy danh sách vị trí đỗ xe thành công",
        path=request.url.path,
        data=slots
    )

@app.get("/parking-slots/{slot_id}", status_code=status.HTTP_200_OK, response_model=parking_service.BaseResponse)
def get_parking_slot_detail_api(request: Request, slot_id: int, db: Session = Depends(get_db)):
    slot = parking_service.get_parking_slot_by_id(db, slot_id)
    
    return parking_service.create_response(
        statusCode=status.HTTP_200_OK,
        message="Lấy thông tin chi tiết vị trí đỗ xe thành công",
        path=request.url.path,
        data={
            "id": slot.id,
            "slot_code": slot.slot_code,
            "zone_name": slot.zone_name,
            "max_weight": slot.max_weight,
            "is_available": slot.is_available
        }
    )