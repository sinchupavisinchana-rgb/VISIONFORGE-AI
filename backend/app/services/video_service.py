
import time
import uuid
from pathlib import Path

import cv2
from sqlalchemy.orm import Session

from app.ai_engine.config import (
    DEVICE,
    DEFAULT_CONFIDENCE,
    DEFAULT_IOU,
    OUTPUT_DIR
)
from app.ai_engine.detection_engine import detection_engine
from app.models.video_analysis import VideoAnalysis
from app.models.detected_object import DetectedObject
from app.models.tracking import TrackingRecord


def analyze_video(
    db: Session,
    video_path: str,
    user_id: int = None,
    confidence: float = DEFAULT_CONFIDENCE
):
    start_time = time.perf_counter()

    video_path = Path(video_path)

    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    if not 0 < confidence <= 1:
        raise ValueError("Confidence must be greater than 0 and at most 1.")

    capture = cv2.VideoCapture(str(video_path))

    if not capture.isOpened():
        capture.release()
        raise ValueError("Could not open the uploaded video.")

    fps = capture.get(cv2.CAP_PROP_FPS)
    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

    capture.release()

    if fps <= 0:
        fps = 25.0

    duration = total_frames / fps if total_frames > 0 else 0

    output_path = OUTPUT_DIR / (
        f"{video_path.stem}_{uuid.uuid4().hex[:8]}_tracked.mp4"
    )

    writer = None
    detection_records = []
    track_stats = {}
    class_counts = {}

    processed_frames = 0
    total_objects = 0

    try:
        model = detection_engine.load_model()

        results = model.track(
            source=str(video_path),
            stream=True,
            persist=False,
            tracker="bytetrack.yaml",
            conf=confidence,
            iou=DEFAULT_IOU,
            device=DEVICE,
            verbose=False
        )

        for frame_number, result in enumerate(results, start=1):

            annotated_frame = result.plot()

            if writer is None:
                frame_height, frame_width = annotated_frame.shape[:2]

                writer = cv2.VideoWriter(
                    str(output_path),
                    cv2.VideoWriter_fourcc(*"mp4v"),
                    fps,
                    (frame_width, frame_height)
                )

                if not writer.isOpened():
                    raise RuntimeError(
                        "Could not create the annotated video."
                    )

            writer.write(annotated_frame)
            processed_frames += 1

            if result.boxes is None:
                continue

            boxes = result.boxes
            track_ids = (
                boxes.id.int().cpu().tolist()
                if boxes.id is not None
                else [None] * len(boxes)
            )

            coordinates_list = boxes.xyxy.cpu().tolist()
            class_ids = boxes.cls.int().cpu().tolist()
            confidences = boxes.conf.cpu().tolist()

            for coordinates, class_id, score, track_id in zip(
                coordinates_list,
                class_ids,
                confidences,
                track_ids
            ):
                class_name = result.names[int(class_id)]

                x1, y1, x2, y2 = coordinates
                score = float(score)

                total_objects += 1

                class_counts[class_name] = (
                    class_counts.get(class_name, 0) + 1
                )

                detection_records.append(
                    DetectedObject(
                        object_class=class_name,
                        confidence=score,
                        x1=float(x1),
                        y1=float(y1),
                        x2=float(x2),
                        y2=float(y2),
                        frame_number=frame_number,
                        track_id=track_id
                    )
                )

                if track_id is not None:
                    if track_id not in track_stats:
                        track_stats[track_id] = {
                            "object_class": class_name,
                            "first_frame": frame_number,
                            "last_frame": frame_number,
                            "total_frames": 0,
                            "confidence_sum": 0.0,
                            "trajectory": []
                        }

                    stats = track_stats[track_id]

                    stats["last_frame"] = frame_number
                    stats["total_frames"] += 1
                    stats["confidence_sum"] += score

                    center_x = (float(x1) + float(x2)) / 2
                    center_y = (float(y1) + float(y2)) / 2

                    stats["trajectory"].append({
                        "frame": frame_number,
                        "x": round(center_x, 2),
                        "y": round(center_y, 2)
                    })

        if writer is None or processed_frames == 0:
            raise ValueError("No video frames could be processed.")

        writer.release()
        writer = None

        processing_time = time.perf_counter() - start_time

        video_record = VideoAnalysis(
            user_id=user_id,
            original_filename=video_path.name,
            file_path=str(video_path),
            duration=round(duration, 2),
            fps=round(fps, 2),
            total_frames=total_frames,
            processed_frames=processed_frames,
            total_objects=total_objects,
            unique_tracks=len(track_stats),
            processing_time=round(processing_time, 4),
            detection_summary=class_counts,
            annotated_video_path=str(output_path),
            status="completed"
        )

        db.add(video_record)
        db.flush()

        for detection in detection_records:
            detection.video_analysis_id = video_record.id
            db.add(detection)

        for track_id, stats in track_stats.items():
            average_confidence = (
                stats["confidence_sum"] / stats["total_frames"]
                if stats["total_frames"] else 0
            )

            db.add(
                TrackingRecord(
                    video_analysis_id=video_record.id,
                    track_id=track_id,
                    object_class=stats["object_class"],
                    first_frame=stats["first_frame"],
                    last_frame=stats["last_frame"],
                    total_frames_tracked=stats["total_frames"],
                    average_confidence=round(average_confidence, 4),
                    trajectory=stats["trajectory"]
                )
            )

        db.commit()
        db.refresh(video_record)

        return {
            "success": True,
            "analysis_id": video_record.id,
            "original_filename": video_path.name,
            "model": "yolo11n.pt",
            "duration": round(duration, 2),
            "fps": round(fps, 2),
            "total_frames": total_frames,
            "processed_frames": processed_frames,
            "total_objects": total_objects,
            "unique_tracks": len(track_stats),
            "class_counts": class_counts,
            "processing_time": round(processing_time, 4),
            "annotated_video": str(output_path),
            "annotated_video_url": (
                f"/api/v1/videos/{video_record.id}/annotated"
            ),
            "status": "completed"
        }

    except Exception:
        db.rollback()
        raise

    finally:
        if writer is not None:
            writer.release()
