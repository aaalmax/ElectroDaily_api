from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum, Time, Date
from sqlalchemy.orm import relationship
from datetime import datetime, time, date
import enum
from src.dal.database import Base


class UserRole(enum.Enum):
    ADMINISTRATOR = "administrator"
    EDITOR = "editor"
    MANAGEMENT_STAFF = "management_staff"
    TEACHER = "teacher"
    STUDENT = "student"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.STUDENT)
    is_active = Column(Boolean, default=True, nullable=False)

    teacher = relationship("Teacher", back_populates="user", uselist=False, cascade="all, delete-orphan")
    student = relationship("Student", back_populates="user", uselist=False, cascade="all, delete-orphan")


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    code = Column(String, nullable=True, unique=True)

    teachers = relationship("Teacher", back_populates="department", cascade="all, delete-orphan")


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    middle_name = Column(String, nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)

    user = relationship("User", back_populates="teacher")
    department = relationship("Department", back_populates="teachers")
    schedule_items = relationship("ScheduleItem", back_populates="teacher", cascade="all, delete-orphan")


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    code = Column(String, nullable=True, unique=True)

    students = relationship("Student", back_populates="group", cascade="all, delete-orphan")
    schedule_items = relationship("ScheduleItem", back_populates="group", cascade="all, delete-orphan")


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    middle_name = Column(String, nullable=True)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)

    user = relationship("User", back_populates="student")
    group = relationship("Group", back_populates="students")


class Discipline(Base):
    __tablename__ = "disciplines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String, nullable=True, unique=True)
    description = Column(String, nullable=True)

    schedule_items = relationship("ScheduleItem", back_populates="discipline", cascade="all, delete-orphan")


class Auditorium(Base):
    __tablename__ = "auditoriums"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String, nullable=False, unique=True)
    building = Column(String, nullable=True)
    capacity = Column(Integer, nullable=True)
    equipment = Column(String, nullable=True)

    schedule_items = relationship("ScheduleItem", back_populates="auditorium", cascade="all, delete-orphan")


class ScheduleItem(Base):
    __tablename__ = "schedule_items"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    discipline_id = Column(Integer, ForeignKey("disciplines.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    auditorium_id = Column(Integer, ForeignKey("auditoriums.id"), nullable=False)
    lesson_type = Column(String, nullable=True)
    notes = Column(String, nullable=True)

    discipline = relationship("Discipline", back_populates="schedule_items")
    teacher = relationship("Teacher", back_populates="schedule_items")
    group = relationship("Group", back_populates="schedule_items")
    auditorium = relationship("Auditorium", back_populates="schedule_items")
