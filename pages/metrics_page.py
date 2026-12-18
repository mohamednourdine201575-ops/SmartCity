# Training metrics page

from pathlib import Path

import numpy as np
import pandas as pd
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QSizePolicy, QSplitter
)
from PyQt6.QtCore import Qt

import matplotlib
matplotlib.use("QtAgg")
matplotlib.rcParams['font.sans-serif'] = [
    'Segoe UI', 'Arial', 'Verdana', 'Tahoma', 'DejaVu Sans'
]
matplotlib.rcParams['axes.unicode_minus'] = False
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.patches as mpatches

from utils.helpers import make_stat_card

RESULTS_CSV = "runs/train/tt100k_yolov8/results.csv"

# ── Colour constants (tuples, 0-1 range) ────────────────────────────────────
C_PRIMARY   = (0.133, 0.827, 0.933, 1.0)   # #22D3EE cyan
C_SECONDARY = (0.655, 0.545, 0.980, 1.0)   # #A78BFA violet
C_SUCCESS   = (0.204, 0.827, 0.600, 1.0)   # #34D399 green
C_DANGER    = (0.984, 0.443, 0.522, 1.0)   # #FB7185 rose
C_WARN      = (0.984, 0.749, 0.141, 1.0)   # #FBBF24 amber
C_GREEN     = (0.063, 0.725, 0.506, 1.0)   # #10B981 emerald
C_BG        = (0.031, 0.051, 0.106)        # #080D1B
C_CARD_BG   = (0.059, 0.090, 0.161)        # #0F1729
C_GRID      = (0.133, 0.827, 0.933, 0.16)
C_TEXT      = (0.580, 0.639, 0.722)        # #94A3B8
C_TEXT_DIM  = (0.580, 0.639, 0.722, 0.55)
C_TITLE     = (0.945, 0.961, 0.976)        # #F1F5F9


class MetricsPage(QWidget):
    def __init__(self):
        super().__init__()
        self._df = None
        self._build_ui()
        self._load_data()

        # ── UI construction ─────────────────────────────────────────────────────

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        # Toolbar
        toolbar = QWidget()
        toolbar.setObjectName("card")
        toolbar.setFixedHeight(52)
        trow = QHBoxLayout(toolbar)
        trow.setContentsMargins(16, 6, 16, 6)

        self.info_lbl = QLabel("Source: runs/train/tt100k_yolov8/results.csv")
        self.info_lbl.setStyleSheet(
            "color: rgba(148,163,184,0.9); font-size: 13px; background: transparent;"
        )
        self.reload_btn = QPushButton("🔄  Reload")
        self.reload_btn.setObjectName("reload_btn")
        self.reload_btn.clicked.connect(self._load_data)

        trow.addWidget(self.info_lbl, 1)
        trow.addWidget(self.reload_btn)
        layout.addWidget(toolbar)

        # TabWidget
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_curves_tab(),  "Curves")
        self.tabs.addTab(self._build_summary_tab(), "Summary")
        self.tabs.addTab(self._build_radar_tab(),   "Radar")
        layout.addWidget(self.tabs, 1)

        # ── Tab 1 - training curves ─────────────────────────────────────────────

    def _build_curves_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(8, 8, 8, 8)

        card = QWidget()
        card.setObjectName("metrics_card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(4, 4, 4, 4)

        self.curves_fig = Figure(figsize=(10, 6), facecolor=C_BG)
        self.curves_canvas = FigureCanvas(self.curves_fig)
        self.curves_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        card_layout.addWidget(self.curves_canvas)
        layout.addWidget(card)
        return widget

        # ── Tab 2 - metric summary ──────────────────────────────────────────────

    def _build_summary_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(12)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(10)
        self.m_map50_w,  self.m_map50_v  = make_stat_card("—", "mAP50",     "#38BDF8")
        self.m_map95_w,  self.m_map95_v  = make_stat_card("—", "mAP50-95",  "#A78BFA")
        self.m_prec_w,   self.m_prec_v   = make_stat_card("—", "Precision", "#22D3EE")
        self.m_recall_w, self.m_recall_v = make_stat_card("—", "Recall", "#F87171")
        for w in (self.m_map50_w, self.m_map95_w, self.m_prec_w, self.m_recall_w):
            cards_row.addWidget(w)
        layout.addLayout(cards_row)

        bar_card = QWidget()
        bar_card.setObjectName("metrics_card")
        bar_layout = QVBoxLayout(bar_card)
        bar_layout.setContentsMargins(4, 4, 4, 4)

        self.bar_fig = Figure(figsize=(8, 3), facecolor=C_BG)
        self.bar_canvas = FigureCanvas(self.bar_fig)
        bar_layout.addWidget(self.bar_canvas)
        layout.addWidget(bar_card, 1)
        return widget

        # ── Tab 3 - radar ───────────────────────────────────────────────────────

    def _build_radar_tab(self) -> QWidget:
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Left: radar chart
        left_card = QWidget()
        left_card.setObjectName("metrics_card")
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(6, 6, 6, 6)

        self.radar_fig = Figure(figsize=(5, 5), facecolor=C_BG)
        self.radar_canvas = FigureCanvas(self.radar_fig)
        self.radar_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        left_layout.addWidget(self.radar_canvas)

        # Legend
        legend_row = QHBoxLayout()
        legend_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for color, text in [("#22D3EE", "Best"), ("rgba(34,211,238,0.16)", "Start")]:
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 14px; background: transparent;")
            lbl = QLabel(text)
            lbl.setStyleSheet(
                "color: rgba(148,163,184,0.9); font-size: 12px; background: transparent;"
            )
            legend_row.addWidget(dot)
            legend_row.addWidget(lbl)
            legend_row.addSpacing(16)
        left_layout.addLayout(legend_row)
        layout.addWidget(left_card, 1)

        # Right: F1 curve and rating card
        right_widget = QWidget()
        right_widget.setStyleSheet("background: transparent;")
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(8)

        # F1 convergence card
        f1_card = QWidget()
        f1_card.setObjectName("metrics_card")
        f1_layout = QVBoxLayout(f1_card)
        f1_layout.setContentsMargins(6, 6, 6, 6)

        self.f1_fig = Figure(figsize=(5, 3.5), facecolor=C_BG)
        self.f1_canvas = FigureCanvas(self.f1_fig)
        self.f1_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        f1_layout.addWidget(self.f1_canvas)
        right_layout.addWidget(f1_card, 3)

        # Rating card
        grade_card = QWidget()
        grade_card.setObjectName("metrics_card")
        grade_layout = QVBoxLayout(grade_card)
        grade_layout.setContentsMargins(14, 10, 14, 10)
        grade_layout.setSpacing(6)

        grade_title = QLabel("▌ Rating")
        grade_title.setStyleSheet(
            "font-family: Segoe UI; font-size: 13px; font-weight: bold;"
            " color: #7DD3FC; background: transparent;"
        )
        grade_layout.addWidget(grade_title)

        self.grade_row = QHBoxLayout()
        self.grade_row.setSpacing(14)
        self._grade_labels = {}
        for metric in ["mAP50", "mAP50-95", "Precision", "Recall", "F1"]:
            col = QVBoxLayout()
            col.setSpacing(2)
            name = QLabel(metric)
            name.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name.setStyleSheet(
                "font-size: 11px; color: rgba(148,163,184,0.9); background: transparent;"
            )
            val = QLabel("—")
            val.setAlignment(Qt.AlignmentFlag.AlignCenter)
            val.setStyleSheet(
                "font-family: Segoe UI; font-size: 15px; font-weight: bold;"
                " color: #38BDF8; background: transparent;"
            )
            star = QLabel("—")
            star.setAlignment(Qt.AlignmentFlag.AlignCenter)
            star.setStyleSheet("font-size: 13px; background: transparent;")
            col.addWidget(name)
            col.addWidget(val)
            col.addWidget(star)
            self.grade_row.addLayout(col)
            self._grade_labels[metric] = (val, star)

        grade_layout.addLayout(self.grade_row)
        right_layout.addWidget(grade_card, 2)

        layout.addWidget(right_widget, 1)
        return widget

        # ── Data loading ────────────────────────────────────────────────────────

    def _load_data(self):
        csv_path = Path(RESULTS_CSV)
        if not csv_path.exists():
            self.info_lbl.setText(f"⚠️ Not found: {RESULTS_CSV}")
            self._draw_empty()
            return
        try:
            df = pd.read_csv(str(csv_path))
            df.columns = [c.strip() for c in df.columns]
            self._df = df
            self.info_lbl.setText(
                f"Loaded: {csv_path.name}  |  {len(df)} epochs"
            )
            self._draw_curves()
            self._update_summary()
            self._draw_radar()
            self._draw_f1_curve()
        except Exception as e:
            self.info_lbl.setText(f"Load failed: {e}")
            self._draw_empty()

    def _col(self, *names):
        for name in names:
            if self._df is not None and name in self._df.columns:
                return self._df[name]
        return None

        # ── Plotting - training curves ──────────────────────────────────────────

    def _draw_curves(self):
        self.curves_fig.clear()
        df = self._df
        epochs = df.get("epoch", range(len(df)))

        axs = self.curves_fig.subplots(2, 2)
        self.curves_fig.suptitle(
            "YOLOv8 training curves", color=C_TITLE, fontsize=13, y=0.98
        )
        subplots = [
            (axs[0, 0], "Total train loss", [
                ("box_loss", self._col("train/box_loss"), C_PRIMARY),
                ("cls_loss", self._col("train/cls_loss"), C_SECONDARY),
                ("dfl_loss", self._col("train/dfl_loss"), C_WARN),
            ]),
            (axs[0, 1], "Total val loss", [
                ("box_loss", self._col("val/box_loss"), C_PRIMARY),
                ("cls_loss", self._col("val/cls_loss"), C_SECONDARY),
                ("dfl_loss", self._col("val/dfl_loss"), C_WARN),
            ]),
            (axs[1, 0], "mAP", [
                ("mAP50",    self._col("metrics/mAP50(B)"),    C_SUCCESS),
                ("mAP50-95", self._col("metrics/mAP50-95(B)"), C_PRIMARY),
            ]),
            (axs[1, 1], "Precision & recall", [
                ("Precision", self._col("metrics/precision(B)"), C_SUCCESS),
                ("Recall",    self._col("metrics/recall(B)"),    C_DANGER),
            ]),
        ]
        for ax, title, series_list in subplots:
            ax.set_facecolor(C_CARD_BG)
            for label, series, color in series_list:
                if series is not None:
                    ax.plot(epochs, series, label=label, color=color, linewidth=1.5)
            ax.set_title(title, color=C_TITLE, fontsize=10, pad=4)
            ax.tick_params(colors=C_TEXT, labelsize=7)
            ax.grid(color=C_GRID[:3], alpha=C_GRID[3], linewidth=0.5)
            for spine in ax.spines.values():
                spine.set_edgecolor((0.133, 0.827, 0.933, 0.18))
            if any(s is not None for _, s, _ in series_list):
                ax.legend(fontsize=7, facecolor=C_CARD_BG,
                          labelcolor=C_TEXT, framealpha=0.8)

        self.curves_fig.tight_layout(rect=[0, 0, 1, 0.96])
        self.curves_canvas.draw()

        # ── Plotting - metric summary ───────────────────────────────────────────

    def _update_summary(self):
        map50  = self._col("metrics/mAP50(B)")
        map95  = self._col("metrics/mAP50-95(B)")
        prec   = self._col("metrics/precision(B)")
        recall = self._col("metrics/recall(B)")

        def best(s):
            return f"{s.max():.4f}" if s is not None else "—"

        self.m_map50_v.setText(best(map50))
        self.m_map95_v.setText(best(map95))
        self.m_prec_v.setText(best(prec))
        self.m_recall_v.setText(best(recall))

        self.bar_fig.clear()
        ax = self.bar_fig.add_subplot(111)
        ax.set_facecolor(C_CARD_BG)
        labels = ["mAP50", "mAP50-95", "Precision", "Recall"]
        values = [
            float(map50.max())  if map50  is not None else 0,
            float(map95.max())  if map95  is not None else 0,
            float(prec.max())   if prec   is not None else 0,
            float(recall.max()) if recall is not None else 0,
        ]
        colors = [C_PRIMARY, C_SECONDARY, C_SUCCESS, C_DANGER]
        bars = ax.bar(labels, values, color=colors, width=0.5, alpha=0.85)
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.005,
                f"{val:.4f}",
                ha='center', va='bottom',
                color=C_TITLE, fontsize=9
            )
        ax.set_ylim(0, 1.1)
        ax.set_title("Best metrics", color=C_TITLE, fontsize=11, pad=6)
        ax.tick_params(colors=C_TEXT, labelsize=9)
        ax.grid(axis='y', color=C_GRID[:3], alpha=C_GRID[3], linewidth=0.5)
        for spine in ax.spines.values():
            spine.set_edgecolor((0.231, 0.510, 0.965, 0.3))
        self.bar_fig.tight_layout(pad=1.2)
        self.bar_canvas.draw()

        # ── Plotting - radar chart ──────────────────────────────────────────────

    def _draw_radar(self):
        self.radar_fig.clear()

        map50  = self._col("metrics/mAP50(B)")
        map95  = self._col("metrics/mAP50-95(B)")
        prec   = self._col("metrics/precision(B)")
        recall = self._col("metrics/recall(B)")

        if any(s is None for s in [map50, map95, prec, recall]):
            self._radar_empty()
            return

        # Best values
        v_map50  = float(map50.max())
        v_map95  = float(map95.max())
        v_prec   = float(prec.max())
        v_recall = float(recall.max())
        denom    = v_prec + v_recall
        v_f1     = 2 * v_prec * v_recall / denom if denom > 0 else 0

        # First-epoch values (start of training)
        i_map50  = float(map50.iloc[0])
        i_map95  = float(map95.iloc[0])
        i_prec   = float(prec.iloc[0])
        i_recall = float(recall.iloc[0])
        d_i      = i_prec + i_recall
        i_f1     = 2 * i_prec * i_recall / d_i if d_i > 0 else 0

        metric_names = ['mAP50', 'mAP50-95', 'Precision', 'Recall', 'F1']
        best_vals  = [v_map50, v_map95, v_prec, v_recall, v_f1]
        init_vals  = [i_map50, i_map95, i_prec, i_recall, i_f1]

        N = len(metric_names)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]

        best_plot = best_vals + best_vals[:1]
        init_plot = init_vals + init_vals[:1]

        ax = self.radar_fig.add_subplot(111, polar=True)
        ax.set_facecolor(C_CARD_BG)

        # Reference rings
        for r, lw, alpha in [(0.25, 0.6, 0.15), (0.5, 0.6, 0.2),
                              (0.75, 0.6, 0.2), (1.0, 1.0, 0.3)]:
            ring_vals = [r] * (N + 1)
            ax.plot(angles, ring_vals, color=C_PRIMARY[:3],
                    linewidth=lw, linestyle='--', alpha=alpha)

        # Spokes
        for ang in angles[:-1]:
            ax.plot([ang, ang], [0, 1.0],
                    color=C_PRIMARY[:3], linewidth=0.6, alpha=0.18)

        # Training start (lighter)
        ax.fill(angles, init_plot,
                color=C_PRIMARY[:3], alpha=0.08)
        ax.plot(angles, init_plot,
                color=C_PRIMARY[:3], linewidth=1.0,
                linestyle=':', alpha=0.45, label='Start')

        # Best metrics - three overlaid layers for a glow effect
        for alpha, lw in [(0.07, 10), (0.13, 5), (0.22, 2.5)]:
            ax.fill(angles, best_plot, color=C_SUCCESS[:3], alpha=alpha)
        ax.plot(angles, best_plot,
                color=C_SUCCESS[:3], linewidth=2.4,
                solid_capstyle='round', label='Best')

        # Vertex labels
        for ang, val in zip(angles[:-1], best_vals):
            ax.plot(ang, val, 'o',
                    color=C_SUCCESS[:3], markersize=7,
                    markeredgecolor=C_TITLE, markeredgewidth=0.8, zorder=6)
            # Push the text slightly outwards
            offset = 0.13
            ax.text(ang, val + offset, f'{val:.3f}',
                    ha='center', va='center',
                    color=C_TITLE, fontsize=8.5, fontweight='bold',
                    zorder=7)

        # Ticks and labels
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metric_names, color=C_TEXT, fontsize=10.5, fontweight='bold')
        ax.set_ylim(0, 1.2)
        ax.set_yticks([0.25, 0.5, 0.75, 1.0])
        ax.set_yticklabels(
            ['25%', '50%', '75%', '100%'],
            color=(*C_TEXT[:3], 0.5), fontsize=7
        )
        ax.tick_params(pad=6)
        ax.grid(False)

        ax.set_title("Performance radar", color=C_TITLE,
                     fontsize=12, pad=22, fontweight='bold')

        ax.legend(
            loc='lower right', bbox_to_anchor=(1.32, -0.08),
            fontsize=9, facecolor=C_CARD_BG,
            labelcolor=C_TEXT, framealpha=0.85,
            edgecolor=(0.231, 0.510, 0.965, 0.4)
        )

        self.radar_fig.tight_layout()
        self.radar_canvas.draw()

        # Keep the rating card in sync
        self._update_grade(best_vals, metric_names)

    def _update_grade(self, best_vals: list, names: list):
        """Compute the star rating from the best values and refresh the card."""
        def star_rating(v: float) -> tuple:
            if v >= 0.85:
                return "⭐⭐⭐⭐⭐", "#22C55E"
            elif v >= 0.75:
                return "⭐⭐⭐⭐", "#22D3EE"
            elif v >= 0.60:
                return "⭐⭐⭐", "#38BDF8"
            elif v >= 0.45:
                return "⭐⭐", "#FBBF24"
            else:
                return "⭐", "#F87171"

        display_names = ["mAP50", "mAP50-95", "Precision", "Recall", "F1"]
        for i, (metric, val) in enumerate(zip(display_names, best_vals)):
            val_lbl, star_lbl = self._grade_labels[metric]
            stars, color = star_rating(val)
            val_lbl.setText(f"{val:.3f}")
            val_lbl.setStyleSheet(
                f"font-family: Segoe UI; font-size: 15px; font-weight: bold;"
                f" color: {color}; background: transparent;"
            )
            star_lbl.setText(stars)
            star_lbl.setStyleSheet(
                f"font-size: 11px; color: {color}; background: transparent;"
            )

        # ── Plotting - F1 convergence ───────────────────────────────────────────

    def _draw_f1_curve(self):
        self.f1_fig.clear()

        prec   = self._col("metrics/precision(B)")
        recall = self._col("metrics/recall(B)")
        map50  = self._col("metrics/mAP50(B)")

        if prec is None or recall is None:
            ax = self.f1_fig.add_subplot(111)
            ax.set_facecolor(C_CARD_BG)
            ax.text(0.5, 0.5, "No data", transform=ax.transAxes,
                    ha='center', va='center', color=C_TEXT, fontsize=11)
            self.f1_canvas.draw()
            return

        df   = self._df
        ep   = df["epoch"].values if "epoch" in df.columns else np.arange(len(df))
        f1   = 2 * prec.values * recall.values / (prec.values + recall.values + 1e-8)

        ax = self.f1_fig.add_subplot(111)
        ax.set_facecolor(C_CARD_BG)

        # mAP50 background band
        if map50 is not None:
            ax.fill_between(ep, map50.values, alpha=0.08,
                            color=C_PRIMARY[:3], interpolate=True)
            ax.plot(ep, map50.values, color=C_PRIMARY[:3],
                    linewidth=1.4, linestyle='--', alpha=0.75, label='mAP50')

        # F1 curve
        ax.fill_between(ep, f1, alpha=0.15,
                        color=C_SUCCESS[:3], interpolate=True)
        ax.plot(ep, f1, color=C_SUCCESS[:3],
                linewidth=2.2, label='F1 Score', solid_capstyle='round')

        # Mark the best F1
        best_i   = int(np.argmax(f1))
        best_ep  = ep[best_i]
        best_f1  = f1[best_i]
        ax.plot(best_ep, best_f1, '*',
                color=C_WARN[:3], markersize=14, zorder=6,
                markeredgecolor=C_TITLE, markeredgewidth=0.6)

        offset_x = len(ep) * 0.06
        ax.annotate(
            f" best F1\n {best_f1:.4f}\n@epoch {best_ep}",
            xy=(best_ep, best_f1),
            xytext=(best_ep + offset_x, best_f1 - 0.06),
            color=C_TITLE, fontsize=8.5, fontweight='bold',
            arrowprops=dict(
                arrowstyle='->', color=C_WARN[:3],
                lw=1.5, connectionstyle='arc3,rad=-0.2'
            )
        )

        ax.set_title("F1 & mAP50", color=C_TITLE,
                     fontsize=11, pad=6, fontweight='bold')
        ax.set_xlabel("Epoch", color=C_TEXT, fontsize=9)
        ax.set_ylabel("Score", color=C_TEXT, fontsize=9)
        ax.set_ylim(0, 1.05)
        ax.tick_params(colors=C_TEXT, labelsize=8)
        ax.grid(color=C_GRID[:3], alpha=C_GRID[3], linewidth=0.5)
        ax.legend(fontsize=9, facecolor=C_CARD_BG,
                  labelcolor=C_TEXT, framealpha=0.85,
                  edgecolor=(0.231, 0.510, 0.965, 0.4))
        for spine in ax.spines.values():
            spine.set_edgecolor((0.231, 0.510, 0.965, 0.3))

        self.f1_fig.tight_layout(pad=1.2)
        self.f1_canvas.draw()

        # ── Helper - empty state ────────────────────────────────────────────────

    def _radar_empty(self):
        self.radar_fig.clear()
        ax = self.radar_fig.add_subplot(111, polar=True)
        ax.set_facecolor(C_CARD_BG)
        ax.text(0, 0, "No data", ha='center', va='center',
                color=C_TEXT, fontsize=12)
        self.radar_canvas.draw()

    def _draw_empty(self):
        for fig, canvas in [
            (self.curves_fig, self.curves_canvas),
            (self.bar_fig,    self.bar_canvas),
            (self.f1_fig,     self.f1_canvas),
        ]:
            fig.clear()
            ax = fig.add_subplot(111)
            ax.set_facecolor(C_CARD_BG)
            ax.text(0.5, 0.5, "No data", transform=ax.transAxes,
                    ha='center', va='center', color=C_TEXT, fontsize=12)
            for spine in ax.spines.values():
                spine.set_edgecolor((0.231, 0.510, 0.965, 0.35))
            fig.tight_layout()
            canvas.draw()
        self._radar_empty()

        for v in (self.m_map50_v, self.m_map95_v, self.m_prec_v, self.m_recall_v):
            v.setText("—")
        for metric in self._grade_labels:
            val_lbl, star_lbl = self._grade_labels[metric]
            val_lbl.setText("—")
            star_lbl.setText("—")
