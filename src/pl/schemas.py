from pydantic import BaseModel, EmailStr
from datetime import date, time
from typing import Optional, List
from src.dal.models import UserRole


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class UserCreateRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: UserRole


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: UserRole
    is_active: bool

    class Config:
        from_attributes = True


class GroupCreateRequest(BaseModel):
    name: str
    code: Optional[str] = None


class GroupResponse(BaseModel):
    id: int
    name: str
    code: Optional[str]

    class Config:
        from_attributes = True


class TeacherCreateRequest(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    department_id: Optional[int] = None


class TeacherResponse(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    middle_name: Optional[str]
    department_id: Optional[int]

    class Config:
        from_attributes = True


class StudentCreateRequest(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    group_id: int


class StudentResponse(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    middle_name: Optional[str]
    group_id: int

    class Config:
        from_attributes = True


class DisciplineCreateRequest(BaseModel):
    name: str
    code: Optional[str] = None
    description: Optional[str] = None


class DisciplineResponse(BaseModel):
    id: int
    name: str
    code: Optional[str]
    description: Optional[str]

    class Config:
        from_attributes = True


class AuditoriumCreateRequest(BaseModel):
    number: str
    building: Optional[str] = None
    capacity: Optional[int] = None
    equipment: Optional[str] = None


class AuditoriumResponse(BaseModel):
    id: int
    number: str
    building: Optional[str]
    capacity: Optional[int]
    equipment: Optional[str]

    class Config:
        from_attributes = True


class DepartmentCreateRequest(BaseModel):
    name: str
    code: Optional[str] = None


class DepartmentResponse(BaseModel):
    id: int
    name: str
    code: Optional[str]

    class Config:
        from_attributes = True


class ScheduleItemCreateRequest(BaseModel):
    date: date
    start_time: time
    end_time: time
    discipline_id: int
    teacher_id: int
    group_id: int
    auditorium_id: int
    lesson_type: Optional[str] = None
    notes: Optional[str] = None


class ScheduleItemUpdateRequest(BaseModel):
    date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    discipline_id: Optional[int] = None
    teacher_id: Optional[int] = None
    group_id: Optional[int] = None
    auditorium_id: Optional[int] = None
    lesson_type: Optional[str] = None
    notes: Optional[str] = None


class ScheduleItemResponse(BaseModel):
    id: int
    date: date
    start_time: time
    end_time: time
    discipline_id: int
    teacher_id: int
    group_id: int
    auditorium_id: int
    lesson_type: Optional[str]
    notes: Optional[str]

    class Config:
        from_attributes = True


class ScheduleFilterRequest(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    group_id: Optional[int] = None
    teacher_id: Optional[int] = None
    auditorium_id: Optional[int] = None
    discipline_id: Optional[int] = None
