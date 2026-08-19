# -*- coding: utf-8 -*-
"""Replace lumped «لم اجد الويب» with Verified Website / Domain from Email / Not Found."""
from __future__ import annotations

from copy import copy
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

SRC = Path(r"C:\Belt\company_contacts_from_business_cards.xlsx")
OUTREACH = Path(r"C:\Belt\factory_projects_outreach.xlsx")

# company substring -> (col A status, url, arabic note)
PENDING: list[tuple[str, str, str, str]] = [
    (
        "Alnajoh",
        "Domain from Email",
        "https://alnajoh.com.jo",
        "مرجح جدًا من البريد @alnajoh.com.jo، لكن الموقع نفسه لم يستجب للفحص.",
    ),
    (
        "Almadaweeh",
        "Domain from Email",
        "https://almadaweeh-food.com",
        "مرجح جدًا من البريد، لكنه لم يستجب للفحص.",
    ),
    (
        "Primo Cafe",
        "Verified Website",
        "https://primo-cafe.com/",
        "مؤكد؛ الموقع يذكر Kamal Natsheh Est. ومنتجات القهوة والتعبئة. تأسست 2005 في المشروبات الساخنة والتعبئة.",
    ),
    (
        "Ard Al Ghithaa",
        "Domain from Email",
        "https://foodandjoe.com",
        "مرجح من البريد @foodandjoe.com، دون توثيق عام قوي يربط النطاق باسم الشركة.",
    ),
    (
        "Hittin Machinery",
        "Domain from Email",
        "https://hittinmachinery.com",
        "مرجح جدًا من البريد، لكن الموقع لم يستجب للفحص.",
    ),
    (
        "Jordan Modern Farms",
        "Domain from Email",
        "https://modernfarms.jo",
        "مرجح من info@modernfarms.jo؛ الشركة موثّقة باسم Jordan Modern Farms for Livestock Development.",
    ),
    (
        "Madi Logistics",
        "Not Found",
        "",
        "لم يُعثر على موقع رسمي موثوق بالاسم والبيانات المعطاة.",
    ),
    (
        "Eisberg",
        "Verified Website",
        "https://www.sujab.com",
        "Eisberg علامة لشركة Sujab Industrial Company، والحساب الرسمي يشير إلى sujab.com.",
    ),
    (
        "Al Jareere",
        "Not Found",
        "",
        "اسم ورقم هاتف فقط؛ لا مصنع/موقع رسمي بثقة.",
    ),
    (
        "Kashi",
        "Not Found",
        "",
        "اسم واسع والنتائج غير كافية. لا يُربط بـ Kasih دون تطابق مؤكد.",
    ),
    (
        "la'crima",
        "Company page (LinkedIn)",
        "https://www.linkedin.com/company/lacrima-middle-east",
        "Lacrima Middle East / Lacrima Dairy — المنطقة الحرة الزرقاء. لا موقع مصنع مستقل؛ صفحة LinkedIn (وFacebook).",
    ),
    (
        "Antoine Choudhary",
        "Not Found",
        "",
        "يبدو اسم الشخص لا اسم الشركة. لا ربط مؤكد بشركة أردنية.",
    ),
    (
        "Khaled Zamzam",
        "Not Found",
        "",
        "البريد Outlook عام؛ لا موقع شركة مؤكد من البطاقة.",
    ),
    (
        "Almond",
        "Not Found",
        "",
        "نطاق almond.com عام ولا يكفي لربط هذه الجهة بموقع مصنع.",
    ),
    (
        "Trans World Apparel",
        "Domain from Email",
        "https://transworldapparel.com",
        "مستنتج من البريد @transworldapparel.com. لم يُفحص الموقع في هذه الجولة.",
    ),
]


def match_pending(company: str) -> tuple[str, str, str] | None:
    for key, status, url, note in PENDING:
        if key.lower() in company.lower() or key in company:
            return status, url, note
    return None


def style_header(cell, fill: PatternFill) -> None:
    cell.fill = fill
    cell.font = Font(name="Calibri", bold=True, color="FFFFFF")
    cell.alignment = Alignment(horizontal="right", wrap_text=True, vertical="center")


def main() -> None:
    wb = load_workbook(SRC)
    ws = wb[wb.sheetnames[0]]

    if ws.cell(4, 12).value in (None, ""):
        ws.cell(4, 12).value = "الموقع"
        ws.cell(4, 13).value = "درجة الثقة"
    head_fill = PatternFill("solid", fgColor="1E3A5F")
    for col in (12, 13):
        style_header(ws.cell(4, col), head_fill)

    fills = {
        "Verified Website": PatternFill("solid", fgColor="C6EFCE"),
        "Domain from Email": PatternFill("solid", fgColor="FFEB9C"),
        "Not Found": PatternFill("solid", fgColor="FFC7CE"),
        "Company page (LinkedIn)": PatternFill("solid", fgColor="BDD7EE"),
    }
    thin = Border(
        left=Side(style="thin", color="D0D0D0"),
        right=Side(style="thin", color="D0D0D0"),
        top=Side(style="thin", color="D0D0D0"),
        bottom=Side(style="thin", color="D0D0D0"),
    )

    pending_rows: list[tuple[str, str, str, str, object, object]] = []

    for r in range(5, ws.max_row + 1):
        company = str(ws.cell(r, 2).value or "").strip()
        if not company:
            continue
        hit = match_pending(company)
        if not hit:
            continue
        status, url, note = hit
        a = str(ws.cell(r, 1).value or "").strip()
        if a.startswith("C:") or a.startswith("c:"):
            continue
        ws.cell(r, 1).value = status
        ws.cell(r, 1).fill = fills.get(status, PatternFill())
        ws.cell(r, 1).alignment = Alignment(wrap_text=True, vertical="center")
        ws.cell(r, 12).value = url or None
        if url:
            ws.cell(r, 12).hyperlink = url
            ws.cell(r, 12).font = Font(name="Calibri", color="0563C1", underline="single")
        ws.cell(r, 13).value = status
        ws.cell(r, 13).fill = fills.get(status, PatternFill())
        existing_note = str(ws.cell(r, 11).value or "").strip()
        if note not in existing_note:
            ws.cell(r, 11).value = (existing_note + " | " if existing_note else "") + note
            ws.cell(r, 11).alignment = Alignment(wrap_text=True, vertical="center")
        phone = ws.cell(r, 5).value
        phone2 = ws.cell(r, 6).value
        pending_rows.append((company, status, url, note, phone, phone2))

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["L"].width = 42
    ws.column_dimensions["M"].width = 26
    ws.column_dimensions["K"].width = 55

    if "مواقع غير المبنية" in wb.sheetnames:
        del wb["مواقع غير المبنية"]
    review = wb.create_sheet("مواقع غير المبنية", 1)
    review.sheet_view.rightToLeft = True
    headers = ["الشركة", "درجة الثقة", "الموقع", "الملاحظة", "الهاتف"]
    for i, h in enumerate(headers, 1):
        style_header(review.cell(1, i, h), head_fill)
    for i, (company, status, url, note, phone, phone2) in enumerate(pending_rows, 2):
        review.cell(i, 1, company)
        c = review.cell(i, 2, status)
        c.fill = fills.get(status, PatternFill())
        u = review.cell(i, 3, url or "—")
        if url:
            u.hyperlink = url
            u.font = Font(name="Calibri", color="0563C1", underline="single")
        review.cell(i, 4, note).alignment = Alignment(wrap_text=True)
        tel = str(phone or phone2 or "")
        review.cell(i, 5, tel)
        for col in range(1, 6):
            review.cell(i, col).border = thin
            review.cell(i, col).alignment = Alignment(wrap_text=True, vertical="center")
    for i, w in enumerate([42, 26, 42, 70, 22], 1):
        review.column_dimensions[get_column_letter(i)].width = w
    review.freeze_panes = "A2"
    review.row_dimensions[1].height = 22

    wb.save(SRC)

    if OUTREACH.exists():
        ob = load_workbook(OUTREACH)
        if "بدون منصة بعد" in ob.sheetnames:
            del ob["بدون منصة بعد"]
        ows = ob.create_sheet("بدون منصة بعد")
        ows.sheet_view.rightToLeft = True
        for i, h in enumerate(["الشركة", "درجة الثقة", "الموقع", "الهاتف", "الملاحظة"], 1):
            style_header(ows.cell(1, i, h), head_fill)
        for i, (company, status, url, note, phone, phone2) in enumerate(pending_rows, 2):
            ows.cell(i, 1, company)
            ows.cell(i, 2, status).fill = fills.get(status, PatternFill())
            u = ows.cell(i, 3, url or "—")
            if url:
                u.hyperlink = url
                u.font = Font(name="Calibri", color="0563C1", underline="single")
            ows.cell(i, 4, str(phone or phone2 or ""))
            ows.cell(i, 5, note).alignment = Alignment(wrap_text=True)
        for i, w in enumerate([42, 26, 42, 22, 70], 1):
            ows.column_dimensions[get_column_letter(i)].width = w
        ob.save(OUTREACH)

    print("updated", SRC)
    print("outreach sheet", OUTREACH)
    for company, status, url, *_ in pending_rows:
        print(f"  {status:28} {url or '—':40} {company}")


if __name__ == "__main__":
    main()
