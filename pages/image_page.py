# Image detection page

import os
import csv
from pathlib import Path

import cv2
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QSplitter, QTabWidget, QTableWidget,
    QTableWidgetItem, QScrollArea, QFileDialog, QHeaderView,
    QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap

import matplotlib
matplotlib.use("QtAgg")
matplotlib.rcParams['font.sans-serif'] = [
    'Segoe UI', 'Arial', 'Verdana', 'Tahoma', 'DejaVu Sans'
]
matplotlib.rcParams['axes.unicode_minus'] = False
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from utils.detector import ImageDetectThread, DetectionResult
from utils.helpers import numpy_to_pixmap, fit_pixmap, make_stat_card


class ImagePage(QWidget):
    request_history_refresh = pyqtSignal()

    def __init__(self, db, state: dict):
        super().__init__()
        self.db = db
        self.state = state
        self._current_image_path = None
        self._current_det = None
        self._detect_thread = None
        self._build_ui()

        # ── UI construction ─────────────────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        layout.addWidget(self._build_toolbar())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._build_preview_card())
        splitter.addWidget(self._build_result_card())
        splitter.setSizes([520, 580])
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter, 1)

        layout.addWidget(self._build_bottom())

    def _build_toolbar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("card")
        bar.setFixedHeight(64)
        row = QHBoxLayout(bar)
        row.setContentsMargins(16, 8, 16, 8)
        row.setSpacing(10)

        self.btn_open = QPushButton("📂  Open")
        self.btn_open.setObjectName("primary_btn")
        self.btn_open.clicked.connect(self._open_image)

        self.btn_detect = QPushButton("🔍  Detect")
        self.btn_detect.setObjectName("success_btn")
        self.btn_detect.setEnabled(False)
        self.btn_detect.clicked.connect(self._start_detect)

        self.btn_export_img = QPushButton("🖼️  Export")
        self.btn_export_img.setObjectName("secondary_btn")
        self.btn_export_img.setEnabled(False)
        self.btn_export_img.clicked.connect(self._export_image)

        self.btn_export_csv = QPushButton("📊  CSV")
        self.btn_export_csv.setObjectName("secondary_btn")
        self.btn_export_csv.setEnabled(False)
        self.btn_export_csv.clicked.connect(self._export_csv)

        self.btn_clear = QPushButton("🗑️  Clear")
        self.btn_clear.setObjectName("danger_btn")
        self.btn_clear.clicked.connect(self._clear)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedWidth(140)
        self.progress_bar.setFixedHeight(14)
        self.progress_bar.setVisible(False)

        for btn in (self.btn_open, self.btn_detect, self.btn_export_img,
                    self.btn_export_csv, self.btn_clear):
            row.addWidget(btn)
        row.addStretch()
        row.addWidget(self.progress_bar)
        return bar

    def _build_preview_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 10)
        layout.setSpacing(0)

        title = QLabel("IMAGE PREVIEW")
        title.setObjectName("card_title")
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        scroll.setStyleSheet("background: transparent; border: none;")

        self.img_label = QLabel()
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_label.setMinimumSize(300, 260)
        self.img_label.setText("Drop an image here\nor click Open")
        self.img_label.setStyleSheet(
            "color: rgba(148,163,184,0.7); font-size: 14px;"
            " background: rgba(15,23,42,0.8);"
            " border: 2px dashed rgba(34,211,238,0.38);"
            " border-radius: 8px; padding: 20px;"
        )
        scroll.setWidget(self.img_label)
        layout.addWidget(scroll, 1)

        # Image information
        self.img_info = QLabel("—")
        self.img_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_info.setStyleSheet(
            "color: rgba(148,163,184,0.8); font-size: 12px;"
            " padding: 4px; background: transparent;"
        )
        layout.addWidget(self.img_info)

        self.setAcceptDrops(True)
        return card

    def _build_result_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("RESULTS")
        title.setObjectName("card_title")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.addTab(self._build_summary_tab(), "Summary")
        tabs.addTab(self._build_detail_tab(), "Details")
        tabs.addTab(self._build_chart_tab(), "Confidence")
        layout.addWidget(tabs, 1)
        return card

    def _build_summary_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Four stat cards
        cards_row = QHBoxLayout()
        cards_row.setSpacing(8)

        self.stat_total_w, self.stat_total_v    = make_stat_card("0", "Objects",   "#38BDF8")
        self.stat_class_w, self.stat_class_v    = make_stat_card("0", "Classes",     "#A78BFA")
        self.stat_avgconf_w, self.stat_avgconf_v = make_stat_card("0%", "Avg conf", "#22D3EE")
        self.stat_maxconf_w, self.stat_maxconf_v = make_stat_card("0%", "Max conf", "#F87171")

        for w in (self.stat_total_w, self.stat_class_w,
                  self.stat_avgconf_w, self.stat_maxconf_w):
            cards_row.addWidget(w)
        layout.addLayout(cards_row)

        # Class distribution table
        cat_lbl = QLabel("Classes")
        cat_lbl.setStyleSheet(
            "font-family: Segoe UI; font-size: 13px; font-weight: bold;"
            " color: #7DD3FC; padding: 4px 0;"
        )
        layout.addWidget(cat_lbl)

        self.cat_table = QTableWidget(0, 3)
        self.cat_table.setHorizontalHeaderLabels(["Class", "Count", "Share"])
        self.cat_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cat_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.cat_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.cat_table.verticalHeader().setVisible(False)
        self.cat_table.setAlternatingRowColors(True)
        self.cat_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.cat_table, 1)
        return widget

    def _build_detail_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(6, 6, 6, 6)

        cols = ["No.", "Class", "Conf.", "X1", "Y1", "X2", "Y2", "Area"]
        self.detail_table = QTableWidget(0, len(cols))
        self.detail_table.setHorizontalHeaderLabels(cols)
        self.detail_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.detail_table.verticalHeader().setVisible(False)
        self.detail_table.setAlternatingRowColors(True)
        self.detail_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.detail_table)
        return widget

    def _build_chart_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(6, 6, 6, 6)

        self.conf_fig = Figure(figsize=(4, 3), facecolor=(0.059, 0.090, 0.165))
        self.conf_canvas = FigureCanvas(self.conf_fig)
        self.conf_canvas.setStyleSheet("background: transparent;")
        self._draw_empty_chart()
        layout.addWidget(self.conf_canvas)
        return widget

    def _build_bottom(self) -> QWidget:
        bottom = QWidget()
        bottom.setMaximumHeight(56)
        layout = QVBoxLayout(bottom)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        self.status_bar = QLabel("Open an image to start")
        self.status_bar.setObjectName("status_bar")
        self.status_bar.setFixedHeight(28)

        self.success_banner = QLabel("")
        self.success_banner.setObjectName("success_banner")
        self.success_banner.setFixedHeight(28)
        self.success_banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.success_banner.setVisible(False)

        layout.addWidget(self.status_bar)
        layout.addWidget(self.success_banner)
        return bottom

        # ── Drag and drop ───────────────────────────────────────────────────────

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls and urls[0].toLocalFile().lower().endswith(
                    ('.png', '.jpg', '.jpeg', '.bmp', '.webp')):
                event.acceptProposedAction()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            self._load_image(path)

        # ── Core logic ──────────────────────────────────────────────────────────

    def _open_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.webp)"
        )
        if path:
            self._load_image(path)

    def _load_image(self, path: str):
        self._current_image_path = path
        self._current_det = None
        pixmap = QPixmap(path)
        if pixmap.isNull():
            self._set_status("Cannot load this image")
            return
        self._show_pixmap(pixmap)
        finfo = Path(path)
        size_kb = finfo.stat().st_size / 1024
        w, h = pixmap.width(), pixmap.height()
        self.img_info.setText(
            f"File: {finfo.name}  |  {w} × {h}  |  {size_kb:.1f} KB"
        )
        self.btn_detect.setEnabled(True)
        self.btn_export_img.setEnabled(False)
        self.btn_export_csv.setEnabled(False)
        self.success_banner.setVisible(False)
        self._set_status(f"Loaded: {finfo.name}, click Detect")
        self._reset_results()

    def _show_pixmap(self, pixmap: QPixmap):
        self.img_label.setPixmap(
            pixmap.scaled(
                self.img_label.size().expandedTo(QSize(400, 300)),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def _start_detect(self):
        if not self._current_image_path:
            return
        self.btn_detect.setEnabled(False)
        self.btn_open.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self._set_status("Detecting...")
        self.success_banner.setVisible(False)

        self._detect_thread = ImageDetectThread(
            self._current_image_path,
            self.state["model_path"]
        )
        self._detect_thread.progress.connect(self.progress_bar.setValue)
        self._detect_thread.finished.connect(self._on_detect_finished)
        self._detect_thread.error.connect(self._on_detect_error)
        self._detect_thread.start()

    def _on_detect_finished(self, det: DetectionResult):
        self._current_det = det
        self.progress_bar.setVisible(False)
        self.btn_detect.setEnabled(True)
        self.btn_open.setEnabled(True)

        if det.image is not None:
            pixmap = numpy_to_pixmap(det.image)
            self._show_pixmap(pixmap)

        self._update_results(det)

        # Persist to history
        cats = {}
        for b in det.boxes:
            cats[b['label']] = cats.get(b['label'], 0) + 1
        avg_conf = (sum(b['conf'] for b in det.boxes) / len(det.boxes)
                    if det.boxes else 0.0)
        self.db.add_history(
            "image", self._current_image_path or "",
            self.state["model_path"],
            len(det.boxes), cats, avg_conf
        )
        self.request_history_refresh.emit()

        n = len(det.boxes)
        self._set_status(f"Done  |  objects {n} ")
        self.success_banner.setText(
            f"✓  Done  |  signs {n}   |  classes "
            f" {len(cats)}   |  avg {avg_conf:.1%}"
        )
        self.success_banner.setVisible(True)
        self.btn_export_img.setEnabled(True)
        self.btn_export_csv.setEnabled(bool(det.boxes))

    def _on_detect_error(self, msg: str):
        self.progress_bar.setVisible(False)
        self.btn_detect.setEnabled(True)
        self.btn_open.setEnabled(True)
        self._set_status(f"Failed: {msg}")

    def _update_results(self, det: DetectionResult):
        boxes = det.boxes
        n = len(boxes)
        cats = {}
        confs = []
        for b in boxes:
            cats[b['label']] = cats.get(b['label'], 0) + 1
            confs.append(b['conf'])

        avg_conf = sum(confs) / n if n else 0.0
        max_conf = max(confs) if confs else 0.0

        self.stat_total_v.setText(str(n))
        self.stat_class_v.setText(str(len(cats)))
        self.stat_avgconf_v.setText(f"{avg_conf:.1%}")
        self.stat_maxconf_v.setText(f"{max_conf:.1%}")

        # Class distribution table
        self.cat_table.setRowCount(0)
        for label, count in sorted(cats.items(), key=lambda x: -x[1]):
            row = self.cat_table.rowCount()
            self.cat_table.insertRow(row)
            self.cat_table.setItem(row, 0, QTableWidgetItem(label))
            self.cat_table.setItem(row, 1, QTableWidgetItem(str(count)))
            pct = f"{count / n:.1%}" if n else "0%"
            self.cat_table.setItem(row, 2, QTableWidgetItem(pct))

        # Detail table
        self.detail_table.setRowCount(0)
        for i, b in enumerate(boxes):
            row = self.detail_table.rowCount()
            self.detail_table.insertRow(row)
            area = (b['x2'] - b['x1']) * (b['y2'] - b['y1'])
            for col, val in enumerate([
                str(i + 1), b['label'], f"{b['conf']:.3f}",
                str(b['x1']), str(b['y1']), str(b['x2']), str(b['y2']),
                str(area)
            ]):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.detail_table.setItem(row, col, item)

        # Confidence histogram
        self._draw_conf_chart(confs)

    def _draw_conf_chart(self, confs: list):
        self.conf_fig.clear()
        ax = self.conf_fig.add_subplot(111)
        ax.set_facecolor((0.059, 0.090, 0.161))
        if confs:
            ax.hist(confs, bins=10, range=(0, 1),
                    color=(0.133, 0.827, 0.933, 0.75),
                    edgecolor=(0.400, 0.900, 0.960, 1.0))
        ax.set_xlabel("Conf.", color=(0.580, 0.639, 0.722), fontsize=9)
        ax.set_ylabel("Count", color=(0.580, 0.639, 0.722), fontsize=9)
        ax.set_title("Confidence", color=(0.945, 0.961, 0.976), fontsize=10)
        ax.tick_params(colors=(0.580, 0.639, 0.722), labelsize=8)
        for spine in ax.spines.values():
            spine.set_edgecolor((0.133, 0.827, 0.933, 0.18))
        ax.grid(axis='y', color=(0.133, 0.827, 0.933, 0.14), linewidth=0.5)
        self.conf_fig.tight_layout(pad=1.0)
        self.conf_canvas.draw()

    def _draw_empty_chart(self):
        self.conf_fig.clear()
        ax = self.conf_fig.add_subplot(111)
        ax.set_facecolor((0.059, 0.090, 0.161))
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes,
                ha='center', va='center',
                color=(0.580, 0.639, 0.722), fontsize=11)
        ax.tick_params(colors=(0.580, 0.639, 0.722))
        for spine in ax.spines.values():
            spine.set_edgecolor((0.133, 0.827, 0.933, 0.18))
        self.conf_fig.tight_layout(pad=1.0)
        self.conf_canvas.draw()

    def _reset_results(self):
        self.stat_total_v.setText("0")
        self.stat_class_v.setText("0")
        self.stat_avgconf_v.setText("0%")
        self.stat_maxconf_v.setText("0%")
        self.cat_table.setRowCount(0)
        self.detail_table.setRowCount(0)
        self._draw_empty_chart()

    def _export_image(self):
        if self._current_det is None or self._current_det.image is None:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save result image", "", "PNG (*.png);;JPEG (*.jpg)"
        )
        if path:
            cv2.imwrite(path, self._current_det.image)
            self._set_status(f"Image saved: {Path(path).name}")

    def _export_csv(self):
        if not self._current_det or not self._current_det.boxes:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save result CSV", "", "CSV (*.csv)"
        )
        if path:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["No.", "Class", "Conf.", "X1", "Y1", "X2", "Y2", "Area"])
                for i, b in enumerate(self._current_det.boxes):
                    area = (b['x2'] - b['x1']) * (b['y2'] - b['y1'])
                    writer.writerow([
                        i + 1, b['label'], f"{b['conf']:.4f}",
                        b['x1'], b['y1'], b['x2'], b['y2'], area
                    ])
            self._set_status(f"CSV saved: {Path(path).name}")

    def _clear(self):
        self._current_image_path = None
        self._current_det = None
        self.img_label.clear()
        self.img_label.setText("Drop an image here\nor click Open")
        self.img_info.setText("—")
        self.btn_detect.setEnabled(False)
        self.btn_export_img.setEnabled(False)
        self.btn_export_csv.setEnabled(False)
        self.success_banner.setVisible(False)
        self._reset_results()
        self._set_status("Cleared. Open an image again.")

    def _set_status(self, text: str):
        self.status_bar.setText(text)
