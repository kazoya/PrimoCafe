# -*- coding: utf-8 -*-
"""Update contacts Excel column A and write outreach sheet (Vercel URL + phone)."""
from __future__ import annotations

from copy import copy
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

SRC = Path(r"C:\Belt\company_contacts_from_business_cards.xlsx")
OUTREACH = Path(r"C:\Belt\factory_projects_outreach.xlsx")

NO_WEB = "Not Found"

# company cell (col B) contains-key -> (project path, vercel url, prefer-phone-from-this-row)
PROJECTS: list[tuple[str, str, str]] = [
    ("Themar", r"C:\Factories\Themar", "https://themar-muqasa.vercel.app"),
    ("Ata Rabah", r"C:\Factories\AtaRabah", "https://atarabah-muqasa.vercel.app"),
    ("Digital Labels", r"C:\Factories\DigitalLabels", "https://digitallabels-muqasa.vercel.app"),
    ("TOP /", r"C:\Factories\Top", "https://top-jo-muqasa.vercel.app"),
    ("Jordina", r"C:\Factories\Jordina", "https://jordina-muqasa.vercel.app"),
    ("ICA Group", r"C:\Factories\ICA", "https://ica-jo-muqasa.vercel.app"),
    ("MOVETCO", r"C:\Factories\Movetco", "https://movetco-muqasa.vercel.app"),
    ("Al Riyadh", r"C:\Factories\RiyadhGrp", "https://riyadhgrp-muqasa.vercel.app"),
    ("Paradise Al Sham", r"C:\jitan_group", "https://jitan-group.vercel.app"),
    ("Bloom", r"C:\Factories\Bloom", "https://bloom-jo-muqasa.vercel.app"),
    ("HYPEX", r"C:\Factories\Hypex", "https://hypex-muqasa.vercel.app"),
    ("Al Marzooa Dairy", r"C:\thefarmdairy", "https://almazraa-dairy.vercel.app"),
    ("Al Farah", r"C:\Factories\AlFarah", "https://alfarah-muqasa.vercel.app"),
    ("Delta Plast", r"C:\Factories\Banoon", "https://banoon.vercel.app"),
    ("Tafaseel", r"C:\Factories\Tafaseel", "https://tafaseel-muqasa.vercel.app"),
    ("Wales", r"C:\Factories\Wales", "https://wales-jo-muqasa.vercel.app"),
    ("National Paints", r"C:\Factories\NationalPaints", "https://nationalpaints-muqasa.vercel.app"),
    ("الزيتونة", r"C:\Factories\AbdulGroup", "https://abdulgroup-muqasa.vercel.app"),
    ("Elite Glass", r"C:\Factories\EliteGlass", "https://eliteglass-muqasa.vercel.app"),
    ("Universal Gas", r"C:\Factories\UniversalJordan", "https://universaljordan-muqasa.vercel.app"),
    ("New Al Fajr", r"C:\Factories\AlFajr", "https://alfajr-muqasa.vercel.app"),
    ("Al Faiha", r"C:\Factories\AlFaiha", "https://alfaiha-muqasa.vercel.app"),
    ("VIP Armouring", r"C:\Factories\VipArmouring", "https://viparmouring-muqasa.vercel.app"),
    ("jopack", r"C:\Factories\Jopack", "https://jopack-muqasa.vercel.app"),
    ("Beauty Secrets", r"C:\Factories\BeautySecrets", "https://beautysecrets-muqasa.vercel.app"),
    ("Al Khudari", r"C:\Factories\Khudari", "https://khudari-muqasa.vercel.app"),
    ("Al Majarra", r"C:\almajjarra", "https://almajjarra.vercel.app"),
    ("Tello", r"C:\Factories\TelloSocks", "https://tellosocks-muqasa.vercel.app"),
    ("Point Comfort", r"C:\Factories\PointComfort", "https://pointcomfort-muqasa.vercel.app"),
    ("Nour Al Arab", r"C:\NoorPlasticFactory", "https://noor-al-arab.vercel.app"),
    ("GEPICO", r"C:\gepico", "https://gepico.vercel.app"),
    ("Al Mazraa Dairy", r"C:\thefarmdairy", "https://almazraa-dairy.vercel.app"),
    ("belt", r"C:\Belt", ""),
    ("eSolution", r"C:\esolutionsv", "https://esolutionsv.vercel.app"),
    ("Rz.jo", r"c:\rz", "https://rz.vercel.app"),
]

# Unbuilt rows keep their website-confidence label in column A
# (Verified Website / Domain from Email / Not Found / Company page).
# Do not overwrite a non-empty column A. See classify_pending_websites.py.
NO_WEB_KEYS = [
    "Alnajoh",
    "Almadaweeh",
    "Primo Cafe",
    "Ard Al Ghithaa",
    "Hittin Machinery",
    "Jordan Modern Farms",
    "Madi Logistics",
    "Eisberg",
    "Al Jareere",
    "Kashi",
    "la'crima",
    "Antoine Choudhary",
    "Khaled Zamzam",
    "Almond",
    "Trans World Apparel",
]


def normalize_phone(raw) -> str:
    if raw is None:
        return ""
    s = str(raw).strip().replace("'", "").replace(" ", "").replace("-", "")
    if s.lower().startswith("www.") or "http" in s.lower():
        return ""
    digits = "".join(ch for ch in s if ch.isdigit())
    if not digits:
        return ""
    if digits.startswith("00962"):
        digits = digits[2:]
    if digits.startswith("962"):
        return "+" + digits
    if digits.startswith("0") and len(digits) >= 9:
        return "+962" + digits[1:]
    if len(digits) == 9 and digits.startswith("7"):
        return "+962" + digits
    if len(digits) == 8 and digits.startswith("6"):
        return "+962" + digits
    return "+" + digits if not s.startswith("+") else "+" + digits


def pick_phone(cell_e, cell_f) -> str:
    first = normalize_phone(cell_e)
    second = normalize_phone(cell_f)

    def is_mobile(p: str) -> bool:
        return p.replace("+", "").startswith("9627")

    if is_mobile(first):
        return first
    if is_mobile(second):
        return second
    return first or second


def match_project(company: str) -> tuple[str, str] | None:
    if not company:
        return None
    for key, path, url in PROJECTS:
        if key.lower() in company.lower() or key in company:
            return path, url
    return None


def match_no_web(company: str) -> bool:
    if not company:
        return False
    for key in NO_WEB_KEYS:
        if key.lower() in company.lower() or key in company:
            return True
    return False


def main() -> None:
    wb = load_workbook(SRC)
    ws = wb[wb.sheetnames[0]]
    outreach_rows: list[tuple[str, str, str, str]] = []
    seen_url_phone: set[tuple[str, str]] = set()

    for r in range(5, ws.max_row + 1):
        company = (ws.cell(r, 2).value or "")
        company_s = str(company).strip()
        if not company_s:
            continue
        existing = ws.cell(r, 1).value
        existing_s = str(existing).strip() if existing else ""
        phone = pick_phone(ws.cell(r, 5).value, ws.cell(r, 6).value)
        hit = match_project(company_s)
        if hit:
            path, url = hit
            if not existing_s:
                ws.cell(r, 1).value = path
            final_path = existing_s or path
            if url:
                key = (url, phone)
                if key not in seen_url_phone:
                    seen_url_phone.add(key)
                    outreach_rows.append((url, phone, company_s, final_path))
            continue
        if match_no_web(company_s):
            if not existing_s:
                ws.cell(r, 1).value = NO_WEB
            continue
        if not existing_s:
            ws.cell(r, 1).value = NO_WEB

    wb.save(SRC)

    out = Workbook()
    ows = out.active
    ows.title = "مراسلة"
    headers = ["رابط فيرسيل", "الهاتف", "الشركة", "مجلد المشروع"]
    head_fill = PatternFill("solid", fgColor="1E3A5F")
    head_font = Font(name="Calibri", bold=True, color="FFFFFF")
    for i, h in enumerate(headers, 1):
        cell = ows.cell(1, i, h)
        cell.fill = head_fill
        cell.font = head_font
        cell.alignment = Alignment(horizontal="right")
    for i, (url, phone, company, path) in enumerate(outreach_rows, 2):
        ows.cell(i, 1, url)
        ows.cell(i, 2, phone)
        ows.cell(i, 3, company)
        ows.cell(i, 4, path)
        ows.cell(i, 1).hyperlink = url
        ows.cell(i, 1).font = Font(name="Calibri", color="0563C1", underline="single")
    ows.sheet_view.rightToLeft = True
    widths = [42, 22, 48, 42]
    for i, w in enumerate(widths, 1):
        ows.column_dimensions[get_column_letter(i)].width = w
    out.save(OUTREACH)
    print("updated", SRC)
    print("outreach", OUTREACH, "rows", len(outreach_rows))
    empty_a = 0
    for r in range(5, ws.max_row + 1):
        if ws.cell(r, 2).value and not ws.cell(r, 1).value:
            empty_a += 1
            print("STILL EMPTY", r, ws.cell(r, 2).value)
    print("empty_a", empty_a)


if __name__ == "__main__":
    main()
