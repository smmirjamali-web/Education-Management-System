# Education Management System

A Django REST Framework backend for managing schools, academic terms, classes, teachers, teacher session reports, and payroll.

Developed as the final project of the Python Django Bootcamp.

## Features

- Authentication (JWT) and role-based access control
- Roles: Teacher, Education Officer, Finance Officer
- School, academic term (regular and summer), and class management
- Teacher class assignment with overlap prevention
- Teacher session reports and attendance tracking
- Report lifecycle: Draft → Submitted → Approved / Rejected
- Teacher hourly rates and monthly payroll calculation
- Interactive API documentation (Swagger and ReDoc)
- Automated tests with pytest

## Tech Stack

- Python, Django, Django REST Framework
- PostgreSQL
- SimpleJWT (authentication)
- django-filter (filtering and search)
- drf-spectacular (API documentation)
- Docker and Docker Compose
- pytest

## Project Phases

| Phase | Scope | Status |
|---|---|---|
| 1 | Foundation and user management: authentication, roles, user management, soft deletion, JWT | Done |
| 2 | School management: schools, academic terms, classes, session duration validation, teacher assignments with overlap prevention, filtering and search | Done |
| 3 | Session reporting: class sessions, teacher reports, 48-hour submission deadline, automatic late-report detection, approve/reject workflow | Done |
| 4 | Payroll: hourly rates, monthly payroll calculation, present-students count, extended endpoints and permissions, frontend templates | Done |

### Business rules

- A teacher can create reports only for classes assigned to them.
- Reports must be submitted within 48 hours; later submissions are flagged as late.
- Only an Education Officer can approve or reject a submitted report.
- Rejection requires a reason. A rejected report can be edited and resubmitted by the teacher.
- Reports can be filtered by school, class, teacher, date range, status, and late status.

## Installation and Running

### Option 1: Docker (recommended)

1. Clone the repository:

   ```bash
   git clone https://github.com/smmirjamali-web/Education-Management-System.git
   cd Education-Management-System
   ```

2. Create the environment file:

   ```bash
   cp .env.example .env
   ```

3. Build and start the containers:

   ```bash
   docker compose up -d --build
   ```

4. Run migrations:

   ```bash
   docker compose exec web python manage.py migrate
   ```

5. (Optional) Load sample data:

   ```bash
   docker compose exec web python manage.py seed_data
   ```

6. Run the tests:

   ```bash
   docker compose exec web pytest
   ```

### Option 2: Local installation

1. Clone the repository and create a virtual environment:

   ```bash
   git clone https://github.com/smmirjamali-web/Education-Management-System.git
   cd Education-Management-System
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Make sure PostgreSQL is running and the database and user exist. Then create a `.env` file:

   ```env
   DB_ENGINE=django.db.backends.postgresql
   DB_NAME=education_management
   DB_USER=postgres
   DB_PASSWORD=your_postgres_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

3. Run migrations and start the server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Users and Sample Data

Public sign-up is not supported. Users are created by the system administrator.

Create a user with a role (`teacher`, `education_officer`, or `finance_officer`):

```bash
python manage.py create_user \
  --username=teacher1 \
  --password=<password> \
  --role=teacher \
  --phone=09121234567 \
  --emergency-phone=09121230001
```

Load sample data:

```bash
python manage.py seed_data
```

## API Documentation

After starting the server:

- Swagger: `/api/docs/swagger/`
- ReDoc: `/api/docs/redoc/`

## Tests

Run the full test suite:

```bash
python manage.py test
```

Or with pytest through Docker:

```bash
docker compose exec web pytest
```

The tests cover:

- Role-based access control
- Class session permissions
- Report creation and attendance tracking
- Teacher-class ownership
- 48-hour submission rule and late-report detection
- Report approval and rejection lifecycle
- Teacher payroll and hourly rate calculations

## License

This project was developed as the final project of the Python Django Bootcamp.
