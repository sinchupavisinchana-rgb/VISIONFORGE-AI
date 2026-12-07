
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.image_analysis import ImageAnalysis
from app.models.video_analysis import VideoAnalysis
from app.models.detected_object import DetectedObject


def get_dashboard_analytics(db: Session):

    total_images = (
        db.query(func.count(ImageAnalysis.id)).scalar() or 0
    )

    total_videos = (
        db.query(func.count(VideoAnalysis.id)).scalar() or 0
    )

    image_objects = (
        db.query(func.coalesce(func.sum(ImageAnalysis.total_objects), 0))
        .scalar()
    )

    video_objects = (
        db.query(func.coalesce(func.sum(VideoAnalysis.total_objects), 0))
        .scalar()
    )

    total_objects = int(image_objects) + int(video_objects)

    total_tracks = (
        db.query(func.coalesce(func.sum(VideoAnalysis.unique_tracks), 0))
        .scalar()
    )

    image_avg = (
        db.query(func.avg(ImageAnalysis.processing_time))
        .filter(ImageAnalysis.status == "completed")
        .scalar()
    )

    video_avg = (
        db.query(func.avg(VideoAnalysis.processing_time))
        .filter(VideoAnalysis.status == "completed")
        .scalar()
    )

    class_rows = (
        db.query(
            DetectedObject.object_class,
            func.count(DetectedObject.id).label("count")
        )
        .group_by(DetectedObject.object_class)
        .order_by(func.count(DetectedObject.id).desc())
        .limit(10)
        .all()
    )

    class_counts = {
        row.object_class: row.count
        for row in class_rows
    }

    processing_times = []

    if image_avg is not None:
        processing_times.append(float(image_avg))

    if video_avg is not None:
        processing_times.append(float(video_avg))

    average_processing_time = (
        sum(processing_times) / len(processing_times)
        if processing_times else 0
    )

    return {
        "success": True,
        "total_images_analyzed": total_images,
        "total_videos_analyzed": total_videos,
        "total_objects_detected": total_objects,
        "total_unique_tracks": int(total_tracks),
        "average_processing_time": round(
            average_processing_time, 4
        ),
        "most_detected_classes": class_counts
    }
