# Education Management System

A Django REST Framework backend for managing schools, academic terms, classes, teachers, and teacher session reports.

## Features

- Authentication & Authorization
- Role-Based Access Control
- School Management
- Academic Term Management
- Class Management
- Teacher Session Reports

## Phase 3 – Session Reporting

Phase 3 has been completed.

Implemented features:

- Class session management
- Teacher session reports
- Teacher can create reports only for their assigned classes
- 48-hour report submission deadline
- Automatic late-report detection
- Report lifecycle:
  - Draft
  - Submitted
  - Approved
  - Rejected
- Education Officer can approve or reject submitted reports
- Rejection requires a reason
- Rejected reports can be edited and resubmitted by the teacher
- Report filtering by:
  - School
  - Class
  - Teacher
  - Date range
  - Status
  - Late status

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- django-filter
- SimpleJWT
- drf-spectacular

## Project Status

- ✅ Phase 1 – Completed
- ✅ Phase 2 – Completed
- ✅ Phase 3 – Completed
- 🚧 Phase 4 – Not started

## Installation

```bash
git clone <repository-url>
cd Education-Management-System

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

## Database Configuration

The project uses PostgreSQL.

Create a `.env` file and configure:

```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=education_management
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
```

Make sure PostgreSQL is running and the configured database and user exist.

## Migrations

```bash
python manage.py migrate
```

## User Setup and Sample Data

This project does not support public sign-up. Users are created by the system administrator.

Create a user with a selected role:

```bash
python manage.py create_user \
  --username=teacher1 \
  --password=<password> \
  --role=teacher \
  --phone=09121234567 \
  --emergency-phone=09121230001
```

Available roles:

- Teacher
- Education Officer
- Finance Officer

Load sample data:

```bash
python manage.py seed_data
```

## Run

```bash
python manage.py runserver
```

## Tests

Run the complete test suite:

```bash
python manage.py test
```

The Phase 3 test suite covers:

- Role-based access control
- Class session permissions
- Report creation
- Teacher-class ownership
- 48-hour submission rule
- Late report detection
- Report approval
- Report rejection
- Required rejection reason
- Report resubmission
- Teacher and Education Officer permissions

## Limitations

- Payroll and salary calculation are not implemented yet and are planned for Phase 4.
- Optional Phase 3 features such as monthly summaries, bulk approval, and status history are not implemented.

## License

This project is developed as the final project of the Python Django Bootcamp.