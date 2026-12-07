
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    JSON
)
from sqlalchemy.sql import func

from app.database.connection import Base


class ImageAnalysis(Base):
    __tablename__ = "image_analyses"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    original_filename = Column(String(255), nullable=False)

    file_path = Column(String(500), nullable=False)

    image_width = Column(Integer)

    image_height = Column(Integer)

    total_objects = Column(Integer, default=0)

    processing_time = Column(Float)

    confidence_threshold = Column(Float, default=0.25)

    detection_results = Column(JSON, nullable=True)

    annotated_image_path = Column(String(500))

    status = Column(String(50), default="pending")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
