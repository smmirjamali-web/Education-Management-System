# Education Management System

A Django REST Framework backend for managing schools, academic terms, classes, teacher reports, and salary calculations.

## Features

- Authentication & Authorization
- Role-Based Access Control
- School Management
- Academic Term Management
- Class Management
- Teacher Session Reports
- Teacher Salary Calculation

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL

## Project Status

🚧 Phase 1 - In Progress

## Installation

```bash
git clone <repository-url>
cd Education-Management-System

python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
```

## Run

```bash
python manage.py migrate
python manage.py runserver
```

## User setup and sample data

This project does not support public sign-up. All users are created by the system administrator.

Create a new user with a selected role:

```bash
python manage.py create_user --username=teacher1 --password=<password> --role=teacher --full-name='Teacher One' --phone=09121234567 --emergency-phone=09121230001
```

Create default sample data for initial evaluation:

```bash
python manage.py seed_demo_data
```

Database: PostgreSQL (psql)

To use PostgreSQL locally, set these environment variables in your `.env` (example):

```
DB_ENGINE=django.db.backends.postgresql
DB_NAME=education_management
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
```

Make sure a PostgreSQL server is running and the database/user exist (or create them). Then run:

```bash
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

If you prefer SQLite for quick local testing, keep DB_ENGINE=django.db.backends.sqlite3 and DB_NAME=db.sqlite3 in `.env`.

## Tests

```bash
python manage.py test
```

## License

This project is developed as the final project of the Python Django Bootcamp.