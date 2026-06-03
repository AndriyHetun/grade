from datetime import date
from io import BytesIO
from typing import Iterable

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.core.enums import (
    absence_type_label,
    contract_type_label,
    rank_abbr,
    status_label,
)
from app.models.absence import Absence
from app.models.personnel import Personnel


def _register_fonts() -> tuple[str, str]:
    """Зареєструвати Times New Roman (або метрично-сумісний Liberation Serif).

    Повертає (regular, bold). Якщо серифних шрифтів немає — відкат на DejaVu,
    де гарантовано є кирилиця, а в останню чергу на Helvetica.
    """
    candidates = [
        # справжній Times New Roman (ms core fonts), якщо встановлено
        ("/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman.ttf",
         "/usr/share/fonts/truetype/msttcorefonts/Times_New_Roman_Bold.ttf"),
        # Liberation Serif — метрично сумісний клон Times New Roman
        ("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"),
        # DejaVu Serif як резерв
        ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for reg, bold in candidates:
        try:
            pdfmetrics.registerFont(TTFont("Doc", reg))
            pdfmetrics.registerFont(TTFont("Doc-Bold", bold))
            return "Doc", "Doc-Bold"
        except Exception:
            continue
    return "Helvetica", "Helvetica-Bold"


FONT, FONT_BOLD = _register_fonts()

# Базовий розмір шрифта документа — 14 pt (стандарт для службових документів).
FONT_SIZE = 14

# Стилі клітинок таблиці. Загортання тексту в Paragraph змушує ReportLab
# переносити довгі значення в межах ширини колонки. Використовуємо стандартний
# перенос (по пробілах), а не "CJK" — інакше слова рвуться посеред і на новий
# рядок переноситься одна буква. Заголовок теж загортаємо, бо інакше довгі
# назви колонок виходять за межі.
CELL_STYLE = ParagraphStyle(
    "cell", fontName=FONT, fontSize=FONT_SIZE, leading=FONT_SIZE + 3
)
CELL_CENTER_STYLE = ParagraphStyle(
    "cell_center", parent=CELL_STYLE, alignment=1
)
HEADER_CELL_STYLE = ParagraphStyle(
    "hcell", fontName=FONT_BOLD, fontSize=FONT_SIZE, leading=FONT_SIZE + 3, alignment=1
)


def _wrap_rows(
    data: list[list],
    style: ParagraphStyle = CELL_STYLE,
    header_style: ParagraphStyle = HEADER_CELL_STYLE,
) -> list[list]:
    """Загорнути всі клітинки таблиці (заголовок і тіло) у Paragraph для переносу."""
    wrapped = [[Paragraph(str(c), header_style) for c in data[0]]]
    for row in data[1:]:
        wrapped.append([Paragraph(str(c), style) for c in row])
    return wrapped


def _styles():
    base = getSampleStyleSheet()
    title = ParagraphStyle(
        "title", parent=base["Title"], fontName=FONT_BOLD, fontSize=FONT_SIZE, alignment=1
    )
    h2 = ParagraphStyle(
        "h2", parent=base["Heading2"], fontName=FONT_BOLD, fontSize=FONT_SIZE
    )
    normal = ParagraphStyle("n", parent=base["Normal"], fontName=FONT, fontSize=FONT_SIZE)
    return title, h2, normal


def _bw_style(header_size: int = 10, body_size: int = 9, extra: list | None = None) -> TableStyle:
    """Чорно-біла таблиця: лише сітка й жирний заголовок, без заливки кольором."""
    cmds = [
        ("FONT", (0, 0), (-1, 0), FONT_BOLD, header_size),
        ("FONT", (0, 1), (-1, -1), FONT, body_size),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 1.2, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    if extra:
        cmds.extend(extra)
    return TableStyle(cmds)


def personnel_list_pdf(
    personnel: Iterable[Personnel],
    unit_name: str | None = None,
) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=landscape(A4),
        rightMargin=0.7 * cm,
        leftMargin=0.7 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )
    title_style, h2, normal = _styles()
    story = []

    title = "Список особового складу"
    if unit_name:
        title = f"{title} — {unit_name}"
    story.append(Paragraph(title, title_style))
    story.append(Paragraph(f"Дата формування: {date.today().strftime('%d.%m.%Y')}", normal))
    story.append(Spacer(1, 0.5 * cm))

    data = [["№", "Звання", "ПІБ", "Підрозділ", "Посада", "ВОС", "ШПК", "Статус", "Контракт до"]]
    by_status: dict[str, int] = {}
    for i, p in enumerate(personnel, 1):
        full = f"{p.last_name} {p.first_name} {p.middle_name or ''}".strip()
        unit_n = p.unit.name if p.unit else "—"
        position_n = p.position.title if p.position else "—"
        data.append(
            [
                str(i),
                p.rank.value,
                full,
                unit_n,
                position_n,
                p.vos_code or "—",
                p.shpk_code or "—",
                status_label(p.status.value),
                p.contract_end.strftime("%d.%m.%Y") if p.contract_end else "—",
            ]
        )
        label = status_label(p.status.value)
        by_status[label] = by_status.get(label, 0) + 1

    data = _wrap_rows(data)
    table = Table(data, repeatRows=1, colWidths=[
        1.3 * cm, 4.0 * cm, 4.2 * cm, 4.2 * cm, 3.1 * cm,
        2.0 * cm, 3.0 * cm, 3.5 * cm, 3.0 * cm,
    ])
    table.setStyle(_bw_style(10, 9, extra=[("ALIGN", (0, 0), (0, -1), "CENTER")]))
    story.append(table)
    story.append(Spacer(1, 0.7 * cm))

    story.append(Paragraph(f"Загальна кількість: {len(data) - 1}", h2))
    parts = ", ".join(f"{k}: {v}" for k, v in by_status.items())
    story.append(Paragraph(f"Розбивка за статусами: {parts}", normal))
    story.append(Spacer(1, 1.2 * cm))
    story.append(Paragraph("Начальник кадрового органу ____________________", normal))

    doc.build(story)
    return buf.getvalue()


def staffing_pdf(rows: list[dict]) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), rightMargin=0.7 * cm, leftMargin=0.7 * cm,
                            topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    title_style, h2, normal = _styles()
    story = [
        Paragraph("Звіт укомплектованості підрозділів", title_style),
        Paragraph(f"Дата: {date.today().strftime('%d.%m.%Y')}", normal),
        Spacer(1, 0.5 * cm),
    ]
    headers = ["Підрозділ", "Штат", "Факт", "Укомплектованість, %"]
    data = [[Paragraph(h, HEADER_CELL_STYLE) for h in headers]]
    for r in rows:
        data.append([
            Paragraph(r["unit_name"], CELL_CENTER_STYLE),
            Paragraph(str(r["staff_count"]), CELL_CENTER_STYLE),
            Paragraph(str(r["actual_count"]), CELL_CENTER_STYLE),
            Paragraph(f"{r['percent']:.1f}", CELL_CENTER_STYLE),
        ])
    table = Table(data, repeatRows=1, colWidths=[16.0 * cm, 3.5 * cm, 3.5 * cm, 5.0 * cm])
    table.setStyle(_bw_style(11, 10))
    story.append(table)
    doc.build(story)
    return buf.getvalue()


def absences_pdf(rows: Iterable[Absence], start: date, end: date) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), rightMargin=0.7 * cm,
                            leftMargin=0.7 * cm, topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    title_style, h2, normal = _styles()
    story = [
        Paragraph(f"Журнал відсутностей з {start.strftime('%d.%m.%Y')} по {end.strftime('%d.%m.%Y')}", title_style),
        Spacer(1, 0.5 * cm),
    ]
    data = [["№", "ПІБ", "Звання", "Підрозділ", "Тип", "Початок", "Кінець", "Підстава"]]
    for i, a in enumerate(rows, 1):
        p = a.personnel
        full = f"{p.last_name} {p.first_name} {p.middle_name or ''}".strip()
        data.append([
            str(i), full, rank_abbr(p.rank.value),
            p.unit.name if p.unit else "—",
            absence_type_label(a.type.value),
            a.start_date.strftime("%d.%m.%Y"),
            a.end_date.strftime("%d.%m.%Y"),
            a.reason or "—",
        ])
    data = _wrap_rows(data)
    table = Table(data, repeatRows=1, colWidths=[
        0.9 * cm, 5.5 * cm, 2.7 * cm, 5.3 * cm, 3.0 * cm, 2.4 * cm, 2.4 * cm, 6.0 * cm,
    ])
    table.setStyle(_bw_style(10, 9))
    story.append(table)
    doc.build(story)
    return buf.getvalue()


def stroyova_zapyska_pdf(rows: list[dict]) -> bytes:
    """
    Стройова записка — деталізована за статусами по кожному підрозділу.
    rows: [{unit_name, staff, actual, active, on_leave, detached, sick, training, vacant}]
    """
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=landscape(A4),
        rightMargin=0.7 * cm, leftMargin=0.7 * cm,
        topMargin=1.2 * cm, bottomMargin=1.2 * cm,
    )
    title_style, h2, normal = _styles()
    story = [
        Paragraph("Стройова записка", title_style),
        Paragraph(f"Станом на: {date.today().strftime('%d.%m.%Y')}", normal),
        Spacer(1, 0.4 * cm),
    ]
    headers = ["Підрозділ", "Штат", "Факт",
               "В наявн.", "Відпуст.", "Відрядж.", "Хворі", "Вакант."]
    data = [headers]
    totals = {k: 0 for k in ["staff", "actual", "active", "on_leave",
                             "detached", "sick", "vacant"]}
    for r in rows:
        data.append([
            r["unit_name"],
            r["staff"], r["actual"],
            r["active"], r["on_leave"], r["detached"], r["sick"],
            r["vacant"],
        ])
        for k in totals:
            totals[k] += r.get(k, 0)
    data.append([
        "РАЗОМ",
        totals["staff"], totals["actual"],
        totals["active"], totals["on_leave"], totals["detached"], totals["sick"],
        totals["vacant"],
    ])

    data = _wrap_rows(data)
    table = Table(data, repeatRows=1, colWidths=[
        11.5 * cm, 1.8 * cm, 1.8 * cm,
        2.5 * cm, 2.6 * cm, 2.8 * cm, 2.0 * cm, 2.5 * cm,
    ])
    table.setStyle(_bw_style(10, 9, extra=[
        ("FONT", (0, -1), (-1, -1), FONT_BOLD, 10),
        ("LINEABOVE", (0, -1), (-1, -1), 1.0, colors.black),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
    ]))
    story.append(table)
    story.append(Spacer(1, 1.0 * cm))
    story.append(Paragraph("Начальник штабу __________________", normal))
    doc.build(story)
    return buf.getvalue()


def leave_schedule_pdf(rows: list[dict], year: int) -> bytes:
    """
    Звід графік відпусток за підрозділи.
    rows: [{unit_name, personnel_name, rank, position, start_date, end_date, days, type, reason}]
    """
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), rightMargin=0.7 * cm,
                            leftMargin=0.7 * cm, topMargin=1.2 * cm, bottomMargin=1.2 * cm)
    title_style, h2, normal = _styles()
    story = [
        Paragraph(f"Зведений графік відпусток на {year} рік", title_style),
        Paragraph(f"Сформовано: {date.today().strftime('%d.%m.%Y')}", normal),
        Spacer(1, 0.4 * cm),
    ]
    headers = ["№", "Підрозділ", "Звання", "ПІБ", "Посада", "Тип", "Початок", "Кінець", "Днів"]
    data = [headers]
    for i, r in enumerate(rows, 1):
        data.append([
            str(i), r["unit_name"], r["rank"], r["personnel_name"],
            r["position"] or "—", absence_type_label(r["type"]),
            r["start_date"].strftime("%d.%m.%Y"),
            r["end_date"].strftime("%d.%m.%Y"),
            str(r["days"]),
        ])
    data = _wrap_rows(data)
    table = Table(data, repeatRows=1, colWidths=[
        1.2 * cm, 4.4 * cm, 3.5 * cm, 4.7 * cm, 4.2 * cm,
        2.6 * cm, 2.9 * cm, 2.9 * cm, 1.6 * cm,
    ])
    table.setStyle(_bw_style(10, 9))
    story.append(table)
    doc.build(story)
    return buf.getvalue()


def vacancies_pdf(rows: list[dict]) -> bytes:
    """
    Журнал вакантних посад.
    rows: [{unit_name, title, rank_min, rank_max, vacant_count, total_count}]
    """
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), rightMargin=0.7 * cm, leftMargin=0.7 * cm,
                            topMargin=1.2 * cm, bottomMargin=1.2 * cm)
    title_style, h2, normal = _styles()
    story = [
        Paragraph("Журнал вакантних посад", title_style),
        Paragraph(f"Дата: {date.today().strftime('%d.%m.%Y')}", normal),
        Spacer(1, 0.4 * cm),
    ]
    data = [["№", "Підрозділ", "Посада", "Звання (від — до)", "Всього", "Вакантно"]]
    total_vac = 0
    for i, r in enumerate(rows, 1):
        data.append([
            str(i), r["unit_name"], r["title"],
            f"{r['rank_min']} — {r['rank_max']}",
            str(r["total_count"]), str(r["vacant_count"]),
        ])
        total_vac += r["vacant_count"]

    data = _wrap_rows(data)
    table = Table(data, repeatRows=1, colWidths=[
        0.9 * cm, 6.8 * cm, 6.7 * cm, 6.5 * cm, 3.0 * cm, 3.5 * cm,
    ])
    table.setStyle(_bw_style(11, 10))
    story.append(table)
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(f"Усього вакантних місць: <b>{total_vac}</b>", h2))
    doc.build(story)
    return buf.getvalue()


def contracts_expiring_pdf(personnel: Iterable[Personnel], days: int) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), rightMargin=0.7 * cm, leftMargin=0.7 * cm,
                            topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    title_style, h2, normal = _styles()
    story = [
        Paragraph(f"Контракти що закінчуються найближчі {days} днів", title_style),
        Paragraph(f"Дата формування: {date.today().strftime('%d.%m.%Y')}", normal),
        Spacer(1, 0.5 * cm),
    ]
    data = [["№", "Звання", "ПІБ", "Підрозділ", "Тип контракту", "Закінчується"]]
    for i, p in enumerate(personnel, 1):
        full = f"{p.last_name} {p.first_name} {p.middle_name or ''}".strip()
        data.append([
            str(i), p.rank.value, full,
            p.unit.name if p.unit else "—",
            contract_type_label(p.contract_type.value) if p.contract_type else "—",
            p.contract_end.strftime("%d.%m.%Y") if p.contract_end else "—",
        ])
    data = _wrap_rows(data)
    table = Table(data, repeatRows=1, colWidths=[
        1.3 * cm, 4.5 * cm, 6.5 * cm, 6.6 * cm, 4.5 * cm, 3.8 * cm,
    ])
    table.setStyle(_bw_style(11, 10))
    story.append(table)
    doc.build(story)
    return buf.getvalue()
