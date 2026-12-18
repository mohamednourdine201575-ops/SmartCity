# Shared helper functions

import cv2
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel


def numpy_to_pixmap(bgr_array) -> QPixmap:
    """Convert an OpenCV BGR array into a Qt QPixmap."""
    rgb = cv2.cvtColor(bgr_array, cv2.COLOR_BGR2RGB)
    h, w, ch = rgb.shape
    qimg = QImage(rgb.data.tobytes(), w, h, ch * w, QImage.Format.Format_RGB888)
    return QPixmap.fromImage(qimg)


def fit_pixmap(pixmap: QPixmap, label: QLabel) -> QPixmap:
    """Scale a QPixmap to the label size, keeping the aspect ratio."""
    return pixmap.scaled(
        label.width(), label.height(),
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation
    )


def make_stat_card(value: str, label: str, color: str = "#38BDF8"):
    """
    Build a stat card and return (widget, value_label).
    value_label can be used to update the number later.
    """
    widget = QWidget()
    widget.setObjectName("card")
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(12, 10, 12, 10)
    layout.setSpacing(4)

    val_lbl = QLabel(value)
    val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    val_lbl.setStyleSheet(
        f"font-family: Segoe UI; font-size: 26px; font-weight: bold;"
        f" color: {color}; background: transparent; border: none;"
    )

    name_lbl = QLabel(label)
    name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    name_lbl.setStyleSheet(
        "font-family: Segoe UI; font-size: 11px;"
        " color: rgba(148, 163, 184, 0.9); background: transparent; border: none;"
    )

    layout.addWidget(val_lbl)
    layout.addWidget(name_lbl)
    return widget, val_lbl


def make_mini_stat_card(value: str, label: str, color: str = "#38BDF8"):
    """Small stat card (video and camera pages); returns (widget, value_label)."""
    widget = QWidget()
    widget.setObjectName("card")
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(8, 8, 8, 8)
    layout.setSpacing(2)

    val_lbl = QLabel(value)
    val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    val_lbl.setStyleSheet(
        f"font-family: Segoe UI; font-size: 20px; font-weight: bold;"
        f" color: {color}; background: transparent; border: none;"
    )

    name_lbl = QLabel(label)
    name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    name_lbl.setStyleSheet(
        "font-family: Segoe UI; font-size: 11px;"
        " color: rgba(148, 163, 184, 0.9); background: transparent; border: none;"
    )

    layout.addWidget(val_lbl)
    layout.addWidget(name_lbl)
    return widget, val_lbl
