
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


class VideoAnalysis(Base):
    __tablename__ = "video_analyses"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True
    )

    original_filename = Column(String(255), nullable=False)

    file_path = Column(String(500), nullable=False)

    duration = Column(Float)

    fps = Column(Float)

    total_frames = Column(Integer)

    processed_frames = Column(Integer, default=0)

    total_objects = Column(Integer, default=0)

    unique_tracks = Column(Integer, default=0)

    processing_time = Column(Float)

    detection_summary = Column(JSON, nullable=True)

    annotated_video_path = Column(String(500))

    status = Column(String(50), default="pending")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
