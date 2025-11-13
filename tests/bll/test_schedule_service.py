import pytest
from datetime import date, time
from unittest.mock import MagicMock
from src.bll.services import ScheduleService
from src.bll.schemas import ScheduleItemCreateSchema, ScheduleItemUpdateSchema
from src.bll.exceptions import (
    ScheduleItemNotFoundException, InvalidScheduleDataException, ConflictException,
    DisciplineNotFoundException, TeacherNotFoundException, GroupNotFoundException,
    AuditoriumNotFoundException
)
from src.dal.models import ScheduleItem, Discipline, Teacher, Group, Auditorium


class TestScheduleService:
    def test_create_schedule_item_success(self, schedule_service, mock_uow):
        schedule_data = ScheduleItemCreateSchema(
            date=date(2024, 1, 15),
            start_time=time(9, 0),
            end_time=time(10, 30),
            discipline_id=1,
            teacher_id=1,
            group_id=1,
            auditorium_id=1
        )

        discipline = MagicMock(spec=Discipline)
        discipline.id = 1
        teacher = MagicMock(spec=Teacher)
        teacher.id = 1
        group = MagicMock(spec=Group)
        group.id = 1
        auditorium = MagicMock(spec=Auditorium)
        auditorium.id = 1

        created_item = ScheduleItem(
            id=1,
            date=schedule_data.date,
            start_time=schedule_data.start_time,
            end_time=schedule_data.end_time,
            discipline_id=schedule_data.discipline_id,
            teacher_id=schedule_data.teacher_id,
            group_id=schedule_data.group_id,
            auditorium_id=schedule_data.auditorium_id,
            lesson_type=None,
            notes=None
        )

        mock_uow.disciplines.get_by_id.return_value = discipline
        mock_uow.teachers.get_by_id.return_value = teacher
        mock_uow.groups.get_by_id.return_value = group
        mock_uow.auditoriums.get_by_id.return_value = auditorium
        mock_uow.schedule_items.check_auditorium_conflict.return_value = False
        mock_uow.schedule_items.check_teacher_conflict.return_value = False
        mock_uow.schedule_items.create.return_value = created_item

        result = schedule_service.create_schedule_item(schedule_data)

        assert result.id == 1
        assert result.date == schedule_data.date
        assert result.discipline_id == schedule_data.discipline_id
        mock_uow.schedule_items.create.assert_called_once()

    def test_create_schedule_item_invalid_time_raises_exception(self, schedule_service, mock_uow):
        schedule_data = ScheduleItemCreateSchema(
            date=date(2024, 1, 15),
            start_time=time(10, 0),
            end_time=time(9, 0),
            discipline_id=1,
            teacher_id=1,
            group_id=1,
            auditorium_id=1
        )

        with pytest.raises(InvalidScheduleDataException) as exc_info:
            schedule_service.create_schedule_item(schedule_data)

        assert "End time must be after start time" in str(exc_info.value)
        mock_uow.schedule_items.create.assert_not_called()

    def test_create_schedule_item_auditorium_conflict_raises_exception(self, schedule_service, mock_uow):
        schedule_data = ScheduleItemCreateSchema(
            date=date(2024, 1, 15),
            start_time=time(9, 0),
            end_time=time(10, 30),
            discipline_id=1,
            teacher_id=1,
            group_id=1,
            auditorium_id=1
        )

        discipline = MagicMock()
        teacher = MagicMock()
        group = MagicMock()
        auditorium = MagicMock()

        mock_uow.disciplines.get_by_id.return_value = discipline
        mock_uow.teachers.get_by_id.return_value = teacher
        mock_uow.groups.get_by_id.return_value = group
        mock_uow.auditoriums.get_by_id.return_value = auditorium
        mock_uow.schedule_items.check_auditorium_conflict.return_value = True

        with pytest.raises(ConflictException) as exc_info:
            schedule_service.create_schedule_item(schedule_data)

        assert "Auditorium is already occupied" in str(exc_info.value)
        mock_uow.schedule_items.create.assert_not_called()

    def test_get_schedule_item_success(self, schedule_service, mock_uow):
        item_id = 1
        item = ScheduleItem(
            id=item_id,
            date=date(2024, 1, 15),
            start_time=time(9, 0),
            end_time=time(10, 30),
            discipline_id=1,
            teacher_id=1,
            group_id=1,
            auditorium_id=1,
            lesson_type=None,
            notes=None
        )

        mock_uow.schedule_items.get_by_id.return_value = item

        result = schedule_service.get_schedule_item_by_id(item_id)

        assert result.id == item_id
        mock_uow.schedule_items.get_by_id.assert_called_once_with(item_id)

    def test_get_schedule_item_not_found_raises_exception(self, schedule_service, mock_uow):
        item_id = 999

        mock_uow.schedule_items.get_by_id.return_value = None

        with pytest.raises(ScheduleItemNotFoundException) as exc_info:
            schedule_service.get_schedule_item_by_id(item_id)

        assert f"Schedule item with id {item_id} not found" in str(exc_info.value)
        mock_uow.schedule_items.get_by_id.assert_called_once_with(item_id)

    def test_delete_schedule_item_success(self, schedule_service, mock_uow):
        item_id = 1
        item = ScheduleItem(
            id=item_id,
            date=date(2024, 1, 15),
            start_time=time(9, 0),
            end_time=time(10, 30),
            discipline_id=1,
            teacher_id=1,
            group_id=1,
            auditorium_id=1,
            lesson_type=None,
            notes=None
        )

        mock_uow.schedule_items.get_by_id.return_value = item

        schedule_service.delete_schedule_item(item_id)

        mock_uow.schedule_items.delete.assert_called_once_with(item)

    def test_delete_schedule_item_not_found_raises_exception(self, schedule_service, mock_uow):
        item_id = 999

        mock_uow.schedule_items.get_by_id.return_value = None

        with pytest.raises(ScheduleItemNotFoundException) as exc_info:
            schedule_service.delete_schedule_item(item_id)

        assert f"Schedule item with id {item_id} not found" in str(exc_info.value)
        mock_uow.schedule_items.delete.assert_not_called()

