from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from src.pl.schemas import AuditoriumCreateRequest, AuditoriumResponse
from src.pl.dependencies import get_auditorium_service
from src.bll.services import AuditoriumService
from src.bll.exceptions import AuditoriumNotFoundException, InvalidScheduleDataException

router = APIRouter(prefix="/auditoriums", tags=["auditoriums"])


@router.post("/", response_model=AuditoriumResponse, status_code=status.HTTP_201_CREATED)
def create_auditorium(
    auditorium_data: AuditoriumCreateRequest,
    service: AuditoriumService = Depends(get_auditorium_service)
):
    try:
        from src.bll.schemas import AuditoriumCreateSchema
        auditorium_schema = AuditoriumCreateSchema(**auditorium_data.model_dump())
        auditorium = service.create_auditorium(auditorium_schema)
        return AuditoriumResponse.model_validate(auditorium)
    except InvalidScheduleDataException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{auditorium_id}", response_model=AuditoriumResponse)
def get_auditorium(
    auditorium_id: int,
    service: AuditoriumService = Depends(get_auditorium_service)
):
    try:
        auditorium = service.get_auditorium_by_id(auditorium_id)
        return AuditoriumResponse.model_validate(auditorium)
    except AuditoriumNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/", response_model=List[AuditoriumResponse])
def get_all_auditoriums(service: AuditoriumService = Depends(get_auditorium_service)):
    auditoriums = service.get_all_auditoriums()
    return [AuditoriumResponse.model_validate(a) for a in auditoriums]

