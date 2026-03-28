FROM python:3.10-slim

WORKDIR /app

COPY . .

RUN pip install fastapi uvicorn psycopg2-binary sqlalchemy python-jose passlib[bcrypt] email-validator bcrypt==3.2.2

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]