from datetime import date, time
from typing import List, Optional
from src.dal.unit_of_work import UnitOfWork
from src.dal.models import (
    User, Group, Teacher, Student, Discipline, Auditorium, Department, ScheduleItem, UserRole
)
from src.bll.schemas import (
    UserCreateSchema, UserSchema, GroupCreateSchema, GroupSchema,
    TeacherCreateSchema, TeacherSchema, StudentCreateSchema, StudentSchema,
    DisciplineCreateSchema, DisciplineSchema, AuditoriumCreateSchema, AuditoriumSchema,
    DepartmentCreateSchema, DepartmentSchema, ScheduleItemCreateSchema,
    ScheduleItemUpdateSchema, ScheduleItemSchema, ScheduleFilterSchema
)
from src.bll.exceptions import (
    ScheduleItemNotFoundException, InvalidScheduleDataException, ConflictException,
    UserNotFoundException, GroupNotFoundException, TeacherNotFoundException,
    DisciplineNotFoundException, AuditoriumNotFoundException, DepartmentNotFoundException
)
from src.bll.auth import get_password_hash, PermissionChecker


class UserService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_user(self, user_data: UserCreateSchema) -> UserSchema:
        existing_user = self.uow.users.get_by_username(user_data.username)
        if existing_user:
            raise InvalidScheduleDataException("Username already exists")

        existing_email = self.uow.users.get_by_email(user_data.email)
        if existing_email:
            raise InvalidScheduleDataException("Email already exists")

        user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            role=user_data.role,
            is_active=True
        )

        created_user = self.uow.users.create(user)
        return UserSchema.model_validate(created_user)

    def get_user_by_id(self, user_id: int) -> UserSchema:
        user = self.uow.users.get_by_id(user_id)
        if not user:
            raise UserNotFoundException(f"User with id {user_id} not found")
        return UserSchema.model_validate(user)


class GroupService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_group(self, group_data: GroupCreateSchema) -> GroupSchema:
        if group_data.code:
            existing = self.uow.groups.get_by_code(group_data.code)
            if existing:
                raise InvalidScheduleDataException("Group code already exists")

        group = Group(name=group_data.name, code=group_data.code)
        created_group = self.uow.groups.create(group)
        return GroupSchema.model_validate(created_group)

    def get_group_by_id(self, group_id: int) -> GroupSchema:
        group = self.uow.groups.get_by_id(group_id)
        if not group:
            raise GroupNotFoundException(f"Group with id {group_id} not found")
        return GroupSchema.model_validate(group)

    def get_all_groups(self) -> List[GroupSchema]:
        groups = self.uow.groups.get_all()
        return [GroupSchema.model_validate(group) for group in groups]


class TeacherService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_teacher(self, teacher_data: TeacherCreateSchema) -> TeacherSchema:
        user = self.uow.users.get_by_id(teacher_data.user_id)
        if not user:
            raise UserNotFoundException(f"User with id {teacher_data.user_id} not found")

        existing_teacher = self.uow.teachers.get_by_user_id(teacher_data.user_id)
        if existing_teacher:
            raise InvalidScheduleDataException("Teacher already exists for this user")

        teacher = Teacher(
            user_id=teacher_data.user_id,
            first_name=teacher_data.first_name,
            last_name=teacher_data.last_name,
            middle_name=teacher_data.middle_name,
            department_id=teacher_data.department_id
        )

        created_teacher = self.uow.teachers.create(teacher)
        return TeacherSchema.model_validate(created_teacher)

    def get_teacher_by_id(self, teacher_id: int) -> TeacherSchema:
        teacher = self.uow.teachers.get_by_id(teacher_id)
        if not teacher:
            raise TeacherNotFoundException(f"Teacher with id {teacher_id} not found")
        return TeacherSchema.model_validate(teacher)

    def get_teacher_by_user_id(self, user_id: int) -> TeacherSchema:
        teacher = self.uow.teachers.get_by_user_id(user_id)
        if not teacher:
            raise TeacherNotFoundException(f"Teacher with user_id {user_id} not found")
        return TeacherSchema.model_validate(teacher)


class StudentService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_student(self, student_data: StudentCreateSchema) -> StudentSchema:
        user = self.uow.users.get_by_id(student_data.user_id)
        if not user:
            raise UserNotFoundException(f"User with id {student_data.user_id} not found")

        group = self.uow.groups.get_by_id(student_data.group_id)
        if not group:
            raise GroupNotFoundException(f"Group with id {student_data.group_id} not found")

        existing_student = self.uow.students.get_by_user_id(student_data.user_id)
        if existing_student:
            raise InvalidScheduleDataException("Student already exists for this user")

        student = Student(
            user_id=student_data.user_id,
            first_name=student_data.first_name,
            last_name=student_data.last_name,
            middle_name=student_data.middle_name,
            group_id=student_data.group_id
        )

        created_student = self.uow.students.create(student)
        return StudentSchema.model_validate(created_student)

    def get_student_by_user_id(self, user_id: int) -> StudentSchema:
        student = self.uow.students.get_by_user_id(user_id)
        if not student:
            raise UserNotFoundException(f"Student with user_id {user_id} not found")
        return StudentSchema.model_validate(student)


class DisciplineService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_discipline(self, discipline_data: DisciplineCreateSchema) -> DisciplineSchema:
        if discipline_data.code:
            existing = self.uow.disciplines.get_by_code(discipline_data.code)
            if existing:
                raise InvalidScheduleDataException("Discipline code already exists")

        discipline = Discipline(
            name=discipline_data.name,
            code=discipline_data.code,
            description=discipline_data.description
        )

        created_discipline = self.uow.disciplines.create(discipline)
        return DisciplineSchema.model_validate(created_discipline)

    def get_discipline_by_id(self, discipline_id: int) -> DisciplineSchema:
        discipline = self.uow.disciplines.get_by_id(discipline_id)
        if not discipline:
            raise DisciplineNotFoundException(f"Discipline with id {discipline_id} not found")
        return DisciplineSchema.model_validate(discipline)

    def get_all_disciplines(self) -> List[DisciplineSchema]:
        disciplines = self.uow.disciplines.get_all()
        return [DisciplineSchema.model_validate(d) for d in disciplines]


class AuditoriumService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_auditorium(self, auditorium_data: AuditoriumCreateSchema) -> AuditoriumSchema:
        existing = self.uow.auditoriums.get_by_number(auditorium_data.number)
        if existing:
            raise InvalidScheduleDataException("Auditorium number already exists")

        auditorium = Auditorium(
            number=auditorium_data.number,
            building=auditorium_data.building,
            capacity=auditorium_data.capacity,
            equipment=auditorium_data.equipment
        )

        created_auditorium = self.uow.auditoriums.create(auditorium)
        return AuditoriumSchema.model_validate(created_auditorium)

    def get_auditorium_by_id(self, auditorium_id: int) -> AuditoriumSchema:
        auditorium = self.uow.auditoriums.get_by_id(auditorium_id)
        if not auditorium:
            raise AuditoriumNotFoundException(f"Auditorium with id {auditorium_id} not found")
        return AuditoriumSchema.model_validate(auditorium)

    def get_all_auditoriums(self) -> List[AuditoriumSchema]:
        auditoriums = self.uow.auditoriums.get_all()
        return [AuditoriumSchema.model_validate(a) for a in auditoriums]


class DepartmentService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_department(self, department_data: DepartmentCreateSchema) -> DepartmentSchema:
        if department_data.code:
            existing = self.uow.departments.get_by_code(department_data.code)
            if existing:
                raise InvalidScheduleDataException("Department code already exists")

        department = Department(name=department_data.name, code=department_data.code)
        created_department = self.uow.departments.create(department)
        return DepartmentSchema.model_validate(created_department)

    def get_department_by_id(self, department_id: int) -> DepartmentSchema:
        department = self.uow.departments.get_by_id(department_id)
        if not department:
            raise DepartmentNotFoundException(f"Department with id {department_id} not found")
        return DepartmentSchema.model_validate(department)

    def get_all_departments(self) -> List[DepartmentSchema]:
        departments = self.uow.departments.get_all()
        return [DepartmentSchema.model_validate(d) for d in departments]


class ScheduleService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    def create_schedule_item(self, schedule_data: ScheduleItemCreateSchema) -> ScheduleItemSchema:
        if schedule_data.end_time <= schedule_data.start_time:
            raise InvalidScheduleDataException("End time must be after start time")

        discipline = self.uow.disciplines.get_by_id(schedule_data.discipline_id)
        if not discipline:
            raise DisciplineNotFoundException(f"Discipline with id {schedule_data.discipline_id} not found")

        teacher = self.uow.teachers.get_by_id(schedule_data.teacher_id)
        if not teacher:
            raise TeacherNotFoundException(f"Teacher with id {schedule_data.teacher_id} not found")

        group = self.uow.groups.get_by_id(schedule_data.group_id)
        if not group:
            raise GroupNotFoundException(f"Group with id {schedule_data.group_id} not found")

        auditorium = self.uow.auditoriums.get_by_id(schedule_data.auditorium_id)
        if not auditorium:
            raise AuditoriumNotFoundException(f"Auditorium with id {schedule_data.auditorium_id} not found")

        if self.uow.schedule_items.check_auditorium_conflict(
            schedule_data.auditorium_id, schedule_data.date,
            schedule_data.start_time, schedule_data.end_time
        ):
            raise ConflictException("Auditorium is already occupied at this time")

        if self.uow.schedule_items.check_teacher_conflict(
            schedule_data.teacher_id, schedule_data.date,
            schedule_data.start_time, schedule_data.end_time
        ):
            raise ConflictException("Teacher is already occupied at this time")

        schedule_item = ScheduleItem(
            date=schedule_data.date,
            start_time=schedule_data.start_time,
            end_time=schedule_data.end_time,
            discipline_id=schedule_data.discipline_id,
            teacher_id=schedule_data.teacher_id,
            group_id=schedule_data.group_id,
            auditorium_id=schedule_data.auditorium_id,
            lesson_type=schedule_data.lesson_type,
            notes=schedule_data.notes
        )

        created_item = self.uow.schedule_items.create(schedule_item)
        return ScheduleItemSchema.model_validate(created_item)

    def get_schedule_item_by_id(self, item_id: int) -> ScheduleItemSchema:
        item = self.uow.schedule_items.get_by_id(item_id)
        if not item:
            raise ScheduleItemNotFoundException(f"Schedule item with id {item_id} not found")
        return ScheduleItemSchema.model_validate(item)

    def get_schedule_by_filter(self, filter_data: ScheduleFilterSchema, user_role: UserRole, user_id: Optional[int] = None) -> List[ScheduleItemSchema]:
        items = []

        if filter_data.group_id:
            items = self.uow.schedule_items.get_by_group_id(
                filter_data.group_id, filter_data.start_date, filter_data.end_date
            )
        elif filter_data.teacher_id:
            if user_role == UserRole.TEACHER and user_id:
                teacher = self.uow.teachers.get_by_user_id(user_id)
                if teacher and teacher.id != filter_data.teacher_id:
                    PermissionChecker.check_permission(user_role, PermissionChecker.can_view_all_schedule)
            items = self.uow.schedule_items.get_by_teacher_id(
                filter_data.teacher_id, filter_data.start_date, filter_data.end_date
            )
        elif filter_data.auditorium_id:
            PermissionChecker.check_permission(user_role, PermissionChecker.can_view_all_schedule)
            items = self.uow.schedule_items.get_by_auditorium_id(
                filter_data.auditorium_id, filter_data.start_date, filter_data.end_date
            )
        elif filter_data.discipline_id:
            PermissionChecker.check_permission(user_role, PermissionChecker.can_view_all_schedule)
            items = self.uow.schedule_items.get_by_discipline_id(
                filter_data.discipline_id, filter_data.start_date, filter_data.end_date
            )
        else:
            PermissionChecker.check_permission(user_role, PermissionChecker.can_view_all_schedule)
            all_items = self.uow.schedule_items.get_all()
            if filter_data.start_date or filter_data.end_date:
                items = [
                    item for item in all_items
                    if (not filter_data.start_date or item.date >= filter_data.start_date) and
                       (not filter_data.end_date or item.date <= filter_data.end_date)
                ]
            else:
                items = all_items

        return [ScheduleItemSchema.model_validate(item) for item in items]

    def update_schedule_item(self, item_id: int, schedule_data: ScheduleItemUpdateSchema) -> ScheduleItemSchema:
        item = self.uow.schedule_items.get_by_id(item_id)
        if not item:
            raise ScheduleItemNotFoundException(f"Schedule item with id {item_id} not found")

        if schedule_data.end_time and schedule_data.start_time:
            if schedule_data.end_time <= schedule_data.start_time:
                raise InvalidScheduleDataException("End time must be after start time")
        elif schedule_data.end_time and not schedule_data.start_time:
            if schedule_data.end_time <= item.start_time:
                raise InvalidScheduleDataException("End time must be after start time")
        elif schedule_data.start_time and not schedule_data.end_time:
            if item.end_time <= schedule_data.start_time:
                raise InvalidScheduleDataException("End time must be after start time")

        schedule_date = schedule_data.date if schedule_data.date else item.date
        start_time = schedule_data.start_time if schedule_data.start_time else item.start_time
        end_time = schedule_data.end_time if schedule_data.end_time else item.end_time
        auditorium_id = schedule_data.auditorium_id if schedule_data.auditorium_id else item.auditorium_id
        teacher_id = schedule_data.teacher_id if schedule_data.teacher_id else item.teacher_id

        if self.uow.schedule_items.check_auditorium_conflict(
            auditorium_id, schedule_date, start_time, end_time, exclude_id=item_id
        ):
            raise ConflictException("Auditorium is already occupied at this time")

        if self.uow.schedule_items.check_teacher_conflict(
            teacher_id, schedule_date, start_time, end_time, exclude_id=item_id
        ):
            raise ConflictException("Teacher is already occupied at this time")

        if schedule_data.date is not None:
            item.date = schedule_data.date
        if schedule_data.start_time is not None:
            item.start_time = schedule_data.start_time
        if schedule_data.end_time is not None:
            item.end_time = schedule_data.end_time
        if schedule_data.discipline_id is not None:
            discipline = self.uow.disciplines.get_by_id(schedule_data.discipline_id)
            if not discipline:
                raise DisciplineNotFoundException(f"Discipline with id {schedule_data.discipline_id} not found")
            item.discipline_id = schedule_data.discipline_id
        if schedule_data.teacher_id is not None:
            teacher = self.uow.teachers.get_by_id(schedule_data.teacher_id)
            if not teacher:
                raise TeacherNotFoundException(f"Teacher with id {schedule_data.teacher_id} not found")
            item.teacher_id = schedule_data.teacher_id
        if schedule_data.group_id is not None:
            group = self.uow.groups.get_by_id(schedule_data.group_id)
            if not group:
                raise GroupNotFoundException(f"Group with id {schedule_data.group_id} not found")
            item.group_id = schedule_data.group_id
        if schedule_data.auditorium_id is not None:
            auditorium = self.uow.auditoriums.get_by_id(schedule_data.auditorium_id)
            if not auditorium:
                raise AuditoriumNotFoundException(f"Auditorium with id {schedule_data.auditorium_id} not found")
            item.auditorium_id = schedule_data.auditorium_id
        if schedule_data.lesson_type is not None:
            item.lesson_type = schedule_data.lesson_type
        if schedule_data.notes is not None:
            item.notes = schedule_data.notes

        updated_item = self.uow.schedule_items.update(item)
        return ScheduleItemSchema.model_validate(updated_item)

    def delete_schedule_item(self, item_id: int) -> None:
        item = self.uow.schedule_items.get_by_id(item_id)
        if not item:
            raise ScheduleItemNotFoundException(f"Schedule item with id {item_id} not found")
        self.uow.schedule_items.delete(item)
