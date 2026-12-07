
from app.database.connection import (
    Base,
    engine,
    test_database_connection
)

# Import all models before creating tables
from app.models import (
    User,
    ImageAnalysis,
    VideoAnalysis,
    DetectedObject,
    TrackingRecord
)


def initialize_database():
    print("Connecting to PostgreSQL...")

    test_database_connection()

    print("PostgreSQL connection successful.")
    print("Creating VISIONFORGE AI tables...")

    Base.metadata.create_all(bind=engine)

    print("Database initialization completed.")

    print("Created tables:")

    for table in Base.metadata.sorted_tables:
        print(" -", table.name)


if __name__ == "__main__":
    initialize_database()
