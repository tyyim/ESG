from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import settings

engine = create_engine(settings.DB_URL, echo=True if settings.DEBUG else False)

Session = sessionmaker(bind=engine)

if __name__ == "__main__":
    from models import Base
    Base.metadata.create_all(engine)
