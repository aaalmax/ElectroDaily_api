import pytest
from unittest.mock import MagicMock
from src.dal.unit_of_work import UnitOfWork
from src.bll.services import ScheduleService, GroupService, TeacherService


@pytest.fixture
def mock_uow():
    uow = MagicMock(spec=UnitOfWork)
    uow.users = MagicMock()
    uow.groups = MagicMock()
    uow.teachers = MagicMock()
    uow.students = MagicMock()
    uow.disciplines = MagicMock()
    uow.auditoriums = MagicMock()
    uow.departments = MagicMock()
    uow.schedule_items = MagicMock()
    return uow


@pytest.fixture
def schedule_service(mock_uow):
    return ScheduleService(mock_uow)


@pytest.fixture
def group_service(mock_uow):
    return GroupService(mock_uow)


@pytest.fixture
def teacher_service(mock_uow):
    return TeacherService(mock_uow)
