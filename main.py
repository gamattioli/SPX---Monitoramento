"""Interface grafica: le imagens de dashboards LM Hub em uma pasta e compila
os dados extraidos em uma planilha xlsx estruturada."""
from __future__ import annotations

import sys
import traceback
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import pandas as pd
from PySide6.QtCore import QObject, Qt, QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from dashboard_widgets import DashboardPanel
from ocr_extractor import DashboardData, extract
from style import LOG_ERROR, LOG_SUCCESS, LOG_TEXT, LOG_TIMESTAMP, STYLESHEET

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}

STATUS_OK = "✔"
STATUS_WARN = "⚠"
REQUIRED_FOR_OK = ("hub", "sorting_code", "total_rotas", "total_disponivel")


class ExtractionWorker(QObject):
    progress = Signal(int, int, str)
    row_done = Signal(dict)
    log = Signal(str)
    finished = Signal()

    def __init__(self, files: list[Path]):
        super().__init__()
        self.files = files
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self):
        total = len(self.files)
        for i, path in enumerate(self.files, start=1):
            if self._stop:
                break
            self.progress.emit(i, total, path.name)
            try:
                data: DashboardData = extract(str(path))
                self.row_done.emit(asdict(data))
            except Exception as exc:  # noqa: BLE001
                self.log.emit(f"Erro em {path.name}: {exc}\n{traceback.format_exc()}")
        self.finished.emit()


COLUMN_LABELS = {
    "arquivo": "Arquivo",
    "hub": "Hub",
    "ciclo": "Ciclo",
    "sorting_code": "Sorting Code",
    "total_disponivel": "Total Disponível",
    "total_roteirizado": "Total Roteirizado",
    "total_lh": "Total LH",
    "total_backlog": "Total Backlog",
    "spr_geral": "SPR Geral",
    "total_rotas": "Total Rotas",
    "producao_data": "Produção (Data)",
    "expedicao_data": "Expedição (Data)",
    "hora_inicial": "Hora Inicial",
    "hora_final": "Hora Final",
    "duracao": "Duração",
    "data_roteirizacao": "Data Roteirização",
    "intercept_erro_ordem": "Intercept / Erro Ordem",
    "baixo_ado": "Baixo ADO",
    "cenario_pool": "Cenário Atual do Pool",
    "passeio_rotas": "Passeio - Rotas",
    "passeio_volume": "Passeio - Volume",
    "passeio_spr": "Passeio - SPR",
    "moto_rotas": "Moto - Rotas",
    "moto_volume": "Moto - Volume",
    "moto_spr": "Moto - SPR",
}


def _row_status(row: dict) -> str:
    if all(row.get(k) not in (None, "") for k in REQUIRED_FOR_OK):
        return STATUS_OK
    return STATUS_WARN


def make_card(title: str = "") -> tuple[QFrame, QVBoxLayout]:
    card = QFrame()
    card.setObjectName("card")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(18, 14, 18, 16)
    layout.setSpacing(10)
    if title:
        title_label = QLabel(title)
        title_label.setObjectName("cardTitle")
        layout.addWidget(title_label)
    return card, layout


def build_header() -> QFrame:
    header = QFrame()
    header.setObjectName("header")
    header.setMinimumHeight(68)
    layout = QHBoxLayout(header)
    layout.setContentsMargins(24, 8, 24, 8)
    layout.setSpacing(18)

    icon = QLabel("🏭")
    icon.setObjectName("headerIcon")
    icon.setFixedWidth(40)
    icon.setAlignment(Qt.AlignCenter)
    layout.addWidget(icon)

    text_col = QVBoxLayout()
    text_col.setSpacing(2)
    title = QLabel("SPX Monitoramento")
    title.setObjectName("headerTitle")
    title.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
    subtitle = QLabel("SPX Express  •  Leitura de imagens e geração de XLSX")
    subtitle.setObjectName("headerSubtitle")
    text_col.addWidget(title)
    text_col.addWidget(subtitle)
    layout.addLayout(text_col, 1)
    return header


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SPX Monitoramento")
        self.resize(1300, 820)

        self.rows: list[dict] = []
        self.worker: ExtractionWorker | None = None
        self.thread: QThread | None = None

        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        root_layout.addWidget(build_header())

        self.tabs = QTabWidget()
        root_layout.addWidget(self.tabs, 1)

        self.processing_tab = self._build_processing_tab()
        self.tabs.addTab(self.processing_tab, "Processamento")

        self.dashboard_panel = DashboardPanel()
        self.tabs.addTab(self.dashboard_panel, "Dashboard")

    def _build_processing_tab(self) -> QWidget:
        tab = QWidget()
        outer = QVBoxLayout(tab)
        outer.setContentsMargins(18, 16, 18, 16)
        outer.setSpacing(14)

        # --- Card: Pasta ---
        folder_card, folder_layout = make_card("📁  Pasta dos dashboards")
        folder_row = QHBoxLayout()
        folder_row.setSpacing(10)
        self.folder_edit = QLineEdit()
        self.folder_edit.setPlaceholderText(r"C:\Dashboards\2026\Julho...")
        browse_btn = QPushButton("📂  Procurar")
        browse_btn.setObjectName("ghost")
        browse_btn.clicked.connect(self.browse_folder)
        folder_row.addWidget(self.folder_edit, 1)
        folder_row.addWidget(browse_btn)
        folder_layout.addLayout(folder_row)
        outer.addWidget(folder_card)

        # --- Card: Acoes ---
        actions_card, actions_layout = make_card("⚙️  Ações")
        buttons_row = QHBoxLayout()
        buttons_row.setSpacing(10)
        self.process_btn = QPushButton("▶  Processar Arquivos")
        self.process_btn.clicked.connect(self.process_folder)
        self.dashboard_btn = QPushButton("📊  Gerar Dashboard")
        self.dashboard_btn.setObjectName("secondary")
        self.dashboard_btn.clicked.connect(self.generate_dashboard)
        self.dashboard_btn.setEnabled(False)
        self.export_btn = QPushButton("⬇  Exportar XLSX")
        self.export_btn.setObjectName("success")
        self.export_btn.clicked.connect(self.export_xlsx)
        self.export_btn.setEnabled(False)
        buttons_row.addWidget(self.process_btn)
        buttons_row.addWidget(self.dashboard_btn)
        buttons_row.addWidget(self.export_btn)
        buttons_row.addStretch(1)
        actions_layout.addLayout(buttons_row)

        self.progress_label = QLabel("Aguardando processamento")
        self.progress_label.setObjectName("progressText")
        actions_layout.addWidget(self.progress_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        actions_layout.addWidget(self.progress_bar)
        outer.addWidget(actions_card)

        # --- Card: Resultados ---
        results_card, results_layout = make_card("📋  Resultados")
        columns = list(COLUMN_LABELS.keys())
        headers = [COLUMN_LABELS[c] for c in columns] + ["Status"]
        self.table = QTableWidget(0, len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.horizontalHeader().setDefaultSectionSize(140)
        self.table.horizontalHeader().setMinimumSectionSize(90)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        results_layout.addWidget(self.table)
        outer.addWidget(results_card, 1)

        # --- Card: Log ---
        log_card, log_layout = make_card("🖥️  Log de processamento")
        self.log_box = QTextEdit()
        self.log_box.setObjectName("logBox")
        self.log_box.setReadOnly(True)
        self.log_box.setFixedHeight(120)
        log_layout.addWidget(self.log_box)
        outer.addWidget(log_card)

        return tab

    def _log(self, message: str, level: str = "info"):
        ts = datetime.now().strftime("%H:%M")
        color = {"info": LOG_TEXT, "success": LOG_SUCCESS, "error": LOG_ERROR}.get(level, LOG_TEXT)
        first_line = message.splitlines()[0] if message else ""
        self.log_box.append(
            f'<span style="color:{LOG_TIMESTAMP}">{ts}</span> '
            f'<span style="color:{color}">{first_line}</span>'
        )
        bar = self.log_box.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _set_progress_state(self, state: str):
        self.progress_label.setProperty("state", state)
        self.progress_label.style().unpolish(self.progress_label)
        self.progress_label.style().polish(self.progress_label)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Selecione a pasta com as imagens")
        if folder:
            self.folder_edit.setText(folder)

    def process_folder(self):
        folder_text = self.folder_edit.text().strip()
        if not folder_text:
            QMessageBox.warning(self, "Aviso", "Selecione uma pasta primeiro.")
            return
        folder = Path(folder_text)
        if not folder.is_dir():
            QMessageBox.warning(self, "Aviso", "Pasta inválida.")
            return

        files = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMAGE_EXTENSIONS)
        if not files:
            QMessageBox.information(self, "Info", "Nenhuma imagem encontrada nessa pasta.")
            return

        self.rows.clear()
        self.table.setRowCount(0)
        self.log_box.clear()
        self.progress_bar.setMaximum(len(files))
        self.progress_bar.setValue(0)
        self._set_progress_state("")
        self.progress_label.setText(f"Processando... 0% • 0 de {len(files)}")
        self.process_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        self.dashboard_btn.setEnabled(False)

        self.thread = QThread()
        self.worker = ExtractionWorker(files)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self.on_progress)
        self.worker.row_done.connect(self.on_row_done)
        self.worker.log.connect(self.on_log)
        self.worker.finished.connect(self.on_finished)
        self.worker.finished.connect(self.thread.quit)
        self.thread.start()

    def on_progress(self, current: int, total: int, filename: str):
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(current)
        pct = int(current / total * 100) if total else 0
        self.progress_label.setText(f"Processando... {pct}% • Lendo {filename} ({current} de {total})")
        self._log(f"[{current}/{total}] Processando {filename}...")

    def on_row_done(self, row: dict):
        self.rows.append(row)
        r = self.table.rowCount()
        self.table.insertRow(r)
        columns = list(COLUMN_LABELS.keys())
        for c, key in enumerate(columns):
            value = row.get(key)
            self.table.setItem(r, c, QTableWidgetItem("" if value is None else str(value)))
        status_item = QTableWidgetItem(_row_status(row))
        status_item.setTextAlignment(Qt.AlignCenter)
        self.table.setItem(r, len(columns), status_item)

    def on_log(self, message: str):
        self._log(message, level="error")

    def on_finished(self):
        self.process_btn.setEnabled(True)
        self.export_btn.setEnabled(bool(self.rows))
        self.dashboard_btn.setEnabled(bool(self.rows))
        self.progress_label.setText(f"Concluído {STATUS_OK} • {len(self.rows)} arquivo(s) processado(s)")
        self._set_progress_state("success")
        self._log("Processamento concluído.", level="success")
        self.table.resizeColumnsToContents()
        self.generate_dashboard()

    def generate_dashboard(self):
        self.dashboard_panel.refresh(self.rows)
        self.tabs.setCurrentWidget(self.dashboard_panel)

    def export_xlsx(self):
        if not self.rows:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Salvar planilha", "base_dashboards.xlsx", "Excel (*.xlsx)")
        if not path:
            return
        columns = list(COLUMN_LABELS.keys())
        df = pd.DataFrame(self.rows, columns=columns)
        df.rename(columns=COLUMN_LABELS, inplace=True)
        try:
            df.to_excel(path, index=False, sheet_name="Resumo")
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Erro ao salvar", str(exc))
            return
        self._log(f"Planilha exportada em {path}", level="success")
        QMessageBox.information(self, "Sucesso", f"Planilha salva em:\n{path}")


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
