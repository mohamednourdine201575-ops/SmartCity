# Login and registration window

from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QStackedWidget, QButtonGroup,
    QGraphicsDropShadowEffect, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QLinearGradient, QColor, QPixmap

from utils.styles import LOGIN_STYLE

ICON_PATH = Path(__file__).resolve().parent / "assets" / "icon.png"


class LoginWindow(QWidget):
    login_accepted = pyqtSignal(str)    # Login succeeded: hand the username to whoever opened this window

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Smart City ITS · Sign in")
        self.setMinimumSize(470, 620)
        self.resize(470, 620)
        self.setStyleSheet(LOGIN_STYLE)
        self._build_ui()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0.0,  QColor("#080D1B"))
        gradient.setColorAt(0.55, QColor("#0A1122"))
        gradient.setColorAt(1.0,  QColor("#070A14"))
        painter.fillRect(self.rect(), gradient)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        bg = QWidget()
        bg.setObjectName("login_bg")
        bg_layout = QVBoxLayout(bg)
        bg_layout.setContentsMargins(0, 0, 0, 0)
        bg_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = self._build_card()
        bg_layout.addWidget(card)
        root.addWidget(bg)

    def _build_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("login_card")
        card.setMinimumWidth(400)
        card.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(48)
        shadow.setOffset(0, 10)
        shadow.setColor(QColor(34, 211, 238, 55))
        card.setGraphicsEffect(shadow)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(38, 34, 38, 34)
        layout.setSpacing(12)

        # Application icon plus title block
        icon_lbl = QLabel()
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("background: transparent; border: none;")
        if ICON_PATH.exists():
            pix = QPixmap(str(ICON_PATH)).scaled(
                64, 64,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            icon_lbl.setPixmap(pix)
        icon_lbl.setFixedHeight(64)

        title_lbl = QLabel("Smart City ITS")
        title_lbl.setObjectName("login_app_title")

        sub_lbl = QLabel("TRAFFIC SIGN RECOGNITION")
        sub_lbl.setObjectName("login_app_sub")

        layout.addWidget(icon_lbl)
        layout.addWidget(title_lbl)
        layout.addWidget(sub_lbl)

        # Login / register tab buttons
        tab_row = QHBoxLayout()
        tab_row.setSpacing(0)
        tab_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.btn_login_tab = QPushButton("SIGN IN")
        self.btn_login_tab.setObjectName("login_tab_btn")
        self.btn_login_tab.setCheckable(True)
        self.btn_login_tab.setChecked(True)

        self.btn_reg_tab = QPushButton("REGISTER")
        self.btn_reg_tab.setObjectName("login_tab_btn")
        self.btn_reg_tab.setCheckable(True)

        tab_group = QButtonGroup(self)
        tab_group.addButton(self.btn_login_tab, 0)
        tab_group.addButton(self.btn_reg_tab, 1)
        tab_group.setExclusive(True)

        tab_row.addWidget(self.btn_login_tab)
        tab_row.addWidget(self.btn_reg_tab)
        layout.addLayout(tab_row)

        # Stacked form pages
        self.form_stack = QStackedWidget()
        self.form_stack.addWidget(self._build_login_form())
        self.form_stack.addWidget(self._build_register_form())
        layout.addWidget(self.form_stack)

        # Hint showing the seeded account
        hint = QLabel("Default: admin / admin123")
        hint.setObjectName("default_hint")
        layout.addWidget(hint)

        self.btn_login_tab.clicked.connect(lambda: self.form_stack.setCurrentIndex(0))
        self.btn_reg_tab.clicked.connect(lambda: self.form_stack.setCurrentIndex(1))

        return card

    def _build_login_form(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.login_user = QLineEdit()
        self.login_user.setObjectName("login_input")
        self.login_user.setPlaceholderText("Username")

        self.login_pass = QLineEdit()
        self.login_pass.setObjectName("login_input")
        self.login_pass.setPlaceholderText("Password")
        self.login_pass.setEchoMode(QLineEdit.EchoMode.Password)

        self.login_msg = QLabel("")
        self.login_msg.setObjectName("login_error_msg")
        self.login_msg.setFixedHeight(18)

        btn = QPushButton("SIGN IN")
        btn.setObjectName("login_submit_btn")
        btn.clicked.connect(self._do_login)
        self.login_pass.returnPressed.connect(self._do_login)
        self.login_user.returnPressed.connect(self.login_pass.setFocus)

        layout.addWidget(self.login_user)
        layout.addWidget(self.login_pass)
        layout.addWidget(self.login_msg)
        layout.addWidget(btn)
        layout.addStretch()
        return widget

    def _build_register_form(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.reg_user = QLineEdit()
        self.reg_user.setObjectName("login_input")
        self.reg_user.setPlaceholderText("Username (min 2 chars)")

        self.reg_pass = QLineEdit()
        self.reg_pass.setObjectName("login_input")
        self.reg_pass.setPlaceholderText("Password (min 6 chars)")
        self.reg_pass.setEchoMode(QLineEdit.EchoMode.Password)

        self.reg_pass2 = QLineEdit()
        self.reg_pass2.setObjectName("login_input")
        self.reg_pass2.setPlaceholderText("Confirm password")
        self.reg_pass2.setEchoMode(QLineEdit.EchoMode.Password)

        self.reg_msg = QLabel("")
        self.reg_msg.setObjectName("login_error_msg")
        self.reg_msg.setFixedHeight(18)

        btn = QPushButton("REGISTER")
        btn.setObjectName("login_submit_btn")
        btn.clicked.connect(self._do_register)
        self.reg_pass2.returnPressed.connect(self._do_register)

        layout.addWidget(self.reg_user)
        layout.addWidget(self.reg_pass)
        layout.addWidget(self.reg_pass2)
        layout.addWidget(self.reg_msg)
        layout.addWidget(btn)
        layout.addStretch()
        return widget

    def _do_login(self):
        username = self.login_user.text().strip()
        password = self.login_pass.text()
        if not username or not password:
            self._set_login_msg("Enter username and password", error=True)
            return
        if self.db.check_user(username, password):
            self._set_login_msg("Signing in...", error=False)
            self.login_accepted.emit(username)
        else:
            self._set_login_msg("Wrong username or password", error=True)

    def _do_register(self):
        username = self.reg_user.text().strip()
        password = self.reg_pass.text()
        password2 = self.reg_pass2.text()
        if password != password2:
            self._set_reg_msg("Passwords do not match", error=True)
            return
        ok, msg = self.db.register_user(username, password)
        self._set_reg_msg(msg, error=not ok)
        if ok:
            self.reg_user.clear()
            self.reg_pass.clear()
            self.reg_pass2.clear()

    def _set_login_msg(self, text: str, error: bool):
        obj = "login_error_msg" if error else "login_success_msg"
        self.login_msg.setObjectName(obj)
        self.login_msg.setStyleSheet(
            f"color: {'#F87171' if error else '#6EE7B7'};"
            ' font-family: "Segoe UI"; font-size: 12px;'
            " background: transparent; border: none;"
            " qproperty-alignment: AlignCenter;"
        )
        self.login_msg.setText(text)

    def _set_reg_msg(self, text: str, error: bool):
        self.reg_msg.setStyleSheet(
            f"color: {'#F87171' if error else '#6EE7B7'};"
            ' font-family: "Segoe UI"; font-size: 12px;'
            " background: transparent; border: none;"
            " qproperty-alignment: AlignCenter;"
        )
        self.reg_msg.setText(text)
