from app.database import Base, engine
from app import models


def create_tables():
    print("Creating TalentAI database tables...")

    Base.metadata.create_all(bind=engine)

    print("All TalentAI tables created successfully!")


if __name__ == "__main__":
    create_tables()
