from pydantic import BaseModel, EmailStr
from datetime import date, time
from typing import Optional, List
from src.dal.models import UserRole


class UserCreateSchema(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: UserRole


class UserSchema(BaseModel):
    id: int
    username: str
    email: str
    role: UserRole
    is_active: bool

    class Config:
        from_attributes = True


class GroupCreateSchema(BaseModel):
    name: str
    code: Optional[str] = None


class GroupSchema(BaseModel):
    id: int
    name: str
    code: Optional[str]

    class Config:
        from_attributes = True


class TeacherCreateSchema(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    department_id: Optional[int] = None


class TeacherSchema(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    middle_name: Optional[str]
    department_id: Optional[int]

    class Config:
        from_attributes = True


class StudentCreateSchema(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    group_id: int


class StudentSchema(BaseModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    middle_name: Optional[str]
    group_id: int

    class Config:
        from_attributes = True


class DisciplineCreateSchema(BaseModel):
    name: str
    code: Optional[str] = None
    description: Optional[str] = None


class DisciplineSchema(BaseModel):
    id: int
    name: str
    code: Optional[str]
    description: Optional[str]

    class Config:
        from_attributes = True


class AuditoriumCreateSchema(BaseModel):
    number: str
    building: Optional[str] = None
    capacity: Optional[int] = None
    equipment: Optional[str] = None


class AuditoriumSchema(BaseModel):
    id: int
    number: str
    building: Optional[str]
    capacity: Optional[int]
    equipment: Optional[str]

    class Config:
        from_attributes = True


class DepartmentCreateSchema(BaseModel):
    name: str
    code: Optional[str] = None


class DepartmentSchema(BaseModel):
    id: int
    name: str
    code: Optional[str]

    class Config:
        from_attributes = True


class ScheduleItemCreateSchema(BaseModel):
    date: date
    start_time: time
    end_time: time
    discipline_id: int
    teacher_id: int
    group_id: int
    auditorium_id: int
    lesson_type: Optional[str] = None
    notes: Optional[str] = None


class ScheduleItemUpdateSchema(BaseModel):
    date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    discipline_id: Optional[int] = None
    teacher_id: Optional[int] = None
    group_id: Optional[int] = None
    auditorium_id: Optional[int] = None
    lesson_type: Optional[str] = None
    notes: Optional[str] = None


class ScheduleItemSchema(BaseModel):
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


class ScheduleFilterSchema(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    group_id: Optional[int] = None
    teacher_id: Optional[int] = None
    auditorium_id: Optional[int] = None
    discipline_id: Optional[int] = None
