"""Paleta de cores e stylesheet (QSS) da aplicacao."""

NAVY = "#1E3A5F"
NAVY_HOVER = "#274A78"
ORANGE = "#F97316"
ORANGE_HOVER = "#E0630A"
GREEN = "#16A34A"
GREEN_HOVER = "#128A3E"
DANGER = "#DC2626"
WARNING = "#F59E0B"

BG = "#F4F6F8"
CARD_BG = "#FFFFFF"
BORDER = "#E2E5EB"
TEXT = "#374151"
TEXT_MUTED = "#6B7280"

LOG_BG = "#1E1E1E"
LOG_TEXT = "#D4D4D4"
LOG_TIMESTAMP = "#9CDCFE"
LOG_SUCCESS = "#4ADE80"
LOG_ERROR = "#F87171"

STYLESHEET = f"""
QMainWindow {{
    background-color: {BG};
}}
QWidget {{
    color: {TEXT};
    font-family: 'Segoe UI';
    font-size: 10pt;
    background-color: transparent;
}}

QFrame#header {{
    background-color: {NAVY};
}}
QLabel#headerIcon {{
    font-size: 22pt;
}}
QLabel#headerTitle {{
    color: white;
    font-size: 13pt;
    font-weight: 700;
}}
QLabel#headerSubtitle {{
    color: #C7D2E0;
    font-size: 8.5pt;
}}

QTabWidget::pane {{
    border: none;
    background: {BG};
    top: -1px;
}}
QTabBar::tab {{
    background: #E9EBF2;
    color: {TEXT_MUTED};
    padding: 10px 24px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 600;
}}
QTabBar::tab:selected {{
    background: {CARD_BG};
    color: {ORANGE};
    border-bottom: 3px solid {ORANGE};
}}
QTabBar::tab:hover:!selected {{
    background: #DEE1EA;
}}

/* --- Botoes --- */
QPushButton {{
    background-color: {ORANGE};
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 6px;
    font-weight: 600;
}}
QPushButton:hover {{ background-color: {ORANGE_HOVER}; }}
QPushButton:pressed {{ background-color: #C2530A; }}
QPushButton:disabled {{ background-color: rgba(249, 115, 22, 0.35); color: rgba(255, 255, 255, 0.75); }}

QPushButton#secondary {{ background-color: {NAVY}; }}
QPushButton#secondary:hover {{ background-color: {NAVY_HOVER}; }}
QPushButton#secondary:pressed {{ background-color: #14283F; }}
QPushButton#secondary:disabled {{ background-color: rgba(30, 58, 95, 0.35); color: rgba(255, 255, 255, 0.75); }}

QPushButton#success {{ background-color: {GREEN}; }}
QPushButton#success:hover {{ background-color: {GREEN_HOVER}; }}
QPushButton#success:pressed {{ background-color: #0E7536; }}
QPushButton#success:disabled {{ background-color: rgba(22, 163, 74, 0.35); color: rgba(255, 255, 255, 0.75); }}

QPushButton#ghost {{
    background-color: {CARD_BG};
    color: {NAVY};
    border: 1px solid {BORDER};
    font-weight: 600;
}}
QPushButton#ghost:hover {{ background-color: #EEF1F5; }}
QPushButton#ghost:disabled {{ color: {TEXT_MUTED}; background-color: #F7F8FA; }}

/* --- Campos --- */
QLineEdit {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 9px 10px;
    min-height: 22px;
    selection-background-color: {ORANGE};
}}
QLineEdit:focus {{ border: 1.5px solid {ORANGE}; }}

/* --- Tabela --- */
QTableWidget {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 8px;
    gridline-color: #EEF0F5;
    alternate-background-color: #FAFBFD;
    font-size: 10pt;
}}
QHeaderView::section {{
    background-color: {NAVY};
    color: white;
    padding: 9px 8px;
    border: none;
    font-weight: 600;
}}
QTableWidget::item {{ padding: 4px 6px; }}
QTableWidget::item:selected {{
    background-color: #FDE3D0;
    color: {TEXT};
}}
QTableWidget::item:hover {{
    background-color: #EFF3F8;
}}

/* --- Progresso --- */
QProgressBar {{
    border: none;
    border-radius: 7px;
    text-align: center;
    background: #E7EAF0;
    height: 14px;
    color: transparent;
}}
QProgressBar::chunk {{
    background-color: {ORANGE};
    border-radius: 7px;
}}

QLabel#progressText {{
    color: {TEXT_MUTED};
    font-size: 9pt;
    font-weight: 600;
}}
QLabel#progressText[state="success"] {{ color: {GREEN}; }}

/* --- Log --- */
QTextEdit#logBox {{
    background: {LOG_BG};
    color: {LOG_TEXT};
    border: 1px solid #33363D;
    border-radius: 8px;
    font-family: Consolas, 'Cascadia Mono', monospace;
    font-size: 9pt;
    padding: 6px;
}}

QScrollArea {{ border: none; background: transparent; }}

/* --- Cards --- */
QFrame#card {{
    background: {CARD_BG};
    border: 1px solid {BORDER};
    border-radius: 10px;
}}
QLabel#cardTitle {{
    font-size: 10.5pt;
    font-weight: 700;
    color: {NAVY};
}}
QLabel#cardValue {{
    font-size: 21pt;
    font-weight: 700;
    color: {NAVY};
}}
QLabel#cardLabel {{
    font-size: 9pt;
    color: {TEXT_MUTED};
    font-weight: 600;
}}

QLabel#sectionTitle {{
    font-size: 12pt;
    font-weight: 700;
    color: {NAVY};
}}
"""
