from src.dal.database import SessionLocal, engine, Base
from src.dal.models import User, UserRole, Group, Teacher, Student, Department, Discipline, Auditorium
from src.bll.auth import get_password_hash

Base.metadata.create_all(bind=engine)
db = SessionLocal()

try:
    users_data = [
        {"username": "admin", "email": "admin@univ.edu", "role": UserRole.ADMINISTRATOR, "password": "admin"},
        {"username": "editor", "email": "editor@univ.edu", "role": UserRole.EDITOR, "password": "editor"},
        {"username": "manager", "email": "manager@univ.edu", "role": UserRole.MANAGEMENT_STAFF, "password": "manager"},
        {"username": "teacher1", "email": "teacher1@univ.edu", "role": UserRole.TEACHER, "password": "teacher"},
        {"username": "student1", "email": "student1@univ.edu", "role": UserRole.STUDENT, "password": "student"},
    ]
    
    created_users = []
    for user_data in users_data:
        existing = db.query(User).filter(User.username == user_data["username"]).first()
        if existing:
            print(f"Користувач {user_data['username']} вже існує (ID: {existing.id})")
            created_users.append(existing)
        else:
            try:
                password_hash = get_password_hash(user_data["password"][:72])
            except Exception as e:
                import hashlib
                password_hash = hashlib.sha256(user_data["password"].encode()).hexdigest()
                print(f"Використано SHA256 для {user_data['username']} через помилку bcrypt")
            user = User(
                username=user_data["username"],
                email=user_data["email"],
                password_hash=password_hash,
                role=user_data["role"],
                is_active=True
            )
            db.add(user)
            db.flush()
            created_users.append(user)
            print(f"Створено користувача: {user.username} (ID: {user.id}, Роль: {user.role.value})")
    
    dept = db.query(Department).filter(Department.code == "INF").first()
    if not dept:
        dept = Department(name="Кафедра інформатики", code="INF")
        db.add(dept)
        db.flush()
        print(f"Створено кафедру: {dept.name} (ID: {dept.id})")
    else:
        print(f"Кафедра вже існує: {dept.name} (ID: {dept.id})")
    
    group = db.query(Group).filter(Group.code == "IP-21").first()
    if not group:
        group = Group(name="Група ІП-21", code="IP-21")
        db.add(group)
        db.flush()
        print(f"Створено групу: {group.name} (ID: {group.id})")
    else:
        print(f"Група вже існує: {group.name} (ID: {group.id})")
    
    teacher_user = next((u for u in created_users if u.role == UserRole.TEACHER), None)
    if teacher_user:
        existing_teacher = db.query(Teacher).filter(Teacher.user_id == teacher_user.id).first()
        if not existing_teacher:
            teacher = Teacher(
                user_id=teacher_user.id,
                first_name="Іван",
                last_name="Петренко",
                middle_name="Олександрович",
                department_id=dept.id
            )
            db.add(teacher)
            db.flush()
            print(f"Створено викладача: {teacher.last_name} {teacher.first_name} (ID: {teacher.id})")
        else:
            print(f"Викладач вже існує: {existing_teacher.last_name} {existing_teacher.first_name} (ID: {existing_teacher.id})")
    
    student_user = next((u for u in created_users if u.role == UserRole.STUDENT), None)
    if student_user:
        existing_student = db.query(Student).filter(Student.user_id == student_user.id).first()
        if not existing_student:
            student = Student(
                user_id=student_user.id,
                first_name="Марія",
                last_name="Коваленко",
                middle_name="Володимирівна",
                group_id=group.id
            )
            db.add(student)
            db.flush()
            print(f"Створено студента: {student.last_name} {student.first_name} (ID: {student.id})")
        else:
            print(f"Студент вже існує: {existing_student.last_name} {existing_student.first_name} (ID: {existing_student.id})")
    
    discipline = db.query(Discipline).filter(Discipline.code == "DB-101").first()
    if not discipline:
        discipline = Discipline(name="Бази даних", code="DB-101", description="Основи роботи з базами даних")
        db.add(discipline)
        db.flush()
        print(f"Створено дисципліну: {discipline.name} (ID: {discipline.id})")
    else:
        print(f"Дисципліна вже існує: {discipline.name} (ID: {discipline.id})")
    
    auditorium = db.query(Auditorium).filter(Auditorium.number == "101").first()
    if not auditorium:
        auditorium = Auditorium(number="101", building="Головний корпус", capacity=30, equipment="Проектор, дошка")
        db.add(auditorium)
        db.flush()
        print(f"Створено аудиторію: {auditorium.number} (ID: {auditorium.id})")
    else:
        print(f"Аудиторія вже існує: {auditorium.number} (ID: {auditorium.id})")
    
    db.commit()
    print("\n✅ Всі тестові дані успішно створені або перевірені!")
    print("\n📋 ID для тестування:")
    admin_user = next((u for u in created_users if u.role == UserRole.ADMINISTRATOR), None)
    if admin_user:
        print(f"  - Admin User ID: {admin_user.id}")
    teacher_obj = db.query(Teacher).first()
    if teacher_obj:
        print(f"  - Teacher ID: {teacher_obj.id}")
    print(f"  - Group ID: {group.id}")
    print(f"  - Discipline ID: {discipline.id}")
    print(f"  - Auditorium ID: {auditorium.id}")
    
except Exception as e:
    db.rollback()
    import traceback
    print(f"❌ Помилка: {e}")
    print(traceback.format_exc())
finally:
    db.close()

