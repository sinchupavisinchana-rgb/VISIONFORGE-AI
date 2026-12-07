
import time
from pathlib import Path

import cv2
from ultralytics import YOLO

from app.ai_engine.config import (
    MODEL_NAME,
    DEVICE,
    DEFAULT_CONFIDENCE,
    DEFAULT_IOU,
    OUTPUT_DIR
)


class VisionDetectionEngine:

    def __init__(self):
        self.model = None
        self.model_name = MODEL_NAME

    def load_model(self):
        """Load YOLO model once and reuse it."""

        if self.model is None:
            print(f"Loading AI model: {self.model_name}")

            self.model = YOLO(self.model_name)

            print("YOLO model loaded successfully.")

        return self.model

    def detect_image(
        self,
        image_path,
        confidence=DEFAULT_CONFIDENCE,
        classes=None
    ):
        """Detect and classify objects in an image."""

        start_time = time.perf_counter()

        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        if not 0 < confidence <= 1:
            raise ValueError(
                "Confidence must be greater than 0 and at most 1."
            )

        model = self.load_model()

        results = model.predict(
            source=str(image_path),
            conf=confidence,
            iou=DEFAULT_IOU,
            classes=classes,
            device=DEVICE,
            verbose=False
        )

        result = results[0]

        detections = []
        class_counts = {}

        if result.boxes is not None:

            for box in result.boxes:

                coordinates = (
                    box.xyxy[0].cpu().tolist()
                )

                class_id = int(
                    box.cls[0].item()
                )

                score = float(
                    box.conf[0].item()
                )

                class_name = result.names[class_id]

                detection = {
                    "class_id": class_id,
                    "class_name": class_name,
                    "confidence": round(score, 4),
                    "bounding_box": {
                        "x1": round(coordinates[0], 2),
                        "y1": round(coordinates[1], 2),
                        "x2": round(coordinates[2], 2),
                        "y2": round(coordinates[3], 2)
                    }
                }

                detections.append(detection)

                class_counts[class_name] = (
                    class_counts.get(class_name, 0) + 1
                )

        # Generate annotated image
        annotated_image = result.plot()

        output_path = (
            OUTPUT_DIR /
            f"{image_path.stem}_detected.jpg"
        )

        saved = cv2.imwrite(
            str(output_path),
            annotated_image
        )

        if not saved:
            raise RuntimeError(
                "Could not save annotated image."
            )

        processing_time = (
            time.perf_counter() - start_time
        )

        height, width = result.orig_shape

        return {
            "success": True,
            "model": self.model_name,
            "original_filename": image_path.name,
            "image_width": width,
            "image_height": height,
            "total_objects": len(detections),
            "class_counts": class_counts,
            "detections": detections,
            "annotated_image": str(output_path),
            "confidence_threshold": confidence,
            "processing_time": round(
                processing_time, 4
            )
        }


# Shared engine instance
detection_engine = VisionDetectionEngine()
