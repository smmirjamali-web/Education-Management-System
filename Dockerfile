FROM python:3.14-slim

# تنظیم متغیرهای محیطی
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# تعیین دایرکتوری کاری
WORKDIR /app

# نصب پکیج‌های سیستمی مورد نیاز برای PostgreSQL و پکیج‌ها
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# نصب وابستگی‌ها
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# کپی کردن سورس کد پروژه
COPY . .