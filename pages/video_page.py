# Video detection page

import os
from pathlib import Path

import cv2
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QSplitter, QFileDialog, QSpinBox, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap

from utils.detector import VideoDetectThread, DetectionResult
from utils.helpers import numpy_to_pixmap, make_mini_stat_card


class VideoPage(QWidget):
    request_history_refresh = pyqtSignal()

    def __init__(self, db, state: dict):
        super().__init__()
        self.db = db
        self.state = state
        self._video_path = None
        self._thread = None
        self._cumulative = {}
        self._total_count = 0
        self._conf_sum = 0.0
        self._build_ui()

        # ── UI construction

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        layout.addWidget(self._build_toolbar())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._build_video_card())
        splitter.addWidget(self._build_result_card())
        splitter.setSizes([640, 420])
        layout.addWidget(splitter, 1)

        self.status_bar = QLabel("Open a video to start")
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

        self.btn_open = QPushButton("📂  Open")
        self.btn_open.setObjectName("primary_btn")
        self.btn_open.clicked.connect(self._open_video)

        self.btn_start = QPushButton("▶  Detect")
        self.btn_start.setObjectName("success_btn")
        self.btn_start.setEnabled(False)
        self.btn_start.clicked.connect(self._start_detect)

        self.btn_stop = QPushButton("⏹  Stop")
        self.btn_stop.setObjectName("danger_btn")
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self._stop_detect)

        self.btn_export = QPushButton("💾  Frame")
        self.btn_export.setObjectName("secondary_btn")
        self.btn_export.setEnabled(False)
        self.btn_export.clicked.connect(self._export_frame)

        interval_lbl = QLabel("Every N frames:")
        interval_lbl.setStyleSheet("color: rgba(148,163,184,0.9); font-size: 13px;")
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 30)
        self.interval_spin.setValue(2)
        self.interval_spin.setFixedWidth(70)

        for w in (self.btn_open, self.btn_start, self.btn_stop, self.btn_export):
            row.addWidget(w)
        row.addStretch()
        row.addWidget(interval_lbl)
        row.addWidget(self.interval_spin)
        return bar

    def _build_video_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 10)
        layout.setSpacing(6)

        title = QLabel("VIDEO PLAYBACK")
        title.setObjectName("card_title")
        layout.addWidget(title)

        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setMinimumSize(500, 360)
        self.video_label.setText("Open a video file")
        self.video_label.setStyleSheet(
            "color: rgba(148,163,184,0.7); font-size: 14px;"
            " background: rgba(15,23,42,0.8);"
            " border: 2px dashed rgba(34,211,238,0.38);"
            " border-radius: 8px;"
        )
        layout.addWidget(self.video_label, 1)

        self.video_progress = QProgressBar()
        self.video_progress.setFixedHeight(10)
        self.video_progress.setStyleSheet("margin: 0 10px;")
        layout.addWidget(self.video_progress)

        self.video_info = QLabel("—")
        self.video_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_info.setStyleSheet(
            "color: rgba(148,163,184,0.8); font-size: 12px; padding: 2px; background: transparent;"
        )
        layout.addWidget(self.video_info)
        return card

    def _build_result_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 10)
        layout.setSpacing(8)

        title = QLabel("LIVE RESULTS")
        title.setObjectName("card_title")
        layout.addWidget(title)

        inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        inner_layout = QVBoxLayout(inner)
        inner_layout.setContentsMargins(10, 8, 10, 8)
        inner_layout.setSpacing(10)

        # Three mini stat cards
        mini_row = QHBoxLayout()
        mini_row.setSpacing(6)
        self.mini_obj_w,  self.mini_obj_v  = make_mini_stat_card("0", "Objects", "#38BDF8")
        self.mini_cls_w,  self.mini_cls_v  = make_mini_stat_card("0", "Classes",     "#A78BFA")
        self.mini_conf_w, self.mini_conf_v = make_mini_stat_card("—", "Avg conf", "#22D3EE")
        for w in (self.mini_obj_w, self.mini_cls_w, self.mini_conf_w):
            mini_row.addWidget(w)
        inner_layout.addLayout(mini_row)

        # Classes in the current frame
        cls_title = QLabel("▌ Latest sampled frame")
        cls_title.setStyleSheet(
            "font-family: Segoe UI; font-size: 13px; font-weight: bold;"
            " color: #7DD3FC; background: transparent;"
        )
        inner_layout.addWidget(cls_title)
        self.cur_cls_lbl = QLabel("—")
        self.cur_cls_lbl.setWordWrap(True)
        self.cur_cls_lbl.setStyleSheet(
            "color: #E2E8F0; font-size: 12px; background: rgba(2,6,23,0.45);"
            " border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; padding: 6px;"
        )
        inner_layout.addWidget(self.cur_cls_lbl)

        # Cumulative statistics
        cum_title = QLabel("▌ Sampled detections")
        cum_title.setStyleSheet(
            "font-family: Segoe UI; font-size: 13px; font-weight: bold;"
            " color: #7DD3FC; background: transparent;"
        )
        inner_layout.addWidget(cum_title)
        self.cum_lbl = QLabel("—")
        self.cum_lbl.setWordWrap(True)
        self.cum_lbl.setStyleSheet(
            "color: #E2E8F0; font-size: 12px; background: rgba(2,6,23,0.45);"
            " border: 1px solid rgba(255,255,255,0.1); border-radius: 6px; padding: 6px;"
        )
        inner_layout.addWidget(self.cum_lbl)
        inner_layout.addStretch()

        layout.addWidget(inner, 1)
        return card

        # ── Core logic ──────────────────────────────────────────────────────────

    def _open_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select video", "",
            "Videos (*.mp4 *.avi *.mov *.mkv *.flv *.wmv)"
        )
        if not path:
            return
        self._video_path = path
        self._stop_detect()

        cap = cv2.VideoCapture(path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = total / fps if fps > 0 else 0
        cap.release()

        self.video_info.setText(
            f"File: {Path(path).name}  |  {w}×{h}  |  {fps:.1f}fps  |"
            f"  {total} frames  |  {duration:.1f}s"
        )
        self.video_label.setText("Loaded. Click Detect.")
        self.video_progress.setValue(0)
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_export.setEnabled(False)
        self._set_status(f"Loaded: {Path(path).name}")
        self._reset_stats()

    def _start_detect(self):
        if not self._video_path:
            return
        self._cumulative = {}
        self._total_count = 0
        self._conf_sum = 0.0
        self.btn_start.setEnabled(False)
        self.btn_open.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_export.setEnabled(False)
        self._set_status("Detecting...")

        self._thread = VideoDetectThread(
            self._video_path, self.state["model_path"],
            self.interval_spin.value()
        )
        self._thread.frame_ready.connect(self._on_frame)
        self._thread.progress_update.connect(self._on_progress)
        self._thread.finished.connect(self._on_finished)
        self._thread.error.connect(self._on_error)
        self._thread.start()

    def _stop_detect(self):
        if self._thread and self._thread.isRunning():
            self._thread.stop()
            self._thread.wait(3000)
        self._thread = None
        self.btn_start.setEnabled(bool(self._video_path))
        self.btn_open.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_export.setEnabled(False)

    def _on_frame(self, frame, det: DetectionResult, inference_ran: bool):
        pixmap = numpy_to_pixmap(frame)
        self.video_label.setPixmap(
            pixmap.scaled(
                self.video_label.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.FastTransformation
            )
        )
        self._last_frame = frame
        self.btn_export.setEnabled(True)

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
        self.mini_obj_v.setText(str(len(boxes)))
        self.mini_cls_v.setText(str(len(cls_map)))
        self.mini_conf_v.setText(f"{avg_conf:.1%}" if confs else "—")

        cls_text = "  ".join(f"{k}: {v}" for k, v in cls_map.items()) or "No objects"
        self.cur_cls_lbl.setText(cls_text)

        cum_text = "  ".join(
            f"{k}: {v}" for k, v in sorted(self._cumulative.items(), key=lambda x: -x[1])
        ) or "n/a"
        self.cum_lbl.setText(f"Sampled detections: {self._total_count}\n{cum_text}")

    def _on_progress(self, current: int, total: int):
        pct = int(current / total * 100) if total > 0 else 0
        self.video_progress.setValue(pct)
        self._set_status(f"Frame {current}/{total}  ({pct}%)")

    def _on_finished(self):
        self.btn_start.setEnabled(True)
        self.btn_open.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.video_progress.setValue(100)

        avg_conf = (self._conf_sum / self._total_count
                    if self._total_count > 0 else 0.0)
        self.db.add_history(
            "video", self._video_path or "",
            self.state["model_path"],
            self._total_count, self._cumulative, avg_conf
        )
        self.request_history_refresh.emit()
        self._set_status(
            f"Done  |  sampled detections {self._total_count}   |  classes {len(self._cumulative)} "
        )

    def _on_error(self, msg: str):
        self.btn_start.setEnabled(True)
        self.btn_open.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self._set_status(f"Failed: {msg}")

    def _export_frame(self):
        if not hasattr(self, '_last_frame') or self._last_frame is None:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save frame", "", "PNG (*.png);;JPEG (*.jpg)"
        )
        if path:
            cv2.imwrite(path, self._last_frame)
            self._set_status(f"Frame saved: {Path(path).name}")

    def _reset_stats(self):
        self._cumulative = {}
        self._total_count = 0
        self._conf_sum = 0.0
        self.mini_obj_v.setText("0")
        self.mini_cls_v.setText("0")
        self.mini_conf_v.setText("—")
        self.cur_cls_lbl.setText("—")
        self.cum_lbl.setText("—")
        self.video_progress.setValue(0)

    def _set_status(self, text: str):
        self.status_bar.setText(text)
