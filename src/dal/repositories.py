from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import date, time
from src.dal.database import Base
from src.dal.models import UserRole

ModelType = TypeVar("ModelType", bound=Base)


class Repository(ABC, Generic[ModelType]):
    def __init__(self, session: Session, model: type[ModelType]):
        self.session = session
        self.model = model

    def get_by_id(self, id: int) -> Optional[ModelType]:
        return self.session.query(self.model).filter(self.model.id == id).first()

    def get_all(self) -> List[ModelType]:
        return self.session.query(self.model).all()

    def create(self, entity: ModelType) -> ModelType:
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, entity: ModelType) -> ModelType:
        self.session.merge(entity)
        self.session.flush()
        return entity

    def delete(self, entity: ModelType) -> None:
        self.session.delete(entity)
        self.session.flush()


class UserRepository(Repository):
    def __init__(self, session: Session):
        from src.dal.models import User
        super().__init__(session, User)

    def get_by_username(self, username: str):
        return self.session.query(self.model).filter(self.model.username == username).first()

    def get_by_email(self, email: str):
        return self.session.query(self.model).filter(self.model.email == email).first()


class GroupRepository(Repository):
    def __init__(self, session: Session):
        from src.dal.models import Group
        super().__init__(session, Group)

    def get_by_code(self, code: str):
        return self.session.query(self.model).filter(self.model.code == code).first()


class TeacherRepository(Repository):
    def __init__(self, session: Session):
        from src.dal.models import Teacher
        super().__init__(session, Teacher)

    def get_by_user_id(self, user_id: int):
        return self.session.query(self.model).filter(self.model.user_id == user_id).first()

    def get_by_department_id(self, department_id: int):
        return self.session.query(self.model).filter(self.model.department_id == department_id).all()


class StudentRepository(Repository):
    def __init__(self, session: Session):
        from src.dal.models import Student
        super().__init__(session, Student)

    def get_by_user_id(self, user_id: int):
        return self.session.query(self.model).filter(self.model.user_id == user_id).first()

    def get_by_group_id(self, group_id: int):
        return self.session.query(self.model).filter(self.model.group_id == group_id).all()


class DisciplineRepository(Repository):
    def __init__(self, session: Session):
        from src.dal.models import Discipline
        super().__init__(session, Discipline)

    def get_by_code(self, code: str):
        return self.session.query(self.model).filter(self.model.code == code).first()


class AuditoriumRepository(Repository):
    def __init__(self, session: Session):
        from src.dal.models import Auditorium
        super().__init__(session, Auditorium)

    def get_by_number(self, number: str):
        return self.session.query(self.model).filter(self.model.number == number).first()


class DepartmentRepository(Repository):
    def __init__(self, session: Session):
        from src.dal.models import Department
        super().__init__(session, Department)

    def get_by_code(self, code: str):
        return self.session.query(self.model).filter(self.model.code == code).first()


class ScheduleItemRepository(Repository):
    def __init__(self, session: Session):
        from src.dal.models import ScheduleItem
        super().__init__(session, ScheduleItem)

    def get_by_group_id(self, group_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None):
        query = self.session.query(self.model).filter(self.model.group_id == group_id)
        if start_date:
            query = query.filter(self.model.date >= start_date)
        if end_date:
            query = query.filter(self.model.date <= end_date)
        return query.order_by(self.model.date, self.model.start_time).all()

    def get_by_teacher_id(self, teacher_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None):
        query = self.session.query(self.model).filter(self.model.teacher_id == teacher_id)
        if start_date:
            query = query.filter(self.model.date >= start_date)
        if end_date:
            query = query.filter(self.model.date <= end_date)
        return query.order_by(self.model.date, self.model.start_time).all()

    def get_by_auditorium_id(self, auditorium_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None):
        query = self.session.query(self.model).filter(self.model.auditorium_id == auditorium_id)
        if start_date:
            query = query.filter(self.model.date >= start_date)
        if end_date:
            query = query.filter(self.model.date <= end_date)
        return query.order_by(self.model.date, self.model.start_time).all()

    def get_by_discipline_id(self, discipline_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None):
        query = self.session.query(self.model).filter(self.model.discipline_id == discipline_id)
        if start_date:
            query = query.filter(self.model.date >= start_date)
        if end_date:
            query = query.filter(self.model.date <= end_date)
        return query.order_by(self.model.date, self.model.start_time).all()

    def check_auditorium_conflict(self, auditorium_id: int, schedule_date: date, start_time: time, end_time: time, exclude_id: Optional[int] = None):
        query = self.session.query(self.model).filter(
            and_(
                self.model.auditorium_id == auditorium_id,
                self.model.date == schedule_date,
                or_(
                    and_(self.model.start_time <= start_time, self.model.end_time > start_time),
                    and_(self.model.start_time < end_time, self.model.end_time >= end_time),
                    and_(self.model.start_time >= start_time, self.model.end_time <= end_time)
                )
            )
        )
        if exclude_id:
            query = query.filter(self.model.id != exclude_id)
        return query.first() is not None

    def check_teacher_conflict(self, teacher_id: int, schedule_date: date, start_time: time, end_time: time, exclude_id: Optional[int] = None):
        query = self.session.query(self.model).filter(
            and_(
                self.model.teacher_id == teacher_id,
                self.model.date == schedule_date,
                or_(
                    and_(self.model.start_time <= start_time, self.model.end_time > start_time),
                    and_(self.model.start_time < end_time, self.model.end_time >= end_time),
                    and_(self.model.start_time >= start_time, self.model.end_time <= end_time)
                )
            )
        )
        if exclude_id:
            query = query.filter(self.model.id != exclude_id)
        return query.first() is not None
