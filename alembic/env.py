import os, sys
from alembic import context
from sqlalchemy import engine_from_config, pool
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.getcwd(), "src")))
load_dotenv()

from app.db.base import Base
from app.models.user import User
from app.models.contact import Contact

config = context.config
target_metadata = Base.metadata

def get_url() -> str:
    """Return database URL from env or ini."""
    return os.getenv("DATABASE_URL") or config.get_main_option("sqlalchemy.url")

def run_migrations_offline():
    """Run migrations in offline mode."""
    context.configure(
        url=get_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    """Run migrations in online mode."""
    connectable = engine_from_config(
        {"url": get_url()},
        prefix="",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
