# Архітектура проєкту "Електронний розклад"

## Огляд
Проєкт реалізує веб-застосунок для управління електронним розкладом занять у навчальному закладі. Система побудована на принципах багатошарової архітектури (Presentation Layer, Business Logic Layer, Data Access Layer) з використанням шаблонів Repository та Unit of Work, а також принципів SOLID та DRY. Реалізовано систему ролей користувачів з різними правами доступу до функціональності розкладу.

## Структура каталогу
```
ElectroDaily_api/
├── alembic/                    # Міграції бази даних
│   ├── env.py                  # Налаштування Alembic
│   ├── script.py.mako         # Шаблон для генерації міграцій
│   └── versions/               # Папка з версіями міграцій
├── src/                        # Основний вихідний код
│   ├── dal/                    # Data Access Layer (Шар доступу до даних)
│   │   ├── database.py         # Налаштування підключення до БД
│   │   ├── models.py           # SQLAlchemy моделі (сутності БД)
│   │   ├── repositories.py     # Репозиторії для роботи з даними
│   │   └── unit_of_work.py     # Паттерн Unit of Work
│   ├── bll/                    # Business Logic Layer (Шар бізнес-логіки)
│   │   ├── auth.py             # Авторизація та перевірка прав доступу
│   │   ├── exceptions.py       # Спеціальні винятки бізнес-логіки
│   │   ├── schemas.py          # Pydantic-схеми для валідації
│   │   └── services.py         # Сервіси з бізнес-логікою
│   └── pl/                     # Presentation Layer (Шар представлення)
│       ├── main.py             # Головний файл FastAPI
│       ├── api.py              # Головний роутер API
│       ├── dependencies.py     # Dependency Injection для FastAPI
│       ├── schemas.py          # DTO (Data Transfer Objects)
│       └── endpoints/          # Ендпоінти API
│           ├── schedule_endpoint.py    # Ендпоінти для розкладу
│           ├── group_endpoint.py       # Ендпоінти для груп
│           ├── teacher_endpoint.py     # Ендпоінти для викладачів
│           ├── discipline_endpoint.py  # Ендпоінти для дисциплін
│           └── auditorium_endpoint.py  # Ендпоінти для аудиторій
├── tests/                      # Модульні тести
│   ├── conftest.py             # Фікстури pytest
│   └── bll/
│       └── test_schedule_service.py    # Тести для ScheduleService
├── alembic.ini                 # Конфігурація Alembic
├── requirements.txt            # Залежності проєкту
└── README.md                   # Короткий опис проєкту
```

## Архітектура проєкту

### Принцип багатошарової архітектури
Проєкт організований у три основні шари:

1. **Data Access Layer (DAL)** — відповідає за роботу з базою даних
2. **Business Logic Layer (BLL)** — містить бізнес-логіку та правила
3. **Presentation Layer (PL)** — обробляє HTTP-запити та відповіді

Залежності між шарами: PL → BLL → DAL (кожен шар залежить тільки від нижчих шарів).

---

## Шар 1: Data Access Layer (DAL)

### Завдання 1. Налаштування бази даних (`database.py`)

**Мета.** Налаштувати підключення до бази даних та створити базову конфігурацію SQLAlchemy.

**Компоненти:**
- `Base` — базовий клас для всіх ORM-моделей (створюється через `declarative_base()`)
- `engine` — об'єкт SQLAlchemy Engine для підключення до БД
- `SessionLocal` — фабрика для створення сесій роботи з БД
- `get_db()` — генератор для отримання сесії БД (використовується як FastAPI dependency)

**Як працює:**
1. `engine` створюється з URL бази даних (за замовчуванням SQLite, але можна змінити на PostgreSQL)
2. `SessionLocal` налаштовується з параметрами `autocommit=False` та `autoflush=False` для ручного контролю транзакцій
3. `get_db()` використовує `yield` для забезпечення коректного закриття сесії після використання

**Відповідає за:** Підключення до бази даних, створення сесій, базовий клас для моделей.

---

### Завдання 2. Моделі даних (`models.py`)

**Мета.** Визначити структуру таблиць бази даних через SQLAlchemy ORM-моделі.

**Сутності (моделі):**

#### `UserRole` (Enum)
Перерахування ролей користувачів:
- `ADMINISTRATOR` — адміністратор (повний доступ)
- `EDITOR` — редактор (може змінювати розклад)
- `MANAGEMENT_STAFF` — керівний склад (може переглядати весь розклад)
- `TEACHER` — викладач (може переглядати свій розклад та розклад груп)
- `STUDENT` — студент (може переглядати тільки розклад груп)

#### `User`
Користувач системи.
- `id` — унікальний ідентифікатор
- `username` — ім'я користувача (унікальне)
- `email` — електронна пошта (унікальна)
- `password_hash` — хеш пароля
- `role` — роль користувача (enum UserRole)
- `is_active` — чи активний користувач
- Зв'язки: `teacher`, `student` (один-до-одного)

#### `Department`
Кафедра навчального закладу.
- `id` — унікальний ідентифікатор
- `name` — назва кафедри (унікальна)
- `code` — код кафедри (опціонально, унікальний)
- Зв'язки: `teachers` (один-до-багатьох)

#### `Teacher`
Викладач.
- `id` — унікальний ідентифікатор
- `user_id` — посилання на користувача (унікальне)
- `first_name`, `last_name`, `middle_name` — ПІБ викладача
- `department_id` — посилання на кафедру (опціонально)
- Зв'язки: `user`, `department`, `schedule_items`

#### `Group`
Група студентів.
- `id` — унікальний ідентифікатор
- `name` — назва групи (унікальна)
- `code` — код групи (опціонально, унікальний)
- Зв'язки: `students`, `schedule_items`

#### `Student`
Студент.
- `id` — унікальний ідентифікатор
- `user_id` — посилання на користувача (унікальне)
- `first_name`, `last_name`, `middle_name` — ПІБ студента
- `group_id` — посилання на групу (обов'язкове)
- Зв'язки: `user`, `group`

#### `Discipline`
Дисципліна (предмет).
- `id` — унікальний ідентифікатор
- `name` — назва дисципліни
- `code` — код дисципліни (опціонально, унікальний)
- `description` — опис (опціонально)
- Зв'язки: `schedule_items`

#### `Auditorium`
Аудиторія.
- `id` — унікальний ідентифікатор
- `number` — номер аудиторії (унікальний)
- `building` — корпус (опціонально)
- `capacity` — місткість (опціонально)
- `equipment` — обладнання (опціонально)
- Зв'язки: `schedule_items`

#### `ScheduleItem`
Елемент розкладу (одне заняття).
- `id` — унікальний ідентифікатор
- `date` — дата заняття
- `start_time`, `end_time` — час початку та кінця
- `discipline_id` — посилання на дисципліну
- `teacher_id` — посилання на викладача
- `group_id` — посилання на групу
- `auditorium_id` — посилання на аудиторію
- `lesson_type` — тип заняття (лекція, практика тощо)
- `notes` — примітки
- Зв'язки: `discipline`, `teacher`, `group`, `auditorium`

**Як працює:**
- Кожна модель наслідується від `Base` (з `database.py`)
- SQLAlchemy автоматично створює таблиці на основі визначень моделей
- Зв'язки між моделями визначаються через `relationship()` та `ForeignKey()`
- Каскадне видалення налаштовується через параметр `cascade`

**Відповідає за:** Структуру бази даних, зв'язки між сутностями, цілісність даних.

---

### Завдання 3. Репозиторії (`repositories.py`)

**Мета.** Реалізувати паттерн Repository для абстракції доступу до даних.

**Архітектура:**

#### Базовий клас `Repository`
Абстрактний generic-клас для всіх репозиторіїв.
- `session` — сесія SQLAlchemy
- `model` — тип моделі (Generic)
- `get_by_id(id)` — отримати за ID
- `get_all()` — отримати всі записи
- `create(entity)` — створити новий запис
- `update(entity)` — оновити існуючий запис
- `delete(entity)` — видалити запис

#### Конкретні репозиторії:

**`UserRepository`** — робота з користувачами
- `get_by_username(username)` — знайти за ім'ям користувача
- `get_by_email(email)` — знайти за email

**`GroupRepository`** — робота з групами
- `get_by_code(code)` — знайти за кодом

**`TeacherRepository`** — робота з викладачами
- `get_by_user_id(user_id)` — знайти за ID користувача
- `get_by_department_id(department_id)` — знайти всіх викладачів кафедри

**`StudentRepository`** — робота зі студентами
- `get_by_user_id(user_id)` — знайти за ID користувача
- `get_by_group_id(group_id)` — знайти всіх студентів групи

**`DisciplineRepository`** — робота з дисциплінами
- `get_by_code(code)` — знайти за кодом

**`AuditoriumRepository`** — робота з аудиторіями
- `get_by_number(number)` — знайти за номером

**`DepartmentRepository`** — робота з кафедрами
- `get_by_code(code)` — знайти за кодом

**`ScheduleItemRepository`** — робота з розкладом
- `get_by_group_id(group_id, start_date, end_date)` — отримати розклад групи за період
- `get_by_teacher_id(teacher_id, start_date, end_date)` — отримати розклад викладача за період
- `get_by_auditorium_id(auditorium_id, start_date, end_date)` — отримати розклад аудиторії за період
- `get_by_discipline_id(discipline_id, start_date, end_date)` — отримати розклад дисципліни за період
- `check_auditorium_conflict(...)` — перевірити конфлікт зайнятості аудиторії
- `check_teacher_conflict(...)` — перевірити конфлікт зайнятості викладача

**Як працює:**
1. Кожен репозиторій наслідується від базового `Repository` та вказує конкретну модель
2. Базовий клас надає стандартні CRUD-операції
3. Конкретні репозиторії додають спеціалізовані методи пошуку
4. Всі операції виконуються через сесію SQLAlchemy

**Відповідає за:** Абстракцію доступу до даних, інкапсуляцію SQL-запитів, можливість заміни реалізації без зміни бізнес-логіки.

---

### Завдання 4. Unit of Work (`unit_of_work.py`)

**Мета.** Реалізувати паттерн Unit of Work для управління транзакціями та координації роботи репозиторіїв.

**Клас `UnitOfWork`:**
- `session` — сесія SQLAlchemy (спільна для всіх репозиторіїв)
- `users`, `groups`, `teachers`, `students`, `disciplines`, `auditoriums`, `departments`, `schedule_items` — екземпляри відповідних репозиторіїв
- `__enter__()` — вхід у контекстний менеджер
- `__exit__()` — вихід з контекстного менеджера (автоматичний commit або rollback)
- `commit()` — зафіксувати зміни в БД
- `rollback()` — відкотити зміни

**Як працює:**
1. При створенні `UnitOfWork` ініціалізуються всі репозиторії з однією сесією
2. Використання як контекстного менеджера (`with UnitOfWork(session) as uow:`)
3. При успішному виході автоматично викликається `commit()`
4. При винятку автоматично викликається `rollback()`
5. Всі операції в межах одного UoW виконуються в одній транзакції

**Відповідає за:** Управління транзакціями, координацію репозиторіїв, забезпечення цілісності даних.

---

## Шар 2: Business Logic Layer (BLL)

### Завдання 5. Схеми валідації (`schemas.py`)

**Мета.** Визначити Pydantic-схеми для валідації та серіалізації даних на рівні бізнес-логіки.

**Типи схем:**

#### Схеми створення (Create):
- `UserCreateSchema`, `GroupCreateSchema`, `TeacherCreateSchema`, `StudentCreateSchema`
- `DisciplineCreateSchema`, `AuditoriumCreateSchema`, `DepartmentCreateSchema`
- `ScheduleItemCreateSchema`

#### Схеми оновлення (Update):
- `ScheduleItemUpdateSchema` (всі поля опціональні)

#### Схеми відповіді (Response):
- `UserSchema`, `GroupSchema`, `TeacherSchema`, `StudentSchema`
- `DisciplineSchema`, `AuditoriumSchema`, `DepartmentSchema`
- `ScheduleItemSchema`

#### Схеми фільтрації:
- `ScheduleFilterSchema` — для фільтрації розкладу за різними параметрами

**Як працює:**
- Pydantic автоматично валідує дані при створенні об'єкта схеми
- `model_validate()` конвертує ORM-модель у схему
- `Config.from_attributes = True` дозволяє створювати схеми з ORM-об'єктів

**Відповідає за:** Валідацію вхідних даних, конвертацію між ORM-моделями та DTO, типізацію даних.

---

### Завдання 6. Винятки (`exceptions.py`)

**Мета.** Визначити ієрархію спеціальних винятків для обробки помилок бізнес-логіки.

**Ієрархія:**
- `BLLException` — базовий клас для всіх винятків BLL
- `ScheduleItemNotFoundException` — елемент розкладу не знайдено
- `InvalidScheduleDataException` — невалідні дані розкладу
- `ConflictException` — конфлікт (наприклад, зайнятість аудиторії)
- `UnauthorizedException` — неавторизований доступ
- `ForbiddenException` — недостатньо прав доступу
- `UserNotFoundException`, `GroupNotFoundException`, `TeacherNotFoundException`
- `DisciplineNotFoundException`, `AuditoriumNotFoundException`, `DepartmentNotFoundException`

**Як працює:**
- Винятки генеруються в сервісах при порушенні бізнес-правил
- На рівні PL винятки перетворюються на HTTPException з відповідними статус-кодами

**Відповідає за:** Обробку помилок бізнес-логіки, інформативні повідомлення про помилки.

---

### Завдання 7. Авторизація та права доступу (`auth.py`)

**Мета.** Реалізувати систему хешування паролів та перевірки прав доступу.

**Компоненти:**

#### Функції хешування:
- `get_password_hash(password)` — хешує пароль за допомогою bcrypt
- `verify_password(plain_password, hashed_password)` — перевіряє пароль

#### JWT токени:
- `create_access_token(data, expires_delta)` — створює JWT токен
- `decode_access_token(token)` — декодує та валідує JWT токен

#### Клас `PermissionChecker`:
Статичні методи для перевірки прав:
- `can_view_all_schedule(role)` — чи може переглядати весь розклад
- `can_modify_schedule(role)` — чи може змінювати розклад
- `can_view_teacher_schedule(role)` — чи може переглядати розклад викладачів
- `can_view_group_schedule(role)` — чи може переглядати розклад груп
- `check_permission(role, permission_func)` — перевіряє право та генерує виняток, якщо немає

**Як працює:**
1. Паролі хешуються через bcrypt перед збереженням у БД
2. При авторизації пароль перевіряється через `verify_password()`
3. При успішній авторизації створюється JWT токен з `user_id`
4. Токен використовується для подальшої авторизації запитів
5. `PermissionChecker` використовується в сервісах та ендпоінтах для перевірки прав
6. Якщо права недостатні, генерується `ForbiddenException`

**Відповідає за:** Безпеку паролів, контроль доступу, перевірку прав користувачів, JWT авторизацію.

---

### Завдання 8. Сервіси бізнес-логіки (`services.py`)

**Мета.** Реалізувати бізнес-логіку для всіх операцій з даними.

**Сервіси:**

#### `UserService`
- `create_user(user_data)` — створює користувача з перевіркою унікальності username та email
- `get_user_by_id(user_id)` — отримує користувача за ID

#### `GroupService`
- `create_group(group_data)` — створює групу з перевіркою унікальності коду
- `get_group_by_id(group_id)` — отримує групу за ID
- `get_all_groups()` — отримує всі групи

#### `TeacherService`
- `create_teacher(teacher_data)` — створює викладача з перевіркою існування користувача
- `get_teacher_by_id(teacher_id)` — отримує викладача за ID
- `get_teacher_by_user_id(user_id)` — отримує викладача за ID користувача

#### `StudentService`
- `create_student(student_data)` — створює студента з перевіркою існування користувача та групи
- `get_student_by_user_id(user_id)` — отримує студента за ID користувача

#### `DisciplineService`
- `create_discipline(discipline_data)` — створює дисципліну з перевіркою унікальності коду
- `get_discipline_by_id(discipline_id)` — отримує дисципліну за ID
- `get_all_disciplines()` — отримує всі дисципліни

#### `AuditoriumService`
- `create_auditorium(auditorium_data)` — створює аудиторію з перевіркою унікальності номера
- `get_auditorium_by_id(auditorium_id)` — отримує аудиторію за ID
- `get_all_auditoriums()` — отримує всі аудиторії

#### `DepartmentService`
- `create_department(department_data)` — створює кафедру з перевіркою унікальності коду
- `get_department_by_id(department_id)` — отримує кафедру за ID
- `get_all_departments()` — отримує всі кафедри

#### `ScheduleService` (найскладніший сервіс)
- `create_schedule_item(schedule_data)` — створює елемент розкладу:
  - Перевіряє, що час закінчення пізніше часу початку
  - Перевіряє існування всіх пов'язаних сутностей
  - Перевіряє конфлікти зайнятості аудиторії та викладача
  - Генерує `ConflictException` при конфлікті
- `get_schedule_item_by_id(item_id)` — отримує елемент розкладу за ID
- `get_schedule_by_filter(filter_data, user_role, user_id)` — отримує розклад з фільтрацією:
  - Автоматично обмежує доступ для студентів (тільки їхня група)
  - Автоматично обмежує доступ для викладачів (тільки їхній розклад)
  - Дозволяє повний доступ для адміністраторів, редакторів та керівного складу
- `update_schedule_item(item_id, schedule_data)` — оновлює елемент розкладу:
  - Перевіряє існування елемента
  - Перевіряє валідність часу
  - Перевіряє конфлікти з урахуванням поточного елемента
- `delete_schedule_item(item_id)` — видаляє елемент розкладу

**Як працює:**
1. Кожен сервіс отримує `UnitOfWork` через конструктор (Dependency Injection)
2. Сервіси використовують репозиторії через UoW для доступу до даних
3. Вся бізнес-логіка (валідація, перевірки, правила) знаходиться в сервісах
4. Сервіси ніколи не працюють з БД напряму, тільки через репозиторії
5. При помилках генеруються спеціальні винятки

**Відповідає за:** Бізнес-логіку, валідацію даних, перевірку правил, обробку конфліктів, контроль доступу.

---

## Шар 3: Presentation Layer (PL)

### Завдання 9. DTO схеми (`schemas.py`)

**Мета.** Визначити Data Transfer Objects для обміну даними між клієнтом та сервером.

**Схеми:**
- `UserCreateRequest`, `UserResponse`
- `GroupCreateRequest`, `GroupResponse`
- `TeacherCreateRequest`, `TeacherResponse`
- `StudentCreateRequest`, `StudentResponse`
- `DisciplineCreateRequest`, `DisciplineResponse`
- `AuditoriumCreateRequest`, `AuditoriumResponse`
- `DepartmentCreateRequest`, `DepartmentResponse`
- `ScheduleItemCreateRequest`, `ScheduleItemUpdateRequest`, `ScheduleItemResponse`
- `ScheduleFilterRequest`
- `TokenResponse` — відповідь з JWT токеном

**Як працює:**
- DTO відокремлені від BLL-схем для незалежності шарів
- FastAPI автоматично валідує вхідні дані на основі Request-схем
- Response-схеми використовуються для серіалізації відповідей

**Відповідає за:** Формат даних API, валідацію HTTP-запитів, серіалізацію відповідей.

---

### Завдання 10. Dependency Injection (`dependencies.py`)

**Мета.** Налаштувати Dependency Injection для FastAPI.

**Функції-залежності:**
- `get_uow(db)` — створює UnitOfWork для запиту
- `get_user_service(uow)`, `get_group_service(uow)`, `get_teacher_service(uow)` тощо — створюють відповідні сервіси
- `get_current_user_from_token(credentials)` — отримує поточного користувача з JWT токену з заголовка Authorization

**Як працює:**
1. FastAPI автоматично викликає функції-залежності при обробці запитів
2. Залежності можуть залежати від інших залежностей (наприклад, сервіс залежить від UoW)
3. Сесія БД створюється один раз на запит та автоматично закривається після обробки
4. JWT токен читається з заголовка `Authorization: Bearer <token>`

**Відповідає за:** Управління життєвим циклом об'єктів, створення сервісів та UoW для кожного запиту, авторизацію.

---

### Завдання 11. Ендпоінти API (`endpoints/`)

**Мета.** Реалізувати HTTP-ендпоінти для всіх операцій з даними.

#### `auth_endpoint.py` — авторизація
**Ендпоінти:**
- `POST /api/v1/auth/login` — авторизація та отримання JWT токену
- `GET /api/v1/auth/me` — отримання інформації про поточного користувача

#### `schedule_endpoint.py` — управління розкладом
**Ендпоінти:**
- `POST /api/v1/schedule/` — створити елемент розкладу (тільки Editor/Administrator)
- `GET /api/v1/schedule/` — отримати розклад з фільтрацією (з урахуванням ролі)
- `GET /api/v1/schedule/{item_id}` — отримати елемент розкладу за ID
- `PUT /api/v1/schedule/{item_id}` — оновити елемент розкладу (тільки Editor/Administrator)
- `DELETE /api/v1/schedule/{item_id}` — видалити елемент розкладу (тільки Editor/Administrator)

**Логіка роботи:**
1. Ендпоінт отримує DTO через параметри функції
2. Перевіряє права доступу через `PermissionChecker`
3. Конвертує DTO в BLL-схему
4. Викликає метод сервісу
5. Обробляє винятки та перетворює їх у HTTPException
6. Повертає Response DTO

#### `group_endpoint.py` — управління групами
- `POST /api/v1/groups/` — створити групу
- `GET /api/v1/groups/` — отримати всі групи
- `GET /api/v1/groups/{group_id}` — отримати групу за ID

#### `teacher_endpoint.py` — управління викладачами
- `POST /api/v1/teachers/` — створити викладача
- `GET /api/v1/teachers/{teacher_id}` — отримати викладача за ID

#### `discipline_endpoint.py` — управління дисциплінами
- `POST /api/v1/disciplines/` — створити дисципліну
- `GET /api/v1/disciplines/` — отримати всі дисципліни
- `GET /api/v1/disciplines/{discipline_id}` — отримати дисципліну за ID

#### `auditorium_endpoint.py` — управління аудиторіями
- `POST /api/v1/auditoriums/` — створити аудиторію
- `GET /api/v1/auditoriums/` — отримати всі аудиторії
- `GET /api/v1/auditoriums/{auditorium_id}` — отримати аудиторію за ID

**Як працює:**
1. Кожен ендпоінт — це функція з декоратором `@router.get/post/put/delete()`
2. FastAPI автоматично валідує параметри запиту на основі типів та схем
3. Залежності (сервіси, користувач) інжектуються через `Depends()`
4. Винятки BLL перехоплюються та перетворюються на HTTP-відповіді з відповідними статус-кодами

**Відповідає за:** Обробку HTTP-запитів, валідацію вхідних даних, перевірку прав доступу, формування HTTP-відповідей.

---

### Завдання 12. Головний файл (`main.py`)

**Мета.** Ініціалізувати FastAPI додаток та підключити всі роутери.

**Компоненти:**
- `app` — екземпляр FastAPI додатку
- `api_router` — головний роутер, що збирає всі ендпоінти
- `Base.metadata.create_all(bind=engine)` — автоматичне створення таблиць БД при старті
- Обробник помилок валідації для детальних повідомлень

**Як працює:**
1. Створюється екземпляр FastAPI з метаданими
2. Підключається головний роутер з префіксом `/api/v1`
3. При старті додатку автоматично створюються таблиці БД (якщо їх немає)
4. FastAPI автоматично генерує документацію Swagger за адресою `/docs`

**Відповідає за:** Ініціалізацію додатку, підключення роутерів, створення структури БД.

---

## Тестування

### Завдання 13. Модульні тести (`tests/`)

**Мета.** Перевірити коректність роботи бізнес-логіки через модульні тести.

**Структура:**
- `conftest.py` — фікстури pytest (моки для UoW та сервісів)
- `tests/bll/test_schedule_service.py` — тести для `ScheduleService`

**Приклади тестів:**
- `test_create_schedule_item_success` — успішне створення елемента розкладу
- `test_create_schedule_item_invalid_time_raises_exception` — перевірка валідації часу
- `test_create_schedule_item_auditorium_conflict_raises_exception` — перевірка виявлення конфлікту
- `test_get_schedule_item_success` — успішне отримання елемента
- `test_get_schedule_item_not_found_raises_exception` — обробка помилки "не знайдено"
- `test_delete_schedule_item_success` — успішне видалення

**Як працює:**
1. Використовуються моки (MagicMock) для ізоляції BLL від DAL
2. Тести перевіряють тільки бізнес-логіку, не залежачи від БД
3. Перевіряються як успішні сценарії, так і обробка помилок

**Відповідає за:** Перевірку коректності бізнес-логіки, виявлення помилок на ранніх етапах.

---

## Запуск проєкту

### Встановлення залежностей
```bash
pip install -r requirements.txt
```

### Запуск міграцій
```bash
alembic upgrade head
```

### Запуск сервера
```bash
uvicorn src.pl.main:app --reload
```

### Доступ до API
- **API**: http://localhost:8000
- **Swagger документація**: http://localhost:8000/docs
- **ReDoc документація**: http://localhost:8000/redoc

### Запуск тестів
```bash
pytest
```

---

## Принципи та патерни

### SOLID принципи
- **S**ingle Responsibility — кожен клас має одну відповідальність
- **O**pen/Closed — відкритий для розширення, закритий для модифікації
- **L**iskov Substitution — похідні класи можуть замінювати базові
- **I**nterface Segregation — інтерфейси розділені за функціональністю
- **D**ependency Inversion — залежності через абстракції

### Патерни проектування
- **Repository** — абстракція доступу до даних
- **Unit of Work** — управління транзакціями
- **Dependency Injection** — інжекція залежностей через FastAPI
- **DTO** — передача даних між шарами
- **Service Layer** — інкапсуляція бізнес-логіки

### DRY (Don't Repeat Yourself)
- Загальна логіка винесена в базові класи
- Повторне використання коду через наслідування та композицію

---

## Висновок

Проєкт демонструє професійну реалізацію веб-застосунку з багатошаровою архітектурою, дотриманням принципів SOLID та використанням сучасних патернів проектування. Кожен шар має чітко визначені відповідальності, що забезпечує легкість підтримки, тестування та розширення функціональності.

