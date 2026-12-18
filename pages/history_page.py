# Detection history page

import csv
import json
from pathlib import Path

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSplitter, QTableWidget, QTableWidgetItem, QHeaderView,
    QComboBox, QLineEdit, QTextEdit, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt


TYPE_COLOR = {
    "image":  "rgba(30, 58, 95, 0.7)",
    "video":  "rgba(30, 41, 59, 0.7)",
    "camera": "rgba(15, 23, 42, 0.7)",
}
TYPE_LABEL = {"image": "Image", "video": "Video", "camera": "Camera"}


class HistoryPage(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self._records = []
        self._build_ui()
        self.refresh_data()

        # ── UI construction ─────────────────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        layout.addWidget(self._build_toolbar())

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._build_table_card())
        splitter.addWidget(self._build_detail_card())
        splitter.setSizes([700, 340])
        layout.addWidget(splitter, 1)

        self.status_bar = QLabel("—")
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

        type_lbl = QLabel("Type:")
        type_lbl.setStyleSheet("color: rgba(148,163,184,0.9); font-size: 13px;")
        self.type_combo = QComboBox()
        self.type_combo.addItems(["All", "Image", "Video", "Camera"])
        self.type_combo.setFixedWidth(90)
        self.type_combo.currentTextChanged.connect(self._do_search)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search name or class")
        self.search_input.setFixedWidth(200)
        self.search_input.textChanged.connect(self._do_search)

        self.btn_refresh = QPushButton("🔄  Refresh")
        self.btn_refresh.setObjectName("secondary_btn")
        self.btn_refresh.clicked.connect(self.refresh_data)

        self.btn_export = QPushButton("📊  CSV")
        self.btn_export.setObjectName("secondary_btn")
        self.btn_export.clicked.connect(self._export_csv)

        self.btn_clear = QPushButton("🗑️  Clear")
        self.btn_clear.setObjectName("danger_btn")
        self.btn_clear.clicked.connect(self._clear_history)

        row.addWidget(type_lbl)
        row.addWidget(self.type_combo)
        row.addWidget(self.search_input)
        for btn in (self.btn_refresh, self.btn_export, self.btn_clear):
            row.addWidget(btn)
        row.addStretch()
        return bar

    def _build_table_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("DETECTION HISTORY")
        title.setObjectName("card_title")
        layout.addWidget(title)

        cols = ["ID", "Time", "Type", "Source", "Model", "Objects", "Classes"]
        self.hist_table = QTableWidget(0, len(cols))
        self.hist_table.setHorizontalHeaderLabels(cols)
        hh = self.hist_table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        self.hist_table.verticalHeader().setVisible(False)
        self.hist_table.setAlternatingRowColors(True)
        self.hist_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.hist_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.hist_table.itemSelectionChanged.connect(self._on_row_selected)
        layout.addWidget(self.hist_table, 1)
        return card

    def _build_detail_card(self) -> QWidget:
        card = QWidget()
        card.setObjectName("card")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("DETAIL")
        title.setObjectName("card_title")
        layout.addWidget(title)

        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setPlaceholderText("Select a row to see details")
        layout.addWidget(self.detail_text, 1)
        return card

        # ── Core logic ──────────────────────────────────────────────────────────

    def refresh_data(self):
        self._records = self.db.get_history(
            self.type_combo.currentText(),
            self.search_input.text().strip()
        )
        self._fill_table(self._records)

    def _do_search(self):
        records = self.db.get_history(
            self.type_combo.currentText(),
            self.search_input.text().strip()
        )
        self._fill_table(records)

    def _fill_table(self, records: list):
        self.hist_table.setRowCount(0)
        for rec in records:
            row = self.hist_table.rowCount()
            self.hist_table.insertRow(row)

            type_str = TYPE_LABEL.get(rec["type"], rec["type"])
            cats = rec["categories"]
            cats_str = "  ".join(f"{k}:{v}" for k, v in
                                  sorted(cats.items(), key=lambda x: -x[1])[:5])
            model_name = Path(rec["model_path"]).name if rec["model_path"] else "—"

            values = [
                str(rec["id"]),
                rec["timestamp"],
                type_str,
                Path(rec["source"]).name if rec["source"] else "—",
                model_name,
                str(rec["total_count"]),
                cats_str or "none"
            ]
            for col, val in enumerate(values):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.hist_table.setItem(row, col, item)

        self.status_bar.setText(f"Records: {len(records)},")
        self.detail_text.clear()

    def _on_row_selected(self):
        rows = self.hist_table.selectedItems()
        if not rows:
            return
        row = self.hist_table.currentRow()
        if row < 0 or row >= len(self._records):
            return
        rec = self._records[row]
        type_str = TYPE_LABEL.get(rec["type"], rec["type"])
        cats = rec["categories"]
        cats_detail = "\n".join(
            f"  {k}: {v} " for k, v in sorted(cats.items(), key=lambda x: -x[1])
        ) or "  none"
        avg_conf = rec.get("avg_confidence", 0.0)
        text = (
            f"ID: {rec['id']}\n"
            f"Time: {rec['timestamp']}\n"
            f"Type: {type_str}\n"
            f"Source: {rec['source'] or '—'}\n"
            f"Model: {rec['model_path'] or '—'}\n"
            f"Objects: {rec['total_count']}\n"
            f"Avg conf: {avg_conf:.2%}\n"
            f"Classes: {len(cats)}\n"
            f"Classes:\n{cats_detail}"
        )
        self.detail_text.setPlainText(text)

    def _export_csv(self):
        if not self._records:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export history", "", "CSV (*.csv)"
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Time", "Type", "Source",
                              "Model", "Objects", "Avg conf", "Classes"])
            for rec in self._records:
                cats_str = json.dumps(rec["categories"], ensure_ascii=False)
                writer.writerow([
                    rec["id"], rec["timestamp"],
                    TYPE_LABEL.get(rec["type"], rec["type"]),
                    rec["source"], rec["model_path"],
                    rec["total_count"], f"{rec['avg_confidence']:.4f}",
                    cats_str
                ])
        self.status_bar.setText(f"Exported: {Path(path).name}")

    def _clear_history(self):
        reply = QMessageBox.question(
            self, "Confirm",
            "Clear all detection history? This cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.clear_history()
            self.refresh_data()
            self.status_bar.setText("History cleared")
