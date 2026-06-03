from datetime import date
from io import BytesIO
from typing import Iterable

from openpyxl import Workbook
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.utils import get_column_letter

from app.core.enums import (
    absence_type_label,
    contract_type_label,
    rank_abbr,
    status_label,
)
from app.models.absence import Absence
from app.models.personnel import Personnel


# Чорно-білий стиль: Times New Roman 14, жирний заголовок без заливки,
# тонка чорна сітка по клітинках, перенос довгого тексту в межах колонки.
DOC_FONT = "Times New Roman"
HEADER_FONT = Font(name=DOC_FONT, bold=True, size=14)
BODY_FONT = Font(name=DOC_FONT, size=14)
TITLE_FONT = Font(name=DOC_FONT, bold=True, size=14)
TOTAL_FONT = Font(name=DOC_FONT, bold=True, size=14)
_thin = Side(style="thin", color="000000")
CELL_BORDER = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)


def _style_header(ws, row: int, ncols: int) -> None:
    for col in range(1, ncols + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = CELL_BORDER


def _border_body(ws, first_row: int, ncols: int) -> None:
    """Чорна сітка + Times New Roman 14 з переносом для всіх рядків даних."""
    for r in range(first_row, ws.max_row + 1):
        for col in range(1, ncols + 1):
            cell = ws.cell(row=r, column=col)
            cell.border = CELL_BORDER
            cell.font = BODY_FONT
            cell.alignment = Alignment(vertical="center", wrap_text=True)


def _autosize(ws, max_width: int = 60) -> None:
    for col_idx in range(1, ws.max_column + 1):
        letter = get_column_letter(col_idx)
        length = 0
        for cell in ws[letter]:
            # Об'єднані клітинки (MergedCell, напр. рядок заголовка) не мають
            # власного значення й ламають col_cells[0].column_letter.
            if isinstance(cell, MergedCell) or cell.value is None:
                continue
            length = max(length, len(str(cell.value)))
        ws.column_dimensions[letter].width = min(length + 2, max_width)


def personnel_list_xlsx(personnel: Iterable[Personnel], unit_name: str | None = None) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Особовий склад"

    title = "Список особового складу"
    if unit_name:
        title = f"{title} — {unit_name}"
    ws.append([title])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=9)
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.append([f"Дата формування: {date.today().strftime('%d.%m.%Y')}"])
    ws.append([])

    headers = ["№", "Звання", "ПІБ", "Підрозділ", "Посада", "ВОС", "ШПК", "Статус", "Контракт до"]
    ws.append(headers)
    header_row = ws.max_row
    _style_header(ws, header_row, len(headers))

    for i, p in enumerate(personnel, 1):
        full = f"{p.last_name} {p.first_name} {p.middle_name or ''}".strip()
        ws.append([
            i, p.rank.value, full,
            p.unit.name if p.unit else "—",
            p.position.title if p.position else "—",
            p.vos_code or "—",
            p.shpk_code or "—",
            status_label(p.status.value),
            p.contract_end.strftime("%d.%m.%Y") if p.contract_end else "—",
        ])

    _border_body(ws, header_row + 1, len(headers))
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    _autosize(ws)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def staffing_xlsx(rows: list[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Укомплектованість"
    ws.append(["Звіт укомплектованості підрозділів"])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=4)
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.append([])
    ws.append(["Підрозділ", "Штат", "Факт", "Укомплектованість, %"])
    header_row = ws.max_row
    _style_header(ws, header_row, 4)

    for r in rows:
        ws.append([r["unit_name"], r["staff_count"], r["actual_count"], round(r["percent"], 1)])

    _border_body(ws, header_row + 1, 4)
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    _autosize(ws)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def absences_xlsx(rows: Iterable[Absence], start: date, end: date) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Відсутності"
    ws.append([f"Журнал відсутностей з {start.strftime('%d.%m.%Y')} по {end.strftime('%d.%m.%Y')}"])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=8)
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.append([])
    headers = ["№", "ПІБ", "Звання", "Підрозділ", "Тип", "Початок", "Кінець", "Підстава"]
    ws.append(headers)
    header_row = ws.max_row
    _style_header(ws, header_row, len(headers))

    for i, a in enumerate(rows, 1):
        p = a.personnel
        full = f"{p.last_name} {p.first_name} {p.middle_name or ''}".strip()
        ws.append([
            i, full, rank_abbr(p.rank.value),
            p.unit.name if p.unit else "—",
            absence_type_label(a.type.value),
            a.start_date.strftime("%d.%m.%Y"),
            a.end_date.strftime("%d.%m.%Y"),
            a.reason or "—",
        ])

    _border_body(ws, header_row + 1, len(headers))
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    _autosize(ws)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def stroyova_zapyska_xlsx(rows: list[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Стройова записка"
    ws.append(["Стройова записка"])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=9)
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.append([f"Станом на: {date.today().strftime('%d.%m.%Y')}"])
    ws.append([])

    headers = ["Підрозділ", "Штат", "Факт",
               "В наявн.", "Відпуст.", "Відрядж.", "Хворі", "Вакант."]
    ws.append(headers)
    header_row = ws.max_row
    _style_header(ws, header_row, len(headers))

    totals = {k: 0 for k in ["staff", "actual", "active", "on_leave",
                             "detached", "sick", "vacant"]}
    for r in rows:
        ws.append([
            r["unit_name"],
            r["staff"], r["actual"],
            r["active"], r["on_leave"], r["detached"], r["sick"],
            r["vacant"],
        ])
        for k in totals:
            totals[k] += r.get(k, 0)

    ws.append([
        "РАЗОМ", totals["staff"], totals["actual"],
        totals["active"], totals["on_leave"], totals["detached"], totals["sick"],
        totals["vacant"],
    ])
    _border_body(ws, header_row + 1, len(headers))
    for col in range(1, len(headers) + 1):
        ws.cell(row=ws.max_row, column=col).font = TOTAL_FONT
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    _autosize(ws)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def leave_schedule_xlsx(rows: list[dict], year: int) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Графік відпусток"
    ws.append([f"Зведений графік відпусток на {year} рік"])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=9)
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.append([])

    headers = ["№", "Підрозділ", "Звання", "ПІБ", "Посада", "Тип", "Початок", "Кінець", "Днів"]
    ws.append(headers)
    header_row = ws.max_row
    _style_header(ws, header_row, len(headers))

    for i, r in enumerate(rows, 1):
        ws.append([
            i, r["unit_name"], r["rank"], r["personnel_name"],
            r["position"] or "—", absence_type_label(r["type"]),
            r["start_date"].strftime("%d.%m.%Y"),
            r["end_date"].strftime("%d.%m.%Y"),
            r["days"],
        ])

    _border_body(ws, header_row + 1, len(headers))
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    _autosize(ws)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def vacancies_xlsx(rows: list[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Вакансії"
    ws.append(["Журнал вакантних посад"])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=6)
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.append([f"Дата: {date.today().strftime('%d.%m.%Y')}"])
    ws.append([])

    headers = ["№", "Підрозділ", "Посада", "Звання (від — до)", "Всього", "Вакантно"]
    ws.append(headers)
    header_row = ws.max_row
    _style_header(ws, header_row, len(headers))

    total = 0
    for i, r in enumerate(rows, 1):
        ws.append([
            i, r["unit_name"], r["title"],
            f"{r['rank_min']} — {r['rank_max']}",
            r["total_count"], r["vacant_count"],
        ])
        total += r["vacant_count"]

    _border_body(ws, header_row + 1, len(headers))
    ws.append([])
    ws.append(["Усього вакантних:", "", "", "", "", total])
    for col in range(1, 7):
        ws.cell(row=ws.max_row, column=col).font = TOTAL_FONT

    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    _autosize(ws)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def contracts_expiring_xlsx(personnel: Iterable[Personnel], days: int) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Контракти"
    ws.append([f"Контракти що закінчуються найближчі {days} днів"])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=6)
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(horizontal="center")
    ws.append([])
    headers = ["№", "Звання", "ПІБ", "Підрозділ", "Тип контракту", "Закінчується"]
    ws.append(headers)
    header_row = ws.max_row
    _style_header(ws, header_row, len(headers))

    for i, p in enumerate(personnel, 1):
        full = f"{p.last_name} {p.first_name} {p.middle_name or ''}".strip()
        ws.append([
            i, p.rank.value, full,
            p.unit.name if p.unit else "—",
            contract_type_label(p.contract_type.value) if p.contract_type else "—",
            p.contract_end.strftime("%d.%m.%Y") if p.contract_end else "—",
        ])

    _border_body(ws, header_row + 1, len(headers))
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    _autosize(ws)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
