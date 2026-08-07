"""Extracao de dados estruturados a partir de imagens do dashboard LM Hub.

Estrategia:
- OCR via RapidOCR (retorna caixas delimitadoras + texto por linha).
- Campos "rotulo: valor" sao lidos via regex sobre o texto concatenado.
- Campos onde o numero fica ACIMA do rotulo (cards do topo) ou DENTRO de
  graficos de barra (modal Passeio/Moto) sao lidos por proximidade espacial
  entre as caixas do OCR.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Optional

from rapidocr_onnxruntime import RapidOCR

_engine: Optional[RapidOCR] = None


def get_engine() -> RapidOCR:
    global _engine
    if _engine is None:
        _engine = RapidOCR()
    return _engine


@dataclass
class Word:
    text: str
    cx: float
    cy: float
    x0: float
    x1: float
    y0: float
    y1: float


def run_ocr(image_path: str) -> list[Word]:
    engine = get_engine()
    result, _ = engine(str(image_path))
    words: list[Word] = []
    for box, text, _score in result or []:
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        words.append(
            Word(
                text=text.strip(),
                cx=sum(xs) / 4,
                cy=sum(ys) / 4,
                x0=min(xs),
                x1=max(xs),
                y0=min(ys),
                y1=max(ys),
            )
        )
    return words


NUMBER_RE = re.compile(r"^\d{1,3}(?:[.\s]\d{3})*(?:,\d+)?$|^\d+(?:,\d+)?$")
DATE_RE = re.compile(r"\d{2}/\d{2}/\d{4}")
TIME_RE = re.compile(r"\d{1,2}:\d{2}")


def parse_number(text: str) -> Optional[float]:
    """Converte numero em formato pt-BR ('3.914' ou '80') para float."""
    cleaned = re.sub(r"[^\d.,]", "", text)
    if not cleaned:
        return None
    cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def is_pure_number(text: str) -> bool:
    return bool(NUMBER_RE.match(text.strip()))


@dataclass
class DashboardData:
    arquivo: str = ""
    hub: str = ""
    ciclo: str = ""
    sorting_code: str = ""
    total_disponivel: Optional[float] = None
    total_roteirizado: Optional[float] = None
    total_lh: Optional[float] = None
    total_backlog: Optional[float] = None
    spr_geral: Optional[float] = None
    total_rotas: Optional[float] = None
    producao_data: str = ""
    expedicao_data: str = ""
    hora_inicial: str = ""
    hora_final: str = ""
    duracao: str = ""
    data_roteirizacao: str = ""
    intercept_erro_ordem: Optional[float] = None
    baixo_ado: Optional[float] = None
    cenario_pool: Optional[float] = None
    passeio_rotas: Optional[float] = None
    passeio_volume: Optional[float] = None
    passeio_spr: Optional[float] = None
    moto_rotas: Optional[float] = None
    moto_volume: Optional[float] = None
    moto_spr: Optional[float] = None

    @classmethod
    def columns(cls) -> list[str]:
        return [f.name for f in fields(cls)]


def _find_label(words: list[Word], pattern: str) -> Optional[Word]:
    rx = re.compile(pattern, re.IGNORECASE)
    for w in words:
        if rx.search(w.text):
            return w
    return None


def _number_above(words: list[Word], label: Word, x_tol: float = 120, max_up: float = 150) -> Optional[Word]:
    """Card do topo: numero grande fica acima do rotulo, mesma coluna."""
    candidates = [
        w
        for w in words
        if w is not label
        and is_pure_number(w.text)
        and abs(w.cx - label.cx) <= x_tol
        and label.y0 - max_up <= w.y1 <= label.y0
    ]
    if not candidates:
        return None
    return min(candidates, key=lambda w: label.y0 - w.y1)


def _value_same_line(words: list[Word], label: Word, value_re: re.Pattern, max_right: float = 400) -> Optional[str]:
    """Combina rotulo 'Campo: valor' na mesma caixa OU procura caixa vizinha a direita, mesma linha."""
    inline = value_re.search(label.text)
    if inline:
        return inline.group(0)
    candidates = [
        w
        for w in words
        if w is not label
        and value_re.search(w.text)
        and abs(w.cy - label.cy) <= (label.y1 - label.y0)
        and label.x1 <= w.x0 <= label.x1 + max_right
    ]
    if not candidates:
        return None
    best = min(candidates, key=lambda w: w.x0 - label.x1)
    m = value_re.search(best.text)
    return m.group(0) if m else None


def _numbers_in_column(words: list[Word], anchor: Word, y_min: float, y_max: float, x_tol: float = 90) -> list[Word]:
    return sorted(
        (
            w
            for w in words
            if is_pure_number(w.text)
            and abs(w.cx - anchor.cx) <= x_tol
            and y_min <= w.cy <= y_max
        ),
        key=lambda w: w.cy,
    )


SORTING_CODE_RE = re.compile(r"(?:HUB-)?\s*(L[A-Z]{1,3}-\d+)\s*$", re.IGNORECASE)
CICLO_RE = re.compile(r"(AM|PM)\s*(\d*)\s*$", re.IGNORECASE)


def _reconstruct_title_line(words: list[Word]) -> str:
    """Junta todas as caixas do OCR que estao na mesma linha do titulo
    (identificada pela caixa que contem 'Hub'), na ordem horizontal correta.

    Isso evita depender dos espacos que o OCR decidiu inserir entre as
    caixas, que variam de imagem para imagem.
    """
    anchor = _find_label(words, r"Hub")
    if anchor is None:
        return ""
    tol = max((anchor.y1 - anchor.y0) * 0.7, 8)
    line = sorted((w for w in words if abs(w.cy - anchor.cy) <= tol), key=lambda w: w.x0)
    return " ".join(w.text for w in line)


def _parse_title(title: str) -> tuple[str, str, str]:
    """Separa a linha do titulo em (hub, ciclo, sorting_code).

    Ex.: 'LM Hub_SC_Itajaí_Brilhante_02 PM1 LSC-21' -> (
        'LM Hub_SC_Itajaí_Brilhante_02', 'PM1', 'LSC-21'
    )
    Funciona tanto com espacos entre as partes quanto sem (o OCR e
    inconsistente nisso): o Sorting Code e o Ciclo sao reconhecidos pelo
    formato (nao pela posicao de espacos) e removidos a partir do final da
    string; o que sobra e o nome do hub. O prefixo literal 'HUB-' antes do
    sorting code, quando existe, e descartado.
    """
    rest = title.strip()

    sorting_code = ""
    m = SORTING_CODE_RE.search(rest)
    if m:
        sorting_code = m.group(1).upper()
        rest = rest[: m.start()].rstrip()

    ciclo = ""
    m = CICLO_RE.search(rest)
    if m:
        ciclo = (m.group(1) + m.group(2)).upper()
        rest = rest[: m.start()].rstrip()

    hub = re.sub(r"^(LM)\s*(Hub)", r"\1 \2", rest, flags=re.IGNORECASE).strip(" _")
    hub = re.sub(r"[_\s-]*SPX\s*$", "", hub, flags=re.IGNORECASE).strip(" _")
    return hub, ciclo, sorting_code


def extract(image_path: str) -> DashboardData:
    words = run_ocr(image_path)
    data = DashboardData(arquivo=Path(image_path).name)

    title_line = _reconstruct_title_line(words)
    if title_line:
        data.hub, data.ciclo, data.sorting_code = _parse_title(title_line)

    kpi_labels = {
        "total_disponivel": r"Total\s*dispon[ií]vel",
        "total_roteirizado": r"Total\s*roteirizado",
        "total_lh": r"Total\s*LH",
        "total_backlog": r"Total\s*backlog",
        "spr_geral": r"Spr\s*geral",
        "total_rotas": r"Total\s*rotas",
    }
    for field_name, pattern in kpi_labels.items():
        label = _find_label(words, pattern)
        if not label:
            continue
        num_word = _number_above(words, label)
        if num_word:
            setattr(data, field_name, parse_number(num_word.text))

    label = _find_label(words, r"Produ[çc][ãa]o:")
    if label:
        val = _value_same_line(words, label, DATE_RE)
        if val:
            data.producao_data = val

    label = _find_label(words, r"Expedi[çc][ãa]o:")
    if label:
        val = _value_same_line(words, label, DATE_RE)
        if val:
            data.expedicao_data = val

    label = _find_label(words, r"Hora\s*inicial:")
    if label:
        val = _value_same_line(words, label, TIME_RE)
        if val:
            data.hora_inicial = val

    label = _find_label(words, r"Hora\s*final:")
    if label:
        val = _value_same_line(words, label, TIME_RE)
        if val:
            data.hora_final = val

    hf_label = _find_label(words, r"Hora\s*final:")
    if hf_label:
        dur_candidates = [
            w
            for w in words
            if TIME_RE.fullmatch(w.text.strip())
            and w.x0 > hf_label.x1
            and abs(w.cy - hf_label.cy) <= (hf_label.y1 - hf_label.y0) * 3
        ]
        if dur_candidates:
            data.duracao = min(dur_candidates, key=lambda w: w.x0).text.strip()

    label = _find_label(words, r"Data\s*roteiriza[çc][ãa]o")
    if label:
        below = [
            w
            for w in words
            if DATE_RE.search(w.text)
            and abs(w.cx - label.cx) <= 200
            and label.y1 <= w.y0 <= label.y1 + 100
        ]
        if below:
            m = DATE_RE.search(min(below, key=lambda w: w.y0).text)
            if m:
                data.data_roteirizacao = m.group(0)

    label = _find_label(words, r"Intercept\s*/?\s*Erro\s*Ordem:?")
    if label:
        val = _value_same_line(words, label, re.compile(r"\d+"))
        if val:
            data.intercept_erro_ordem = parse_number(val)

    label = _find_label(words, r"Baixo\s*ADO:?")
    if label:
        val = _value_same_line(words, label, re.compile(r"\d+"))
        if val:
            data.baixo_ado = parse_number(val)

    label = _find_label(words, r"Cen[áa]rio\s*atual\s*do\s*pool")
    if label:
        below = [
            w
            for w in words
            if is_pure_number(w.text)
            and abs(w.cx - label.cx) <= 250
            and label.y1 <= w.y0 <= label.y1 + 100
        ]
        if below:
            data.cenario_pool = parse_number(min(below, key=lambda w: w.y0).text)

    _extract_modal(words, "PASSEIO", data, "passeio_rotas", "passeio_volume", "passeio_spr")
    _extract_modal(words, "MOTO", data, "moto_rotas", "moto_volume", "moto_spr")

    return data


def _extract_modal(words: list[Word], modal_name: str, data: DashboardData, rotas_field: str, volume_field: str, spr_field: str) -> None:
    rotas_title = _find_label(words, r"Rotas\s*Vs\s*SPR\s*por\s*modal")
    volume_title = _find_label(words, r"Volume\s*por\s*modal")

    modal_ticks_rotas = [w for w in words if w.text.strip().upper() == modal_name and rotas_title and w.cy > rotas_title.cy]
    if rotas_title and modal_ticks_rotas:
        tick = min(modal_ticks_rotas, key=lambda w: w.cy)
        col_numbers = _numbers_in_column(words, tick, rotas_title.cy, tick.y0)
        if len(col_numbers) >= 2:
            setattr(data, spr_field, parse_number(col_numbers[0].text))
            setattr(data, rotas_field, parse_number(col_numbers[-1].text))
        elif len(col_numbers) == 1:
            setattr(data, rotas_field, parse_number(col_numbers[0].text))

    modal_ticks_vol = [w for w in words if w.text.strip().upper() == modal_name and volume_title and w.cy > volume_title.cy]
    if volume_title and modal_ticks_vol:
        tick = min(modal_ticks_vol, key=lambda w: w.cy)
        col_numbers = _numbers_in_column(words, tick, volume_title.cy, tick.y0)
        if col_numbers:
            setattr(data, volume_field, parse_number(col_numbers[0].text))
