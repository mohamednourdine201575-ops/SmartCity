# Main window - sidebar navigation plus page stack

from pathlib import Path

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QSplitter, QStackedWidget,
    QButtonGroup, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QLinearGradient, QColor, QPixmap

from utils.styles import MAIN_STYLE
from pages.image_page import ImagePage
from pages.video_page import VideoPage
from pages.camera_page import CameraPage
from pages.history_page import HistoryPage
from pages.model_page import ModelPage
from pages.metrics_page import MetricsPage

DEFAULT_MODEL = "runs/train/tt100k_yolov8/weights/best.pt"
ICON_PATH = Path(__file__).resolve().parent / "assets" / "icon.png"

NAV_ITEMS = [
    ("image",   "🖼️",  "Image",   "Detect a single image"),
    ("video",   "🎬",  "Video",   "Frame-by-frame detection"),
    ("camera",  "📷",  "Camera", "Live camera detection"),
    ("history", "📋",  "History",   "Past detection records"),
    ("model",   "⚙️",  "Model",   "Weights and parameters"),
    ("metrics", "📊",  "Metrics",   "Training metrics"),
]


class MainWindow(QMainWindow):
    logout_signal = pyqtSignal()

    def __init__(self, db, username: str):
        super().__init__()
        self.db = db
        self.username = username
        self.state = {
            "model_path": DEFAULT_MODEL,
            "conf": 0.25,
            "iou": 0.45,
            "max_det": 300,
        }
        self.setWindowTitle("Smart City ITS")
        self.setMinimumSize(1200, 750)
        self.resize(1400, 860)
        self.setStyleSheet(MAIN_STYLE)
        self._build_ui()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        gradient = QLinearGradient(0, 0, self.width() * 0.3, self.height())
        gradient.setColorAt(0.0,  QColor("#070B18"))
        gradient.setColorAt(0.45, QColor("#0A1122"))
        gradient.setColorAt(1.0,  QColor("#0C1526"))
        painter.fillRect(self.rect(), gradient)

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("main_widget")
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        sidebar = self._build_sidebar()
        splitter.addWidget(sidebar)

        content_area = self._build_content_area()
        splitter.addWidget(content_area)

        splitter.setSizes([200, 1200])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        main_layout.addWidget(splitter)

        # Select the first navigation entry by default
        self.nav_btns["image"].setChecked(True)
        self._switch_page("image")

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setMinimumWidth(160)
        sidebar.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(0)

        # Logo block
        logo_area = QWidget()
        logo_layout = QVBoxLayout(logo_area)
        logo_layout.setContentsMargins(12, 4, 12, 14)
        logo_layout.setSpacing(6)

        icon_lbl = QLabel()
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("background: transparent; border: none;")
        if ICON_PATH.exists():
            pix = QPixmap(str(ICON_PATH)).scaled(
                46, 46,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            icon_lbl.setPixmap(pix)
        icon_lbl.setFixedHeight(46)

        title_lbl = QLabel("Smart City\nITS")
        title_lbl.setObjectName("sidebar_logo_title")

        sub_lbl = QLabel("TRAFFIC SIGN RECOGNITION")
        sub_lbl.setObjectName("sidebar_logo_sub")
        sub_lbl.setWordWrap(True)

        logo_layout.addWidget(icon_lbl)
        logo_layout.addWidget(title_lbl)
        logo_layout.addWidget(sub_lbl)
        layout.addWidget(logo_area)

        # Divider
        divider = QFrame()
        divider.setObjectName("sidebar_divider")
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        layout.addSpacing(6)

        # Navigation buttons
        self.nav_btns = {}
        btn_group = QButtonGroup(self)
        btn_group.setExclusive(True)

        for key, icon, text, _ in NAV_ITEMS:
            btn = QPushButton(f"{icon}  {text}")
            btn.setObjectName("nav_btn")
            btn.setCheckable(True)
            btn.setMinimumHeight(44)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn_group.addButton(btn)
            layout.addWidget(btn)
            self.nav_btns[key] = btn
            btn.clicked.connect(lambda checked, k=key: self._switch_page(k))

        layout.addStretch()

        # Divider
        divider2 = QFrame()
        divider2.setObjectName("sidebar_divider")
        divider2.setFrameShape(QFrame.Shape.HLine)
        divider2.setFixedHeight(1)
        layout.addWidget(divider2)

        # User block
        user_area = QWidget()
        user_area.setObjectName("sidebar_user_area")
        user_layout = QVBoxLayout(user_area)
        user_layout.setContentsMargins(14, 8, 14, 0)
        user_layout.setSpacing(2)

        uname = QLabel(f"👤  {self.username}")
        uname.setObjectName("sidebar_username")

        role = QLabel("Standard user")
        role.setObjectName("sidebar_user_role")

        logout_btn = QPushButton("Sign out")
        logout_btn.setObjectName("logout_btn")
        logout_btn.clicked.connect(self._on_logout)

        user_layout.addWidget(uname)
        user_layout.addWidget(role)
        layout.addWidget(user_area)
        layout.addWidget(logout_btn)
        layout.addSpacing(8)

        return sidebar

    def _build_content_area(self) -> QWidget:
        content = QWidget()
        content.setObjectName("content_area")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Page header
        self.page_header = QWidget()
        self.page_header.setObjectName("page_header")
        header_layout = QVBoxLayout(self.page_header)
        header_layout.setContentsMargins(16, 12, 16, 12)
        header_layout.setSpacing(4)

        self.header_title = QLabel()
        self.header_title.setObjectName("page_title")

        self.header_subtitle = QLabel()
        self.header_subtitle.setObjectName("page_subtitle")

        header_layout.addWidget(self.header_title)
        header_layout.addWidget(self.header_subtitle)
        layout.addWidget(self.page_header)

        # Page stack
        self.stack = QStackedWidget()
        self._pages = {}
        self._init_pages()
        layout.addWidget(self.stack)

        return content

    def _init_pages(self):
        self.image_page = ImagePage(self.db, self.state)
        self.video_page = VideoPage(self.db, self.state)
        self.camera_page = CameraPage(self.db, self.state)
        self.history_page = HistoryPage(self.db)
        self.model_page = ModelPage(self.state)
        self.metrics_page = MetricsPage()

        page_map = {
            "image":   self.image_page,
            "video":   self.video_page,
            "camera":  self.camera_page,
            "history": self.history_page,
            "model":   self.model_page,
            "metrics": self.metrics_page,
        }
        for key, page in page_map.items():
            self.stack.addWidget(page)
            self._pages[key] = page

        # Refresh the history page after a detection page saves a record
        for page in (self.image_page, self.video_page, self.camera_page):
            if hasattr(page, "request_history_refresh"):
                page.request_history_refresh.connect(self.history_page.refresh_data)

        # Parameter updates coming from the model page
        self.model_page.model_changed.connect(self._on_model_changed)

    def _switch_page(self, key: str):
        page = self._pages.get(key)
        if page:
            self.stack.setCurrentWidget(page)
        for item_key, icon, text, subtitle in NAV_ITEMS:
            if item_key == key:
                self.header_title.setText(text)
                self.header_subtitle.setText(subtitle)
                break

    def _on_model_changed(self, new_path: str):
        self.state["model_path"] = new_path

    def _on_logout(self):
        self.close()
        self.logout_signal.emit()
