from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from src.pl.schemas import GroupCreateRequest, GroupResponse
from src.pl.dependencies import get_group_service
from src.bll.services import GroupService
from src.bll.exceptions import GroupNotFoundException, InvalidScheduleDataException

router = APIRouter(prefix="/groups", tags=["groups"])


@router.post("/", response_model=GroupResponse, status_code=status.HTTP_201_CREATED)
def create_group(
    group_data: GroupCreateRequest,
    service: GroupService = Depends(get_group_service)
):
    try:
        from src.bll.schemas import GroupCreateSchema
        group_schema = GroupCreateSchema(**group_data.model_dump())
        result = service.create_group(group_schema)
        return GroupResponse(
            id=result.id,
            name=result.name,
            code=result.code
        )
    except InvalidScheduleDataException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        import traceback
        error_detail = f"Internal server error: {str(e)}\n{traceback.format_exc()}"
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_detail
        )


@router.get("/{group_id}", response_model=GroupResponse)
def get_group(
    group_id: int,
    service: GroupService = Depends(get_group_service)
):
    try:
        group = service.get_group_by_id(group_id)
        return GroupResponse.model_validate(group)
    except GroupNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/", response_model=List[GroupResponse])
def get_all_groups(service: GroupService = Depends(get_group_service)):
    groups = service.get_all_groups()
    return [GroupResponse.model_validate(group) for group in groups]

