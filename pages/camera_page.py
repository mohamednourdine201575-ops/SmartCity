# Camera detection page

import os
from datetime import datetime
from pathlib import Path

import cv2
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSplitter, QSpinBox, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal

from utils.detector import CameraDetectThread, DetectionResult
from utils.helpers import numpy_to_pixmap, make_stat_card, make_mini_stat_card


class CameraPage(QWidget):
    request_history_refresh = pyqtSignal()

    def __init__(self, db, state: dict):
        super().__init__()
        self.db = db
        self.state = state
        self._thread = None
        self._cumulative = {}
        self._total_count = 0
        self._conf_sum = 0
        self._screenshot_count = 0
        self._last_frame = None
        self._detect_on = True
        self._build_ui()

        # ── UI construction ─────────────────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        layout.addWidget(self._build_toolbar())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._build_camera_card())
        splitter.addWidget(self._build_result_card())
        splitter.setSizes([620, 380])
        layout.addWidget(splitter, 1)

        self.status_bar = QLabel("Set a camera ID, then start")
        self.status_bar.setObjectName("status_bar")
        self.status_bar.setFixedHeight(28)
        layout.addWidget(self.status_bar)

    def _build_toolbar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("card")
        bar.setFixedHeight(64)
        row = QHBoxLayout(bar)
        row.setContentsMargins(16, 8, 16, 8)
        row.setSpacing(10)

        cam_lbl = QLabel("Camera ID:")
        cam_lbl.setStyleSheet("color: rgba(148,163,184,0.9); font-size: 13px;")
        self.cam_spin = QSpinBox()
        self.cam_spin.setRange(0, 10)
        self.cam_spin.setValue(0)
        self.cam_spin.setFixedWidth(65)

        self.btn_start = QPushButton("📷  Start")
        self.btn_start.setObjectName("success_btn")
        self.btn_start.clicked.connect(self._start_camera)

        self.btn_stop = QPushButton("⏹  Stop")
        self.btn_stop.setObjectName("danger_btn")
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self._stop_camera)

        self.btn_toggle = QPushButton("✅  Detect: ON")
        self.btn_toggle.setObjectName("secondary_btn")
        self.btn_toggle.setEnabled(False)
        self.btn_toggle.clicked.connect(self._toggle_detect)

        self.btn_shot = QPushButton("📸  Snapshot")
        self.btn_shot.setObjectName("primary_btn")
        self.btn_shot.setEnabled(False)
        self.btn_shot.clicked.connect(self._save_screenshot)

        interval_lbl = QLabel("Every N frames:")
        interval_lbl.setStyleSheet("color: rgba(148,163,184,0.9); font-size: 13px;")
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 30)
        self.interval_spin.setValue(3)
        self.interval_spin.setFixedWidth(65)

        row.addWidget(cam_lbl)
        row.addWidget(self.cam_spin)
        for w in (self.btn_start, self.btn_stop, self.btn_toggle, self.btn_shot):
            row.addWidget(w)
        row.addStretch()
        row.addWidget(interval_lbl)
        row.addWidget(self.interval_spin)
        return bar

    def _build_camera_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("LIVE CAMERA")
        title.setObjectName("card_title")
        layout.addWidget(title)

        self.cam_label = QLabel()
        self.cam_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cam_label.setMinimumSize(480, 360)
        self.cam_label.setText("Waiting for camera...")
        self.cam_label.setStyleSheet(
            "color: rgba(148,163,184,0.7); font-size: 14px;"
            " background: rgba(15,23,42,0.8);"
            " border: 2px dashed rgba(34,211,238,0.38);"
            " border-radius: 0 0 14px 14px;"
        )
        layout.addWidget(self.cam_label, 1)
        return card

    def _build_result_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 10)
        layout.setSpacing(8)

        title = QLabel("LIVE STATS")
        title.setObjectName("card_title")
        layout.addWidget(title)

        inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        inner_layout = QVBoxLayout(inner)
        inner_layout.setContentsMargins(10, 8, 10, 8)
        inner_layout.setSpacing(10)

        # Five stat cards
        row1 = QHBoxLayout()
        row1.setSpacing(6)
        self.s_obj_w,  self.s_obj_v  = make_mini_stat_card("0",  "Objects", "#38BDF8")
        self.s_cls_w,  self.s_cls_v  = make_mini_stat_card("0",  "Classes",     "#A78BFA")
        self.s_conf_w, self.s_conf_v = make_mini_stat_card("—",  "Conf.",     "#22D3EE")
        for w in (self.s_obj_w, self.s_cls_w, self.s_conf_w):
            row1.addWidget(w)
        inner_layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(6)
        self.s_total_w, self.s_total_v = make_mini_stat_card("0", "Sampled",  "#F87171")
        self.s_shot_w,  self.s_shot_v  = make_mini_stat_card("0", "Shots",    "#FBBF24")
        row2.addWidget(self.s_total_w)
        row2.addWidget(self.s_shot_w)
        inner_layout.addLayout(row2)

        # Current-frame distribution
        dist_lbl = QLabel("▌ Latest sampled frame")
        dist_lbl.setStyleSheet(
            "font-family: Segoe UI; font-size: 13px; font-weight: bold;"
            " color: #7DD3FC; background: transparent;"
        )
        inner_layout.addWidget(dist_lbl)
        self.dist_text = QLabel("—")
        self.dist_text.setWordWrap(True)
        self.dist_text.setStyleSheet(
            "color: #E2E8F0; font-size: 12px; background: rgba(2,6,23,0.45);"
            " border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; padding: 6px;"
        )
        inner_layout.addWidget(self.dist_text)

        # Session totals
        sess_lbl = QLabel("▌ Session")
        sess_lbl.setStyleSheet(
            "font-family: Segoe UI; font-size: 13px; font-weight: bold;"
            " color: #7DD3FC; background: transparent;"
        )
        inner_layout.addWidget(sess_lbl)
        self.sess_text = QLabel("—")
        self.sess_text.setWordWrap(True)
        self.sess_text.setStyleSheet(
            "color: #E2E8F0; font-size: 12px; background: rgba(2,6,23,0.45);"
            " border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; padding: 6px;"
        )
        inner_layout.addWidget(self.sess_text)
        inner_layout.addStretch()

        # Persist the session to the history table
        self.btn_save_hist = QPushButton("💾  Save to history")
        self.btn_save_hist.setObjectName("secondary_btn")
        self.btn_save_hist.setEnabled(False)
        self.btn_save_hist.clicked.connect(self._save_to_history)
        inner_layout.addWidget(self.btn_save_hist)

        layout.addWidget(inner, 1)
        return card

        # ── Core logic ──────────────────────────────────────────────────────────

    def _start_camera(self):
        self._cumulative = {}
        self._total_count = 0
        self._conf_sum = 0
        self._screenshot_count = 0
        self._detect_on = True
        self.btn_toggle.setText("✅  Detect: ON")

        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_toggle.setEnabled(True)
        self.btn_shot.setEnabled(True)
        self.btn_save_hist.setEnabled(False)
        self._set_status("Starting camera...")

        self._thread = CameraDetectThread(
            self.cam_spin.value(),
            self.state["model_path"],
            self.interval_spin.value()
        )
        self._thread.frame_ready.connect(self._on_frame)
        self._thread.error.connect(self._on_error)
        self._thread.start()
        self._set_status(f"Camera {self.cam_spin.value()} started")

    def _stop_camera(self):
        if self._thread and self._thread.isRunning():
            self._thread.stop()
            self._thread.wait(3000)
        self._thread = None
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_toggle.setEnabled(False)
        self.btn_shot.setEnabled(False)
        self.btn_save_hist.setEnabled(self._total_count > 0)
        self.cam_label.setText("Camera stopped")
        self._set_status(f"Camera stopped  |  {self._total_count} ")

    def _toggle_detect(self):
        self._detect_on = not self._detect_on
        if self._thread:
            self._thread.set_detect(self._detect_on)
        state = "on" if self._detect_on else "off"
        self.btn_toggle.setText(f"{'✅' if self._detect_on else '❌'}  Detect: {state}")

    def _on_frame(self, frame, det: DetectionResult, inference_ran: bool):
        self._last_frame = frame
        pixmap = numpy_to_pixmap(frame)
        self.cam_label.setPixmap(
            pixmap.scaled(
                self.cam_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation
            )
        )

        if not inference_ran:
            return

        boxes = det.boxes
        cls_map = {}
        confs = []
        for b in boxes:
            cls_map[b['label']] = cls_map.get(b['label'], 0) + 1
            confs.append(b['conf'])
            self._cumulative[b['label']] = self._cumulative.get(b['label'], 0) + 1
        self._total_count += len(boxes)
        self._conf_sum += sum(confs)

        avg_conf = sum(confs) / len(confs) if confs else 0.0
        self.s_obj_v.setText(str(len(boxes)))
        self.s_cls_v.setText(str(len(cls_map)))
        self.s_conf_v.setText(f"{avg_conf:.1%}" if confs else "—")
        self.s_total_v.setText(str(self._total_count))
        self.s_shot_v.setText(str(self._screenshot_count))

        self.dist_text.setText(
            "  ".join(f"{k}: {v}" for k, v in cls_map.items()) or "No objects"
        )
        cum_text = "  ".join(
            f"{k}: {v}" for k, v in sorted(self._cumulative.items(), key=lambda x: -x[1])
        )
        self.sess_text.setText(
            f"Sampled detections: {self._total_count}\n{cum_text}"
            if cum_text else "n/a"
        )

    def _on_error(self, msg: str):
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_toggle.setEnabled(False)
        self.btn_shot.setEnabled(False)
        self._set_status(f"Camera error: {msg}")

    def _save_screenshot(self):
        if self._last_frame is None:
            return
        save_dir = Path("screenshots")
        save_dir.mkdir(exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = str(save_dir / f"screenshot_{ts}.png")
        cv2.imwrite(path, self._last_frame)
        self._screenshot_count += 1
        self.s_shot_v.setText(str(self._screenshot_count))
        self._set_status(f"Snapshot saved: {path}")

    def _save_to_history(self):
        avg_conf = (self._conf_sum / self._total_count
                    if self._total_count > 0 else 0.0)
        self.db.add_history(
            "camera", f"Camera {self.cam_spin.value()}",
            self.state["model_path"],
            self._total_count, self._cumulative, avg_conf
        )
        self.btn_save_hist.setEnabled(False)
        self.request_history_refresh.emit()
        self._set_status("Session saved to history")

    def _set_status(self, text: str):
        self.status_bar.setText(text)
