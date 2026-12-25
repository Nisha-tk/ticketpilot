from sqlalchemy import create_engine
from collections.abc import Generator
from sqlalchemy.orm import sessionmaker , Session

from ticketpilot.core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping= True,pool_size=20)
SessionLocal = sessionmaker(bind=engine)

def get_db()-> Generator[Session,None,None]:
    db = SessionLocal()
    try :
        yield db
    finally:
        db.close()
