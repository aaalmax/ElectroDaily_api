from fastapi import APIRouter, HTTPException, status, Depends
from src.pl.schemas import TeacherCreateRequest, TeacherResponse
from src.pl.dependencies import get_teacher_service
from src.bll.services import TeacherService
from src.bll.exceptions import TeacherNotFoundException, InvalidScheduleDataException, UserNotFoundException

router = APIRouter(prefix="/teachers", tags=["teachers"])


@router.post("/", response_model=TeacherResponse, status_code=status.HTTP_201_CREATED)
def create_teacher(
    teacher_data: TeacherCreateRequest,
    service: TeacherService = Depends(get_teacher_service)
):
    try:
        from src.bll.schemas import TeacherCreateSchema
        teacher_schema = TeacherCreateSchema(**teacher_data.model_dump())
        teacher = service.create_teacher(teacher_schema)
        return TeacherResponse.model_validate(teacher)
    except (InvalidScheduleDataException, UserNotFoundException) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{teacher_id}", response_model=TeacherResponse)
def get_teacher(
    teacher_id: int,
    service: TeacherService = Depends(get_teacher_service)
):
    try:
        teacher = service.get_teacher_by_id(teacher_id)
        return TeacherResponse.model_validate(teacher)
    except TeacherNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

