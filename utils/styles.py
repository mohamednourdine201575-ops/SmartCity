# QSS stylesheet module
# Dark tech theme: ink-blue base, cyan/violet accents, glass cards, sans-serif type

from pathlib import Path

# Arrows are real PNG files: Qt6 no longer renders triangles from borders
_ASSETS = Path(__file__).resolve().parent.parent / "assets"
_ARROW_DOWN = f"url({_ASSETS.as_posix()}/arrow_down.png)"
_ARROW_UP = f"url({_ASSETS.as_posix()}/arrow_up.png)"

MAIN_STYLE = """
QMainWindow, QWidget#main_widget {
    background: qlineargradient(x1:0, y1:0, x2:0.3, y2:1,
        stop:0 #070B18, stop:0.45 #0A1122, stop:1 #0C1526);
    color: #F1F5F9;
    font-family: "Segoe UI";
    font-size: 13px;
}

/* Sidebar */
#sidebar {
    background: rgba(255, 255, 255, 0.022);
    min-width: 170px;
    border-right: 1px solid rgba(255, 255, 255, 0.07);
}
#sidebar_logo_title {
    font-family: "Segoe UI";
    font-size: 17px;
    font-weight: 600;
    color: #F1F5F9;
    qproperty-alignment: AlignCenter;
    background: transparent;
    border: none;
}
#sidebar_logo_sub {
    font-family: "Segoe UI";
    font-size: 9px;
    color: rgba(148, 163, 184, 0.62);
    qproperty-alignment: AlignCenter;
    background: transparent;
    border: none;
}
#sidebar_divider {
    background: rgba(255, 255, 255, 0.07);
    max-height: 1px;
    border: none;
}
#nav_btn {
    font-family: "Segoe UI";
    font-size: 13px;
    color: rgba(203, 213, 225, 0.78);
    background: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 9px 10px;
    text-align: center;
}
#nav_btn:hover {
    background: rgba(255, 255, 255, 0.055);
    color: #F1F5F9;
}
#nav_btn:checked {
    background: rgba(34, 211, 238, 0.13);
    border: 1px solid rgba(34, 211, 238, 0.34);
    color: #22D3EE;
    font-weight: 600;
}
#sidebar_user_area {
    border-top: 1px solid rgba(255, 255, 255, 0.07);
    background: transparent;
}
#sidebar_username {
    font-family: "Segoe UI";
    font-size: 12px;
    color: #E2E8F0;
    font-weight: 600;
    background: transparent;
    border: none;
}
#sidebar_user_role {
    font-family: "Segoe UI";
    font-size: 10px;
    color: rgba(148, 163, 184, 0.62);
    background: transparent;
    border: none;
}
#logout_btn {
    font-family: "Segoe UI";
    font-size: 12px;
    color: #F87171;
    background: rgba(248, 113, 113, 0.1);
    border: 1px solid rgba(248, 113, 113, 0.26);
    border-radius: 8px;
    padding: 6px 14px;
}
#logout_btn:hover {
    background: rgba(248, 113, 113, 0.2);
    border-color: rgba(248, 113, 113, 0.5);
    color: #FECACA;
}

/* Content area */
#content_area {
    background: transparent;
}
#page_header {
    background: rgba(255, 255, 255, 0.018);
    border-bottom: 1px solid rgba(255, 255, 255, 0.07);
    padding: 10px 18px;
    min-height: 60px;
    max-height: 70px;
}
#page_title {
    font-family: "Segoe UI";
    font-size: 19px;
    font-weight: 600;
    color: #F1F5F9;
    background: transparent;
    border: none;
}
#page_subtitle {
    font-family: "Segoe UI";
    font-size: 11px;
    color: rgba(148, 163, 184, 0.75);
    background: transparent;
    border: none;
}

/* Cards */
#card {
    background: rgba(255, 255, 255, 0.032);
    border: 1px solid rgba(255, 255, 255, 0.075);
    border-radius: 16px;
}
#card_title {
    font-family: "Segoe UI";
    font-size: 13px;
    font-weight: 600;
    color: #E2E8F0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    padding: 8px 12px 6px 12px;
    background: transparent;
}

/* Buttons */
#primary_btn {
    font-family: "Segoe UI";
    font-size: 13px;
    font-weight: 600;
    color: #FFFFFF;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0EA5E9, stop:1 #4F46E5);
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    min-width: 84px;
}
#primary_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #38BDF8, stop:1 #6366F1);
}
#primary_btn:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0284C7, stop:1 #4338CA);
}
#primary_btn:disabled {
    background: rgba(255, 255, 255, 0.05);
    color: rgba(226, 232, 240, 0.46);
}
#success_btn {
    font-family: "Segoe UI";
    font-size: 13px;
    font-weight: 600;
    color: #FFFFFF;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0891B2, stop:1 #0D9488);
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    min-width: 84px;
}
#success_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #06B6D4, stop:1 #14B8A6);
}
#success_btn:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0E7490, stop:1 #0F766E);
}
#success_btn:disabled {
    background: rgba(255, 255, 255, 0.05);
    color: rgba(226, 232, 240, 0.46);
}
#secondary_btn {
    font-family: "Segoe UI";
    font-size: 13px;
    font-weight: 600;
    color: #E2E8F0;
    background: rgba(255, 255, 255, 0.055);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 10px;
    padding: 8px 18px;
    min-width: 84px;
}
#secondary_btn:hover {
    background: rgba(255, 255, 255, 0.09);
    border-color: rgba(56, 189, 248, 0.5);
    color: #F1F5F9;
}
#secondary_btn:disabled {
    color: rgba(203, 213, 225, 0.45);
    border-color: rgba(255, 255, 255, 0.1);
    background: rgba(255, 255, 255, 0.025);
}
#danger_btn {
    font-family: "Segoe UI";
    font-size: 13px;
    font-weight: 600;
    color: #FFFFFF;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #FB7185, stop:1 #E11D48);
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    min-width: 84px;
}
#danger_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #FDA4AF, stop:1 #F43F5E);
}
#danger_btn:disabled {
    background: rgba(255, 255, 255, 0.05);
    color: rgba(255, 255, 255, 0.42);
}

/* Inputs */
QLineEdit {
    background: rgba(2, 6, 23, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    padding: 8px 12px;
    font-family: "Segoe UI";
    font-size: 13px;
    color: #F1F5F9;
    selection-background-color: rgba(34, 211, 238, 0.35);
}
QLineEdit:focus {
    border: 1px solid rgba(34, 211, 238, 0.75);
    background: rgba(2, 6, 23, 0.75);
}
QLineEdit:read-only {
    color: rgba(226, 232, 240, 0.55);
}
QLineEdit:disabled {
    color: rgba(226, 232, 240, 0.3);
    background: rgba(2, 6, 23, 0.35);
}

/* Tables */
QTableWidget {
    background: transparent;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    gridline-color: rgba(255, 255, 255, 0.05);
    color: #E2E8F0;
    font-family: "Segoe UI";
    font-size: 12px;
    alternate-background-color: rgba(255, 255, 255, 0.022);
    selection-background-color: rgba(34, 211, 238, 0.18);
    selection-color: #F1F5F9;
}
QTableWidget::item {
    border: none;
    padding: 4px 6px;
}
QTableWidget::item:selected {
    background: rgba(34, 211, 238, 0.18);
    color: #F1F5F9;
}
QHeaderView::section {
    background-color: #101A2C;
    color: rgba(148, 163, 184, 0.95);
    font-family: "Segoe UI";
    font-size: 11px;
    font-weight: 600;
    border: none;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding: 7px 8px;
}
QTableWidget QHeaderView::section {
    background-color: #101A2C;
}
QHeaderView::section:vertical {
    background-color: #101A2C;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
}
QTableWidget QTableCornerButton::section {
    background-color: #101A2C;
    border: none;
}

/* Progress bar */
QProgressBar {
    background: rgba(255, 255, 255, 0.07);
    border: none;
    border-radius: 5px;
    height: 8px;
    text-align: center;
    color: #CBD5E1;
    font-size: 10px;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #22D3EE, stop:1 #6366F1);
    border-radius: 5px;
}

/* Splitter */
QSplitter::handle {
    background: transparent;
}
QSplitter::handle:horizontal {
    width: 6px;
}
QSplitter::handle:hover {
    background: rgba(34, 211, 238, 0.22);
    border-radius: 3px;
}

/* Status bar */
#status_bar {
    background: rgba(255, 255, 255, 0.032);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 8px;
    padding: 5px;
    font-family: "Segoe UI";
    font-size: 11px;
    color: rgba(148, 163, 184, 0.9);
    qproperty-alignment: AlignCenter;
}

/* Success banner */
#success_banner {
    background: rgba(52, 211, 153, 0.12);
    border: 1px solid rgba(52, 211, 153, 0.3);
    border-radius: 8px;
    padding: 4px 14px;
    color: #6EE7B7;
    font-family: "Segoe UI";
    font-size: 12px;
    font-weight: 600;
}

/* TabWidget */
QTabWidget::pane {
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 12px;
    top: -1px;
}
QTabBar::tab {
    background: transparent;
    color: rgba(148, 163, 184, 0.85);
    font-family: "Segoe UI";
    font-size: 12px;
    padding: 6px 16px;
    border: 1px solid transparent;
    border-radius: 8px;
    margin-right: 4px;
}
QTabBar::tab:selected {
    background: rgba(34, 211, 238, 0.13);
    border: 1px solid rgba(34, 211, 238, 0.3);
    color: #22D3EE;
}
QTabBar::tab:hover:!selected {
    background: rgba(255, 255, 255, 0.05);
    color: #E2E8F0;
}

/* Scrollbars */
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: rgba(255, 255, 255, 0.13);
    border-radius: 4px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(34, 211, 238, 0.5);
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: transparent;
}
QScrollBar:horizontal {
    background: transparent;
    height: 8px;
    margin: 2px;
}
QScrollBar::handle:horizontal {
    background: rgba(255, 255, 255, 0.13);
    border-radius: 4px;
    min-width: 24px;
}
QScrollBar::handle:horizontal:hover {
    background: rgba(34, 211, 238, 0.5);
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: transparent;
}

/* ComboBox */
QComboBox {
    background: rgba(2, 6, 23, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    padding: 6px 10px;
    color: #F1F5F9;
    font-family: "Segoe UI";
    font-size: 12px;
    min-width: 76px;
}
QComboBox:hover {
    border-color: rgba(255, 255, 255, 0.18);
}
QComboBox:focus {
    border-color: rgba(34, 211, 238, 0.75);
}
QComboBox::drop-down {
    border: none;
    width: 22px;
}
QComboBox::down-arrow {
    image: @ARROW_DOWN@;
    width: 9px;
    height: 9px;
    margin-right: 6px;
}
QComboBox QAbstractItemView {
    background: #0E1729;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    color: #E2E8F0;
    selection-background-color: rgba(34, 211, 238, 0.18);
    selection-color: #F1F5F9;
    outline: none;
    padding: 4px;
}

/* SpinBox */
QSpinBox, QDoubleSpinBox {
    background: rgba(2, 6, 23, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 9px;
    padding: 5px 9px;
    color: #F1F5F9;
    font-family: "Segoe UI";
    font-size: 12px;
    selection-background-color: rgba(34, 211, 238, 0.35);
}
QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: rgba(34, 211, 238, 0.75);
}
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    background: transparent;
    border: none;
    width: 15px;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover,
QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {
    background: rgba(255, 255, 255, 0.08);
    border-radius: 4px;
}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {
    image: @ARROW_UP@;
    width: 8px;
    height: 8px;
}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {
    image: @ARROW_DOWN@;
    width: 8px;
    height: 8px;
}

/* Read-only TextEdit */
QTextEdit {
    background: rgba(2, 6, 23, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    color: #E2E8F0;
    font-family: "Segoe UI";
    font-size: 12px;
    padding: 8px;
    selection-background-color: rgba(34, 211, 238, 0.35);
}

/* Generic labels */
QLabel {
    color: #E2E8F0;
    font-family: "Segoe UI";
    background: transparent;
}

/* Tooltips */
QToolTip {
    background: #0E1729;
    border: 1px solid rgba(255, 255, 255, 0.12);
    color: #E2E8F0;
    font-family: "Segoe UI";
    font-size: 11px;
    padding: 5px 9px;
    border-radius: 6px;
}

/* Message box */
QMessageBox {
    background: #0B1220;
}
QMessageBox QLabel {
    color: #E2E8F0;
    font-family: "Segoe UI";
    font-size: 13px;
}
QMessageBox QPushButton {
    font-family: "Segoe UI";
    font-size: 12px;
    color: #F1F5F9;
    background: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 8px;
    padding: 6px 18px;
    min-width: 68px;
}
QMessageBox QPushButton:hover {
    background: rgba(34, 211, 238, 0.2);
    border-color: rgba(34, 211, 238, 0.45);
}

/* Cards used only by the metrics page */
#metrics_card {
    background: rgba(255, 255, 255, 0.032);
    border: 1px solid rgba(255, 255, 255, 0.075);
    border-radius: 14px;
}
#reload_btn {
    font-family: "Segoe UI";
    font-size: 12px;
    font-weight: 600;
    color: #CBD5E1;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 9px;
    padding: 6px 16px;
}
#reload_btn:hover {
    background: rgba(255, 255, 255, 0.09);
    border-color: rgba(34, 211, 238, 0.45);
    color: #F1F5F9;
}
""".replace("@ARROW_DOWN@", _ARROW_DOWN).replace("@ARROW_UP@", _ARROW_UP)

LOGIN_STYLE = """
QWidget {
    background: transparent;
    color: #F1F5F9;
    font-family: "Segoe UI";
}
#login_bg {
    background: transparent;
}
#login_card {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 22px;
}
#login_app_title {
    font-family: "Segoe UI";
    font-size: 25px;
    font-weight: 600;
    color: #F1F5F9;
    qproperty-alignment: AlignCenter;
    background: transparent;
    border: none;
}
#login_app_sub {
    font-family: "Segoe UI";
    font-size: 10px;
    color: rgba(148, 163, 184, 0.72);
    qproperty-alignment: AlignCenter;
    background: transparent;
    border: none;
}
#login_tab_btn {
    font-family: "Segoe UI";
    font-size: 13px;
    font-weight: 600;
    color: rgba(148, 163, 184, 0.7);
    background: transparent;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 8px 26px;
    border-radius: 0px;
}
#login_tab_btn:checked {
    color: #22D3EE;
    border-bottom: 2px solid #22D3EE;
}
#login_tab_btn:hover:!checked {
    color: #E2E8F0;
}
QLineEdit#login_input {
    background: rgba(2, 6, 23, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 11px;
    padding: 10px 14px;
    font-family: "Segoe UI";
    font-size: 13px;
    color: #F1F5F9;
    selection-background-color: rgba(34, 211, 238, 0.35);
}
QLineEdit#login_input:focus {
    border: 1px solid rgba(34, 211, 238, 0.8);
    background: rgba(2, 6, 23, 0.8);
}
#login_submit_btn {
    font-family: "Segoe UI";
    font-size: 16px;
    font-weight: 600;
    color: #FFFFFF;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0891B2, stop:0.5 #2563EB, stop:1 #4F46E5);
    border: none;
    border-radius: 12px;
    min-height: 44px;
}
#login_submit_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #06B6D4, stop:0.5 #3B82F6, stop:1 #6366F1);
}
#login_submit_btn:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #0E7490, stop:0.5 #1D4ED8, stop:1 #4338CA);
}
#login_error_msg {
    color: #F87171;
    font-family: "Segoe UI";
    font-size: 12px;
    qproperty-alignment: AlignCenter;
    background: transparent;
    border: none;
}
#login_success_msg {
    color: #6EE7B7;
    font-family: "Segoe UI";
    font-size: 12px;
    qproperty-alignment: AlignCenter;
    background: transparent;
    border: none;
}
#default_hint {
    color: rgba(148, 163, 184, 0.6);
    font-family: "Segoe UI";
    font-size: 11px;
    qproperty-alignment: AlignCenter;
    background: transparent;
    border: none;
}
"""
