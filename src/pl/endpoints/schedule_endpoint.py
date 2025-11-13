from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from src.pl.schemas import (
    ScheduleItemCreateRequest, ScheduleItemUpdateRequest, ScheduleItemResponse,
    ScheduleFilterRequest
)
from src.pl.dependencies import get_schedule_service, get_current_user_from_token, get_uow
from src.bll.services import ScheduleService
from src.dal.unit_of_work import UnitOfWork
from src.bll.exceptions import (
    ScheduleItemNotFoundException, InvalidScheduleDataException, ConflictException,
    ForbiddenException
)
from src.dal.models import User, UserRole
from src.bll.auth import PermissionChecker
from src.bll.schemas import ScheduleFilterSchema

router = APIRouter(prefix="/schedule", tags=["schedule"])


@router.post("/", response_model=ScheduleItemResponse, status_code=status.HTTP_201_CREATED)
def create_schedule_item(
    schedule_data: ScheduleItemCreateRequest,
    service: ScheduleService = Depends(get_schedule_service),
    current_user: User = Depends(get_current_user_from_token)
):
    try:
        PermissionChecker.check_permission(current_user.role, PermissionChecker.can_modify_schedule)
        from src.bll.schemas import ScheduleItemCreateSchema
        schedule_schema = ScheduleItemCreateSchema(**schedule_data.model_dump())
        item = service.create_schedule_item(schedule_schema)
        return ScheduleItemResponse.model_validate(item)
    except ForbiddenException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except InvalidScheduleDataException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except ConflictException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        import traceback
        error_detail = f"Internal server error: {str(e)}\n{traceback.format_exc()}"
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail
        )


@router.get("/{item_id}", response_model=ScheduleItemResponse)
def get_schedule_item(
    item_id: int,
    service: ScheduleService = Depends(get_schedule_service),
    current_user: User = Depends(get_current_user_from_token)
):
    try:
        item = service.get_schedule_item_by_id(item_id)
        return ScheduleItemResponse.model_validate(item)
    except ScheduleItemNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/", response_model=List[ScheduleItemResponse])
def get_schedule(
    filter_data: ScheduleFilterRequest = Depends(),
    service: ScheduleService = Depends(get_schedule_service),
    current_user: User = Depends(get_current_user_from_token),
    uow: UnitOfWork = Depends(get_uow)
):
    try:
        from src.bll.schemas import ScheduleFilterSchema
        from src.bll.services import TeacherService, StudentService
        filter_schema = ScheduleFilterSchema(**filter_data.model_dump())
        
        if current_user.role == UserRole.TEACHER:
            teacher_service = TeacherService(uow)
            teacher = teacher_service.get_teacher_by_user_id(current_user.id)
            if not filter_schema.teacher_id:
                filter_schema.teacher_id = teacher.id
            elif filter_schema.teacher_id != teacher.id:
                PermissionChecker.check_permission(current_user.role, PermissionChecker.can_view_all_schedule)
        elif current_user.role == UserRole.STUDENT:
            student_service = StudentService(uow)
            student = student_service.get_student_by_user_id(current_user.id)
            if not filter_schema.group_id:
                filter_schema.group_id = student.group_id
            elif filter_schema.group_id != student.group_id:
                PermissionChecker.check_permission(current_user.role, PermissionChecker.can_view_all_schedule)
        
        items = service.get_schedule_by_filter(filter_schema, current_user.role, current_user.id)
        return [ScheduleItemResponse.model_validate(item) for item in items]
    except ForbiddenException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.put("/{item_id}", response_model=ScheduleItemResponse)
def update_schedule_item(
    item_id: int,
    schedule_data: ScheduleItemUpdateRequest,
    service: ScheduleService = Depends(get_schedule_service),
    current_user: User = Depends(get_current_user_from_token)
):
    try:
        PermissionChecker.check_permission(current_user.role, PermissionChecker.can_modify_schedule)
        from src.bll.schemas import ScheduleItemUpdateSchema
        schedule_schema = ScheduleItemUpdateSchema(**schedule_data.model_dump())
        item = service.update_schedule_item(item_id, schedule_schema)
        return ScheduleItemResponse.model_validate(item)
    except ForbiddenException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except ScheduleItemNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except InvalidScheduleDataException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except ConflictException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_schedule_item(
    item_id: int,
    service: ScheduleService = Depends(get_schedule_service),
    current_user: User = Depends(get_current_user_from_token)
):
    try:
        PermissionChecker.check_permission(current_user.role, PermissionChecker.can_modify_schedule)
        service.delete_schedule_item(item_id)
    except ForbiddenException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except ScheduleItemNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

