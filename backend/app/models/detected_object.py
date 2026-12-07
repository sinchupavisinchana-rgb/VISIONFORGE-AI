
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


class DetectedObject(Base):
    __tablename__ = "detected_objects"

    id = Column(Integer, primary_key=True, index=True)

    image_analysis_id = Column(
        Integer,
        ForeignKey("image_analyses.id", ondelete="CASCADE"),
        nullable=True
    )

    video_analysis_id = Column(
        Integer,
        ForeignKey("video_analyses.id", ondelete="CASCADE"),
        nullable=True
    )

    object_class = Column(String(100), nullable=False)

    confidence = Column(Float, nullable=False)

    x1 = Column(Float)
    y1 = Column(Float)
    x2 = Column(Float)
    y2 = Column(Float)

    frame_number = Column(Integer, nullable=True)

    track_id = Column(Integer, nullable=True)

    metadata_json = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
