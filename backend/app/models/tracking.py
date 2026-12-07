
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


class TrackingRecord(Base):
    __tablename__ = "tracking_records"

    id = Column(Integer, primary_key=True, index=True)

    video_analysis_id = Column(
        Integer,
        ForeignKey("video_analyses.id", ondelete="CASCADE"),
        nullable=False
    )

    track_id = Column(Integer, nullable=False)

    object_class = Column(String(100), nullable=False)

    first_frame = Column(Integer)

    last_frame = Column(Integer)

    total_frames_tracked = Column(Integer, default=0)

    average_confidence = Column(Float)

    trajectory = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
