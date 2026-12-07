
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.video_analysis import VideoAnalysis
from app.services.video_service import analyze_video
from app.ai_engine.config import (
    UPLOAD_DIR,
    SUPPORTED_VIDEO_EXTENSIONS,
    MAX_VIDEO_SIZE_MB
)

router = APIRouter(
    prefix="/api/v1/videos",
    tags=["Video Intelligence"]
)


@router.post("/track")
async def track_video(
    file: UploadFile = File(...),
    confidence: float = Form(0.25),
    db: Session = Depends(get_db)
):
    if not 0 < confidence <= 1:
        raise HTTPException(
            status_code=400,
            detail="Confidence must be between 0 and 1."
        )

    extension = Path(file.filename or "").suffix.lower()

    if extension not in SUPPORTED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded video is empty."
        )

    max_size = MAX_VIDEO_SIZE_MB * 1024 * 1024

    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"Video exceeds {MAX_VIDEO_SIZE_MB} MB."
        )

    filename = f"{uuid.uuid4().hex}{extension}"
    video_path = UPLOAD_DIR / filename

    try:
        video_path.write_bytes(content)

        result = analyze_video(
            db=db,
            video_path=str(video_path),
            confidence=confidence
        )

        return result

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Video processing failed: {str(error)}"
        )


@router.get("/{analysis_id}")
def get_video_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    record = (
        db.query(VideoAnalysis)
        .filter(VideoAnalysis.id == analysis_id)
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Video analysis not found."
        )

    return {
        "id": record.id,
        "filename": record.original_filename,
        "duration": record.duration,
        "fps": record.fps,
        "total_frames": record.total_frames,
        "processed_frames": record.processed_frames,
        "total_objects": record.total_objects,
        "unique_tracks": record.unique_tracks,
        "processing_time": record.processing_time,
        "detection_summary": record.detection_summary,
        "status": record.status,
        "annotated_video_url": (
            f"/api/v1/videos/{record.id}/annotated"
        )
    }


@router.get("/{analysis_id}/annotated")
def get_annotated_video(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    record = (
        db.query(VideoAnalysis)
        .filter(VideoAnalysis.id == analysis_id)
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Video analysis not found."
        )

    video_path = Path(record.annotated_video_path or "")

    if not video_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Annotated video file not found."
        )

    return FileResponse(
        path=str(video_path),
        media_type="video/mp4",
        filename=f"visionforge_{analysis_id}.mp4"
    )
