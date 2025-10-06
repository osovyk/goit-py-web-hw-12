FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 POETRY_VIRTUALENVS_CREATE=false
WORKDIR /app

RUN pip install --upgrade pip && pip install poetry

COPY pyproject.toml README.md ./
RUN poetry install --no-interaction --no-ansi --no-root

COPY src src
COPY alembic.ini alembic.ini
COPY alembic alembic
COPY docs docs

RUN poetry install --no-interaction --no-ansi --no-root

EXPOSE 8000
CMD ["poetry", "run", "uvicorn", "app.main:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
