from database.db import Base, engine
from database.models import CivicRecordDB


def init_db():
    print("Creating database...")
    Base.metadata.create_all(bind=engine)
    print("Database created successfully.")
    print(f"Tables: {list(Base.metadata.tables.keys())}")


if __name__ == "__main__":
    init_db()