from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base , sessionmaker

database_url = "sqlite:///./spend_wisely.db"

engine = create_engine(
    database_url,
    connect_args={"check_same_thread" : False}
)

session_local = sessionmaker(
    autocommit = False,
    autoflush= False,
    bind= engine
)

Base = declarative_base()

def get_db():
    db = session_local()
    try:
        yield db
    finally:
        db.close()

