# Model page

from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QProgressBar, QTextEdit, QFileDialog,
    QDoubleSpinBox, QSpinBox, QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread

from utils.detector import ModelManager

DEFAULT_MODEL = "runs/train/tt100k_yolov8/weights/best.pt"

CLASS_NAMES = [
    "pl80", "p6", "p5", "pm55", "pl60", "ip", "p11", "i2r", "p23", "pg",
    "il80", "ph4", "i4", "pl70", "pne", "ph4.5", "p12", "p3", "pl5", "w13",
    "i4l", "pl30", "p10", "pn", "w55", "p26", "p13", "pr40", "pl20", "pm30",
    "pl40", "i2", "pl120", "w32", "ph5", "il60", "w57", "pl100", "w59",
    "il100", "p19", "pm20", "i5", "p27", "pl50"
]


class ValidateThread(QThread):
    """Validate and load the model asynchronously."""
    success = pyqtSignal(str)
    failed = pyqtSignal(str)
    progress = pyqtSignal(int)

    def __init__(self, model_path: str):
        super().__init__()
        self.model_path = model_path

    def run(self):
        try:
            self.progress.emit(30)
            ModelManager.load(self.model_path)
            self.progress.emit(100)
            self.success.emit(self.model_path)
        except Exception as e:
            self.failed.emit(str(e))


class ModelPage(QWidget):
    model_changed = pyqtSignal(str)

    def __init__(self, state: dict):
        super().__init__()
        self.state = state
        self._validate_thread = None
        self._build_ui()
        self._check_file()

        # ── UI construction ─────────────────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(12)

        # Status bar
        self.status_bar = QLabel("Model ready")
        self.status_bar.setObjectName("status_bar")
        self.status_bar.setFixedHeight(28)
        layout.addWidget(self.status_bar)

        layout.addWidget(self._build_model_card())
        layout.addWidget(self._build_params_card())
        layout.addWidget(self._build_info_card(), 1)

    def _build_model_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        v = QVBoxLayout(card)
        v.setContentsMargins(0, 0, 0, 14)
        v.setSpacing(10)

        title = QLabel("MODEL FILE")
        title.setObjectName("card_title")
        v.addWidget(title)

        inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        inner_l = QVBoxLayout(inner)
        inner_l.setContentsMargins(16, 4, 16, 0)
        inner_l.setSpacing(10)

        # Path row
        path_row = QHBoxLayout()
        path_row.setSpacing(8)
        self.path_edit = QLineEdit(self.state.get("model_path", DEFAULT_MODEL))
        self.path_edit.setReadOnly(True)
        self.path_edit.setPlaceholderText("Weights path (.pt)")
        browse_btn = QPushButton("Browse")
        browse_btn.setObjectName("secondary_btn")
        browse_btn.setFixedWidth(70)
        browse_btn.clicked.connect(self._browse_model)
        path_row.addWidget(self.path_edit, 1)
        path_row.addWidget(browse_btn)
        inner_l.addLayout(path_row)

        # Status label
        self.file_status = QLabel("⚪  Not validated")
        self.file_status.setStyleSheet(
            "color: rgba(148,163,184,0.9); font-size: 13px; background: transparent;"
        )
        inner_l.addWidget(self.file_status)

        # Validate button and progress bar
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)
        self.validate_btn = QPushButton("✅  Validate")
        self.validate_btn.setObjectName("primary_btn")
        self.validate_btn.clicked.connect(self._validate_model)
        self.validate_progress = QProgressBar()
        self.validate_progress.setFixedHeight(12)
        self.validate_progress.setVisible(False)
        btn_row.addWidget(self.validate_btn)
        btn_row.addWidget(self.validate_progress)
        btn_row.addStretch()
        inner_l.addLayout(btn_row)

        # Default hint
        hint = QLabel(f"Default: {DEFAULT_MODEL}")
        hint.setStyleSheet(
            "color: rgba(148,163,184,0.7); font-size: 12px; background: transparent;"
        )
        inner_l.addWidget(hint)

        v.addWidget(inner)
        return card

    def _build_params_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        v = QVBoxLayout(card)
        v.setContentsMargins(0, 0, 0, 14)
        v.setSpacing(10)

        title = QLabel("PARAMETERS")
        title.setObjectName("card_title")
        v.addWidget(title)

        inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        inner_l = QVBoxLayout(inner)
        inner_l.setContentsMargins(16, 4, 16, 0)
        inner_l.setSpacing(10)

        grid = QGridLayout()
        grid.setSpacing(10)

        # Confidence threshold
        grid.addWidget(self._param_lbl("Confidence (conf):"), 0, 0)
        self.conf_spin = QDoubleSpinBox()
        self.conf_spin.setRange(0.01, 0.99)
        self.conf_spin.setSingleStep(0.05)
        self.conf_spin.setDecimals(2)
        self.conf_spin.setValue(self.state.get("conf", 0.25))
        self.conf_spin.setFixedWidth(100)
        grid.addWidget(self.conf_spin, 0, 1)

        # IoU
        grid.addWidget(self._param_lbl("IoU:"), 1, 0)
        self.iou_spin = QDoubleSpinBox()
        self.iou_spin.setRange(0.01, 0.99)
        self.iou_spin.setSingleStep(0.05)
        self.iou_spin.setDecimals(2)
        self.iou_spin.setValue(self.state.get("iou", 0.45))
        self.iou_spin.setFixedWidth(100)
        grid.addWidget(self.iou_spin, 1, 1)

        # Max detections
        grid.addWidget(self._param_lbl("Max detections:"), 2, 0)
        self.maxdet_spin = QSpinBox()
        self.maxdet_spin.setRange(1, 1000)
        self.maxdet_spin.setValue(self.state.get("max_det", 300))
        self.maxdet_spin.setFixedWidth(100)
        grid.addWidget(self.maxdet_spin, 2, 1)

        grid.setColumnStretch(2, 1)
        inner_l.addLayout(grid)

        # Parameter notes
        hint = QLabel(
            "Confidence: higher = fewer weak boxes.\n"
            "IoU: lower = more boxes merged.\n"
            "Max detections: objects kept per frame."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet(
            "color: rgba(148,163,184,0.8); font-size: 12px; background: transparent;"
        )
        inner_l.addWidget(hint)

        save_btn = QPushButton("💾  Save")
        save_btn.setObjectName("primary_btn")
        save_btn.setFixedWidth(120)
        save_btn.clicked.connect(self._save_params)
        inner_l.addWidget(save_btn)

        v.addWidget(inner)
        return card

    def _build_info_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        v = QVBoxLayout(card)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        title = QLabel("MODEL INFO")
        title.setObjectName("card_title")
        v.addWidget(title)

        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setPlainText(self._get_model_info())
        v.addWidget(self.info_text, 1)
        return card

    @staticmethod
    def _param_lbl(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(
            "font-size: 13px; color: #E2E8F0; background: transparent;"
        )
        return lbl

        # ── Core logic ──────────────────────────────────────────────────────────

    def _check_file(self):
        path = self.path_edit.text()
        if Path(path).exists():
            self.file_status.setText("✅  File found, validate to load")
            self.file_status.setStyleSheet(
                "color: #22D3EE; font-size: 13px; background: transparent;"
            )
        else:
            self.file_status.setText("⚠️  File not found, pick again")
            self.file_status.setStyleSheet(
                "color: #F87171; font-size: 13px; background: transparent;"
            )

    def _browse_model(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select weights", "", "PyTorch (*.pt *.pth)"
        )
        if path:
            self.path_edit.setText(path)
            self._check_file()

    def _validate_model(self):
        path = self.path_edit.text().strip()
        if not path:
            self._set_status("Enter a path first")
            return
        if not Path(path).exists():
            self._set_status("⚠️  File not found")
            return
        self.validate_btn.setEnabled(False)
        self.validate_progress.setVisible(True)
        self.validate_progress.setValue(0)
        self._set_status("Loading...")

        self._validate_thread = ValidateThread(path)
        self._validate_thread.progress.connect(self.validate_progress.setValue)
        self._validate_thread.success.connect(self._on_validate_ok)
        self._validate_thread.failed.connect(self._on_validate_fail)
        self._validate_thread.start()

    def _on_validate_ok(self, path: str):
        self.validate_btn.setEnabled(True)
        self.validate_progress.setVisible(False)
        self.state["model_path"] = path
        self.file_status.setText("✅  Model loaded")
        self.file_status.setStyleSheet(
            "color: #22D3EE; font-size: 13px; background: transparent;"
        )
        self._set_status(f"Loaded: {Path(path).name}")
        self.model_changed.emit(path)
        self.info_text.setPlainText(self._get_model_info())

    def _on_validate_fail(self, msg: str):
        self.validate_btn.setEnabled(True)
        self.validate_progress.setVisible(False)
        self.file_status.setText(f"❌  Failed: {msg[:60]}")
        self.file_status.setStyleSheet(
            "color: #F87171; font-size: 13px; background: transparent;"
        )
        self._set_status(f"Load failed: {msg}")

    def _save_params(self):
        self.state["conf"] = self.conf_spin.value()
        self.state["iou"] = self.iou_spin.value()
        self.state["max_det"] = self.maxdet_spin.value()
        ModelManager.set_params(
            self.state["conf"], self.state["iou"], self.state["max_det"]
        )
        self._set_status(
            f"Saved  |  conf={self.state['conf']:.2f}  "
            f"iou={self.state['iou']:.2f}  max_det={self.state['max_det']}"
        )

    def _get_model_info(self) -> str:
        path = self.state.get("model_path", DEFAULT_MODEL)
        file_size = "—"
        p = Path(path)
        if p.exists():
            file_size = f"{p.stat().st_size / 1024 / 1024:.2f} MB"
        return (
            f"Arch: YOLOv8n (nano)\n"
            f"Dataset: TT100K\n"
            f"Classes: {len(CLASS_NAMES)}\n"
            f"Input: 640 x 640\n"
            f"File: {path}\n"
            f"Size: {file_size}\n\n"
            f"Class codes ({len(CLASS_NAMES)}):\n"
            + ", ".join(CLASS_NAMES) + "\n\n"
            f"\nNotes:\n"
            f"  pl   speed limit (pl60 = 60 km/h)\n"
            f"  p    prohibition\n"
            f"  i    mandatory\n"
            f"  w    warning\n"
            f"  pm   end of speed limit\n"
            f"  il   minimum speed\n"
            f"  ph   height limit"
        )

    def _set_status(self, text: str):
        self.status_bar.setText(text)
