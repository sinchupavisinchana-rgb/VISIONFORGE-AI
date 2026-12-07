
import uuid
from pathlib import Path

import cv2
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.image_analysis import ImageAnalysis
from app.services.image_service import analyze_image
from app.ai_engine.config import (
    UPLOAD_DIR,
    SUPPORTED_IMAGE_EXTENSIONS,
    MAX_IMAGE_SIZE_MB
)
from app.ai_engine.detection_engine import detection_engine

router = APIRouter(
    prefix="/api/v1/images",
    tags=["Image Intelligence"]
)


@router.post("/detect")
async def detect_image(
    file: UploadFile = File(...),
    confidence: float = Form(0.25),
    classes: str = Form(None),
    db: Session = Depends(get_db)
):
    if not 0 < confidence <= 1:
        raise HTTPException(
            status_code=400,
            detail="Confidence must be between 0 and 1."
        )

    extension = Path(file.filename or "").suffix.lower()

    if extension not in SUPPORTED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    max_size = MAX_IMAGE_SIZE_MB * 1024 * 1024

    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"Image exceeds {MAX_IMAGE_SIZE_MB} MB."
        )

    filename = f"{uuid.uuid4().hex}{extension}"
    image_path = UPLOAD_DIR / filename

    try:
        image_path.write_bytes(content)

        image = cv2.imread(str(image_path))

        if image is None:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is not a valid image."
            )

        # Treat Swagger's default placeholder as no filter.
        selected_classes = None
        class_text = (classes or "").strip()

        if class_text and class_text.lower() not in {
            "string", "none", "null"
        }:
            model = detection_engine.load_model()

            class_names = [
                name.strip().lower()
                for name in class_text.split(",")
                if name.strip()
            ]

            name_map = {
                str(name).lower(): int(class_id)
                for class_id, name in model.names.items()
            }

            unknown = [
                name for name in class_names
                if name not in name_map
            ]

            if unknown:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unknown object classes: {unknown}"
                )

            selected_classes = [
                name_map[name] for name in class_names
            ]

        result = analyze_image(
            db=db,
            image_path=str(image_path),
            confidence=confidence,
            classes=selected_classes
        )

        return result

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Image analysis failed: {str(error)}"
        )


@router.get("/{analysis_id}")
def get_image_analysis(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    record = (
        db.query(ImageAnalysis)
        .filter(ImageAnalysis.id == analysis_id)
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Image analysis not found."
        )

    return {
        "id": record.id,
        "filename": record.original_filename,
        "total_objects": record.total_objects,
        "image_width": record.image_width,
        "image_height": record.image_height,
        "processing_time": record.processing_time,
        "confidence_threshold": record.confidence_threshold,
        "detections": record.detection_results,
        "status": record.status,
        "annotated_image_url": (
            f"/api/v1/images/{record.id}/annotated"
        )
    }


@router.get("/{analysis_id}/annotated")
def get_annotated_image(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    record = (
        db.query(ImageAnalysis)
        .filter(ImageAnalysis.id == analysis_id)
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Image analysis not found."
        )

    image_path = Path(record.annotated_image_path or "")

    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Annotated image file not found."
        )

    return FileResponse(
        path=str(image_path),
        media_type="image/jpeg",
        filename=f"visionforge_{analysis_id}.jpg"
    )
