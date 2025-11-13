from sqlalchemy.orm import Session
from src.dal.repositories import (
    UserRepository, GroupRepository, TeacherRepository, StudentRepository,
    DisciplineRepository, AuditoriumRepository, DepartmentRepository, ScheduleItemRepository
)


class UnitOfWork:
    def __init__(self, session: Session):
        self.session = session
        self.users = UserRepository(session)
        self.groups = GroupRepository(session)
        self.teachers = TeacherRepository(session)
        self.students = StudentRepository(session)
        self.disciplines = DisciplineRepository(session)
        self.auditoriums = AuditoriumRepository(session)
        self.departments = DepartmentRepository(session)
        self.schedule_items = ScheduleItemRepository(session)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        return False

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()
