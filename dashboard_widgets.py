"""Widgets do dashboard agregado: cards de resumo + graficos (matplotlib)
construidos a partir dos dados ja compilados na tabela."""
from __future__ import annotations

import matplotlib

matplotlib.use("QtAgg")

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from style import BORDER, NAVY, ORANGE, TEXT_MUTED

NUMERIC_COLUMNS = [
    "total_disponivel",
    "total_roteirizado",
    "total_lh",
    "total_backlog",
    "spr_geral",
    "total_rotas",
    "intercept_erro_ordem",
    "baixo_ado",
    "passeio_rotas",
    "passeio_volume",
    "passeio_spr",
    "moto_rotas",
    "moto_volume",
    "moto_spr",
]


def prep_dataframe(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    for col in NUMERIC_COLUMNS:
        if col not in df.columns:
            df[col] = 0
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if "hub" not in df.columns:
        df["hub"] = ""
    return df


def aggregate_by_hub(rows: list[dict]) -> pd.DataFrame:
    df = prep_dataframe(rows)
    if df.empty:
        return df
    by_hub = df.groupby("hub", dropna=False, as_index=False)[NUMERIC_COLUMNS].sum()
    return by_hub.sort_values("total_rotas", ascending=False)


def aggregate_summary(rows: list[dict]) -> dict:
    df = prep_dataframe(rows)
    summary = {"arquivos": len(df)}
    for col in ("total_disponivel", "total_roteirizado", "total_lh", "total_backlog", "spr_geral", "total_rotas"):
        summary[col] = float(df[col].sum()) if not df.empty else 0.0
    return summary


def _fmt(value: float) -> str:
    if value == int(value):
        return f"{int(value):,}".replace(",", ".")
    return f"{value:,.1f}".replace(",", ".")


class StatCard(QFrame):
    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        self.value_label = QLabel("0")
        self.value_label.setObjectName("cardValue")
        caption = QLabel(label)
        caption.setObjectName("cardLabel")
        layout.addWidget(self.value_label)
        layout.addWidget(caption)

    def set_value(self, value: float):
        self.value_label.setText(_fmt(value))


class DashboardPanel(QWidget):
    """Aba com cards de resumo + graficos agregados por hub."""

    def __init__(self, parent=None):
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(14)

        title = QLabel("Visão Geral")
        title.setObjectName("sectionTitle")
        outer.addWidget(title)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)
        self.cards = {
            "arquivos": StatCard("Arquivos processados"),
            "total_disponivel": StatCard("Total Disponível"),
            "total_roteirizado": StatCard("Total Roteirizado"),
            "total_lh": StatCard("Total LH"),
            "total_backlog": StatCard("Total Backlog"),
            "spr_geral": StatCard("SPR Geral"),
            "total_rotas": StatCard("Total Rotas"),
        }
        for card in self.cards.values():
            cards_row.addWidget(card)
        outer.addLayout(cards_row)

        charts_title = QLabel("Gráficos por Hub")
        charts_title.setObjectName("sectionTitle")
        outer.addWidget(charts_title)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        outer.addWidget(self.scroll, 1)

        self.canvas: FigureCanvasQTAgg | None = None
        self.empty_label = QLabel("Processe uma pasta de imagens para gerar o dashboard.")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet(f"color: {TEXT_MUTED}; font-size: 11pt; padding: 40px;")
        self.scroll.setWidget(self.empty_label)

    def refresh(self, rows: list[dict]):
        summary = aggregate_summary(rows)
        for key, card in self.cards.items():
            card.set_value(summary.get(key, 0.0))

        if not rows:
            self.scroll.setWidget(self.empty_label)
            return

        fig = self._build_figure(rows)
        self.canvas = FigureCanvasQTAgg(fig)
        self.canvas.setMinimumHeight(650)
        self.scroll.setWidget(self.canvas)

    @staticmethod
    def _build_figure(rows: list[dict]) -> Figure:
        by_hub = aggregate_by_hub(rows)
        n = max(len(by_hub), 1)
        width = max(9.0, n * 0.6)
        fig = Figure(figsize=(width, 7.5), dpi=100)
        fig.subplots_adjust(hspace=0.75, wspace=0.2, bottom=0.28, top=0.93, left=0.06, right=0.98)

        hubs = by_hub["hub"].tolist()
        x = range(n)

        ax1 = fig.add_subplot(2, 2, 1)
        ax1.bar(x, by_hub["total_rotas"], color=ORANGE)
        ax1.set_xticks(list(x))
        ax1.set_xticklabels(hubs, rotation=60, ha="right", fontsize=7)
        ax1.set_title("Total de Rotas por Hub", fontsize=10, fontweight="bold", color=NAVY)
        ax1.tick_params(axis="y", labelsize=8)
        ax1.spines[["top", "right"]].set_visible(False)

        ax2 = fig.add_subplot(2, 2, 2)
        ax2.bar(x, by_hub["spr_geral"], color=NAVY)
        ax2.set_xticks(list(x))
        ax2.set_xticklabels(hubs, rotation=60, ha="right", fontsize=7)
        ax2.set_title("SPR Geral por Hub", fontsize=10, fontweight="bold", color=NAVY)
        ax2.tick_params(axis="y", labelsize=8)
        ax2.spines[["top", "right"]].set_visible(False)

        ax3 = fig.add_subplot(2, 2, 3)
        w = 0.38
        ax3.bar([i - w / 2 for i in x], by_hub["passeio_volume"], width=w, label="Passeio", color=ORANGE)
        ax3.bar([i + w / 2 for i in x], by_hub["moto_volume"], width=w, label="Moto", color=NAVY)
        ax3.set_xticks(list(x))
        ax3.set_xticklabels(hubs, rotation=60, ha="right", fontsize=7)
        ax3.set_title("Volume por Modal (Passeio vs Moto)", fontsize=10, fontweight="bold", color=NAVY)
        ax3.tick_params(axis="y", labelsize=8)
        ax3.legend(fontsize=8, frameon=False)
        ax3.spines[["top", "right"]].set_visible(False)

        ax4 = fig.add_subplot(2, 2, 4)
        intercept = float(by_hub["intercept_erro_ordem"].sum())
        baixo_ado = float(by_hub["baixo_ado"].sum())
        if intercept or baixo_ado:
            ax4.pie(
                [intercept, baixo_ado],
                labels=["Intercept / Erro Ordem", "Baixo ADO"],
                autopct="%1.0f%%",
                colors=[NAVY, ORANGE],
                textprops={"fontsize": 8},
            )
        else:
            ax4.axis("off")
            ax4.text(0.5, 0.5, "Sem dados", ha="center", va="center", fontsize=9, color=TEXT_MUTED)
        ax4.set_title("Motivos - Pedidos Não Roteirizados", fontsize=10, fontweight="bold", color=NAVY)

        return fig
