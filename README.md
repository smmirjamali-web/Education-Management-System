Markdown
# Education Management System

A Django REST Framework backend for managing schools, academic terms, classes, teachers, teacher session reports, and payroll management.

## Features

- Authentication & Authorization
- Role-Based Access Control
- School Management
- Academic Term Management
- Class Management
- Teacher Class Assignment with Overlap Prevention
- Teacher Session Reports & Attendance Tracking
- Teacher Monthly Payroll & Hourly Rates

## Phase 1 – Foundation & User Management

Phase 1 has been completed.

Implemented features:

- Authentication & Authorization
- Role-Based Access Control
- Teacher, Education Officer, and Finance Officer roles
- User management
- Soft deletion
- JWT authentication

## Phase 2 – School Management

Phase 2 has been completed.

Implemented features:

- School management
- Academic term management
- Regular and summer academic terms
- Class management
- Session duration validation
- Teacher class assignments
- Teacher assignment overlap prevention
- Teacher access restricted to assigned classes
- Filtering and search support
- Detailed teacher information in class responses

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

## Phase 4 – Teacher Payroll & Advanced Features

Phase 4 has been completed.

Implemented features:

- Teacher hourly rate management
- Teacher monthly payroll calculation and processing
- Present students count tracking in session reports
- Expanded API endpoints and permissions for advanced operations
- Frontend templates and static asset integration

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
- ✅ Phase 4 – Completed

## Installation

```bash
git clone <repository-url>
cd Education-Management-System

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
Database Configuration
The project uses PostgreSQL.

Create a .env file and configure:

Code snippet
DB_ENGINE=django.db.backends.postgresql
DB_NAME=education_management
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
Make sure PostgreSQL is running and the configured database and user exist.

Migrations
Bash
python manage.py migrate
User Setup and Sample Data
This project does not support public sign-up. Users are created by the system administrator.

Create a user with a selected role:

Bash
python manage.py create_user \
  --username=teacher1 \
  --password=<password> \
  --role=teacher \
  --phone=09121234567 \
  --emergency-phone=09121230001
Available roles:

Teacher

Education Officer

Finance Officer

Load sample data:

Bash
python manage.py seed_data
Run
Bash
python manage.py runserver
API Documentation
After starting the development server, interactive API documentation is available at:

Swagger: /api/docs/swagger/

ReDoc: /api/docs/redoc/

Tests
Run the complete test suite:

Bash
python manage.py test
The test suite covers:

Role-based access control

Class session permissions

Report creation & attendance tracking

Teacher-class ownership

48-hour submission rule

Late report detection

Report approval & rejection lifecycle

Teacher payroll and hourly rate calculations

License
This project is developed as the final project of the Python Django Bootcamp.