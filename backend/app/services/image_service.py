
from pathlib import Path

from sqlalchemy.orm import Session

from app.ai_engine.detection_engine import detection_engine
from app.models.image_analysis import ImageAnalysis
from app.models.detected_object import DetectedObject


def analyze_image(
    db: Session,
    image_path: str,
    user_id: int = None,
    confidence: float = 0.25,
    classes: list = None
):
    """Run YOLO detection and save results to PostgreSQL."""

    result = detection_engine.detect_image(
        image_path=image_path,
        confidence=confidence,
        classes=classes
    )

    image_record = ImageAnalysis(
        user_id=user_id,
        original_filename=result["original_filename"],
        file_path=str(image_path),
        image_width=result["image_width"],
        image_height=result["image_height"],
        total_objects=result["total_objects"],
        processing_time=result["processing_time"],
        confidence_threshold=confidence,
        detection_results=result["detections"],
        annotated_image_path=result["annotated_image"],
        status="completed"
    )

    db.add(image_record)
    db.flush()

    for detection in result["detections"]:

        bbox = detection["bounding_box"]

        object_record = DetectedObject(
            image_analysis_id=image_record.id,
            object_class=detection["class_name"],
            confidence=detection["confidence"],
            x1=bbox["x1"],
            y1=bbox["y1"],
            x2=bbox["x2"],
            y2=bbox["y2"]
        )

        db.add(object_record)

    db.commit()
    db.refresh(image_record)

    result["analysis_id"] = image_record.id

    result["annotated_image_url"] = (
        f"/api/v1/images/{image_record.id}/annotated"
    )

    return result
