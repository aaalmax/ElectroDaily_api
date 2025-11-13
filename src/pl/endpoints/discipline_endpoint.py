from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from src.pl.schemas import DisciplineCreateRequest, DisciplineResponse
from src.pl.dependencies import get_discipline_service
from src.bll.services import DisciplineService
from src.bll.exceptions import DisciplineNotFoundException, InvalidScheduleDataException

router = APIRouter(prefix="/disciplines", tags=["disciplines"])


@router.post("/", response_model=DisciplineResponse, status_code=status.HTTP_201_CREATED)
def create_discipline(
    discipline_data: DisciplineCreateRequest,
    service: DisciplineService = Depends(get_discipline_service)
):
    try:
        from src.bll.schemas import DisciplineCreateSchema
        discipline_schema = DisciplineCreateSchema(**discipline_data.model_dump())
        discipline = service.create_discipline(discipline_schema)
        return DisciplineResponse.model_validate(discipline)
    except InvalidScheduleDataException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{discipline_id}", response_model=DisciplineResponse)
def get_discipline(
    discipline_id: int,
    service: DisciplineService = Depends(get_discipline_service)
):
    try:
        discipline = service.get_discipline_by_id(discipline_id)
        return DisciplineResponse.model_validate(discipline)
    except DisciplineNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/", response_model=List[DisciplineResponse])
def get_all_disciplines(service: DisciplineService = Depends(get_discipline_service)):
    disciplines = service.get_all_disciplines()
    return [DisciplineResponse.model_validate(d) for d in disciplines]

