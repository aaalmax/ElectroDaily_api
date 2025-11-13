from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Generator
from src.dal.database import get_db
from src.dal.unit_of_work import UnitOfWork
from src.dal.models import User, UserRole
from src.bll.services import (
    UserService, GroupService, TeacherService, StudentService,
    DisciplineService, AuditoriumService, DepartmentService, ScheduleService
)
from src.bll.auth import decode_access_token
from src.bll.exceptions import UnauthorizedException

security = HTTPBearer()


def get_uow(db: Session = Depends(get_db)) -> Generator[UnitOfWork, None, None]:
    uow = UnitOfWork(db)
    try:
        yield uow
        uow.commit()
    except Exception:
        uow.rollback()
        raise


def get_user_service(uow: UnitOfWork = Depends(get_uow)) -> UserService:
    return UserService(uow)


def get_group_service(uow: UnitOfWork = Depends(get_uow)) -> GroupService:
    return GroupService(uow)


def get_teacher_service(uow: UnitOfWork = Depends(get_uow)) -> TeacherService:
    return TeacherService(uow)


def get_student_service(uow: UnitOfWork = Depends(get_uow)) -> StudentService:
    return StudentService(uow)


def get_discipline_service(uow: UnitOfWork = Depends(get_uow)) -> DisciplineService:
    return DisciplineService(uow)


def get_auditorium_service(uow: UnitOfWork = Depends(get_uow)) -> AuditoriumService:
    return AuditoriumService(uow)


def get_department_service(uow: UnitOfWork = Depends(get_uow)) -> DepartmentService:
    return DepartmentService(uow)


def get_schedule_service(uow: UnitOfWork = Depends(get_uow)) -> ScheduleService:
    return ScheduleService(uow)


def get_current_user_from_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    token = credentials.credentials
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user ID"
            )
    except UnauthorizedException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation error: {str(e)}"
        )
    
    try:
        if isinstance(user_id, str):
            user_id_int = int(user_id)
        else:
            user_id_int = int(user_id)
    except (ValueError, TypeError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token format: user_id must be a number, got {type(user_id).__name__}"
        )
    user = db.query(User).filter(User.id == user_id_int).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"User not found with ID: {user_id_int}"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is inactive"
        )
    return user
