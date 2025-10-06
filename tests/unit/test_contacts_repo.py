from datetime import date, timedelta
from app.repositories.contacts import ContactsRepository
from app.repositories.users import UsersRepository
from app.db.base import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def setup_db():
    """Create an in-memory session."""
    engine = create_engine("sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)()

def test_create_list_and_birthdays():
    """Validate creation, listing, and birthday filter."""
    db = setup_db()
    ur = UsersRepository()
    user = ur.create_user(db, "u@u.com", "pwd")
    cr = ContactsRepository()
    today = date.today()
    c1 = cr.create(db, owner_id=user.id, first_name="Ann", last_name="Lee", email="ann@x.com", phone="1", birthday=today, extra=None)
    c2 = cr.create(db, owner_id=user.id, first_name="Ben", last_name="Kay", email="ben@x.com", phone="2", birthday=today + timedelta(days=8), extra=None)
    lst = cr.list(db, user.id, None, None, None)
    assert len(lst) == 2
    nxt = cr.upcoming_birthdays(db, user.id, days_ahead=7)
    assert c1 in nxt and c2 not in nxt
