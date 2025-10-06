from app.repositories.users import UsersRepository
from app.models.user import RoleEnum
from app.db.base import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def setup_db():
    """Create an in-memory session."""
    engine = create_engine("sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)()

def test_create_and_get_user():
    """Ensure user creation and retrieval works."""
    db = setup_db()
    repo = UsersRepository()
    user = repo.create_user(db, "a@b.com", "pwd", RoleEnum.user)
    found = repo.get_by_email(db, "a@b.com")
    assert found and found.id == user.id
