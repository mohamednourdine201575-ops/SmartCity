"""YOLO inference helpers and background workers for the detection pages."""

from pathlib import Path

import cv2
from PyQt6.QtCore import QThread, pyqtSignal


class DetectionResult:
    """Result of a single-frame detection."""
    def __init__(self):
        self.boxes = []     # one dict per object: x1, y1, x2, y2, conf, cls, label
        self.image = None   # annotated frame as a numpy BGR array


class ModelManager:
    """Model singleton: weights are loaded once and reused for every frame."""
    _model = None
    _model_path = None
    _conf = 0.25
    _iou = 0.45
    _max_det = 300

    @classmethod
    def load(cls, model_path: str):
        if cls._model is not None and cls._model_path == model_path:
            return cls._model
        path = Path(model_path)
        if not path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        from ultralytics import YOLO
        cls._model = YOLO(str(path))
        cls._model_path = model_path
        return cls._model

    @classmethod
    def set_params(cls, conf: float = 0.25, iou: float = 0.45, max_det: int = 300):
        # Given: the model page writes its three controls into these defaults.
        cls._conf = conf
        cls._iou = iou
        cls._max_det = max_det

    @classmethod
    def predict(cls, model, source, conf=None, iou=None, max_det=None):
        conf = cls._conf if conf is None else conf
        iou = cls._iou if iou is None else iou
        max_det = cls._max_det if max_det is None else max_det
        imgsz = getattr(model, "overrides", {}).get("imgsz", 640)
        return model.predict(
            source=source,
            conf=conf,
            iou=iou,
            max_det=max_det,
            imgsz=imgsz,
            verbose=False,
        )


def _class_color(cls_id: int) -> tuple:
    """Return a deterministic bright BGR color for a class ID."""
    palette = [
        (238, 211, 34),   # cyan
        (250, 139, 167),  # violet
        (153, 211, 52),   # green
        (130, 113, 251),  # rose
        (36, 191, 251),   # amber
        (248, 189, 56),   # sky
    ]
    return palette[cls_id % len(palette)]


def _draw_boxes(r, frame):
    det = DetectionResult()
    annotated = frame.copy()
    names = getattr(r, "names", {}) or {}
    boxes = getattr(r, "boxes", None)

    if boxes is not None:
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            conf = float(box.conf[0].item())
            cls_id = int(box.cls[0].item())
            label = str(names.get(cls_id, cls_id))

            det.boxes.append({
                "x1": x1,
                "y1": y1,
                "x2": x2,
                "y2": y2,
                "conf": conf,
                "cls": cls_id,
                "label": label,
            })

            color = _class_color(cls_id)
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

            text = f"{label} {conf:.2f}"
            (tw, th), baseline = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
            ty1 = max(y1 - th - baseline - 4, 0)
            cv2.rectangle(annotated, (x1, ty1), (x1 + tw + 6, ty1 + th + baseline + 4), color, -1)
            cv2.putText(
                annotated,
                text,
                (x1 + 3, ty1 + th + 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (15, 23, 42),
                1,
                cv2.LINE_AA,
            )

    det.image = annotated
    return det


class ImageDetectThread(QThread):
    """Single-image detection thread."""
    finished = pyqtSignal(object)   # DetectionResult
    progress = pyqtSignal(int)
    error = pyqtSignal(str)

    def __init__(self, image_path: str, model_path: str):
        super().__init__()
        self.image_path = image_path
        self.model_path = model_path

    def run(self):
        try:
            self.progress.emit(20)
            model = ModelManager.load(self.model_path)
            self.progress.emit(50)
            frame = cv2.imread(self.image_path)
            if frame is None:
                self.error.emit("Cannot read the image file")
                return
            results = ModelManager.predict(model, frame)
            self.progress.emit(80)
            det = _draw_boxes(results[0], frame)
            self.progress.emit(100)
            self.finished.emit(det)
        except Exception as e:
            self.error.emit(str(e))


class VideoDetectThread(QThread):
    """Frame-by-frame video detection thread."""
    frame_ready = pyqtSignal(object, object, bool)  # (frame, result, inference_ran)
    progress_update = pyqtSignal(int, int)       # (current, total)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, video_path: str, model_path: str, frame_interval: int = 2):
        super().__init__()
        self.video_path = video_path
        self.model_path = model_path
        self.frame_interval = frame_interval
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self):
        try:
            cap = cv2.VideoCapture(self.video_path)
            if not cap.isOpened():
                self.error.emit("Cannot open the video file")
                return
            total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            model = ModelManager.load(self.model_path)
            frame_idx = 0
            while cap.isOpened() and not self._stop:
                ret, frame = cap.read()
                if not ret:
                    break
                if frame_idx % self.frame_interval == 0:
                    results = ModelManager.predict(model, frame)
                    det = _draw_boxes(results[0], frame)
                    self.frame_ready.emit(det.image, det, True)
                else:
                    self.frame_ready.emit(frame, DetectionResult(), False)
                self.progress_update.emit(frame_idx, max(total, 1))
                frame_idx += 1
                self.msleep(33)
            cap.release()
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))


class CameraDetectThread(QThread):
    """Live camera detection thread."""
    frame_ready = pyqtSignal(object, object, bool)  # (frame, result, inference_ran)
    error = pyqtSignal(str)

    def __init__(self, camera_id: int, model_path: str, frame_interval: int = 3):
        super().__init__()
        self.camera_id = camera_id
        self.model_path = model_path
        self.frame_interval = frame_interval
        self._stop = False
        self._detect_enabled = True

    def stop(self):
        self._stop = True

    def set_detect(self, enabled: bool):
        self._detect_enabled = enabled

    def run(self):
        try:
            cap = cv2.VideoCapture(self.camera_id)
            if not cap.isOpened():
                self.error.emit(f"Cannot open the camera (ID: {self.camera_id})")
                return
            model = ModelManager.load(self.model_path)
            frame_idx = 0
            while not self._stop:
                ret, frame = cap.read()
                if not ret:
                    self.msleep(30)
                    continue
                if self._detect_enabled and frame_idx % self.frame_interval == 0:
                    results = ModelManager.predict(model, frame)
                    det = _draw_boxes(results[0], frame)
                    self.frame_ready.emit(det.image, det, True)
                else:
                    self.frame_ready.emit(frame, DetectionResult(), False)
                frame_idx += 1
                self.msleep(30)
            cap.release()
        except Exception as e:
            self.error.emit(str(e))
