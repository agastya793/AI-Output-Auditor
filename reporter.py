"""
Report generator: produces a color-coded Excel workbook with:
  Sheet 1 — Full Results (all 50 questions)
  Sheet 2 — Summary Dashboard (accuracy by category, overall score)
  Sheet 3 — Flagged Errors (only incorrect/partial answers)
"""

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, GradientFill
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.series import DataPoint
from collections import Counter
from datetime import datetime


# ── Colour palette ──────────────────────────────────────────────────────────
GREEN  = PatternFill("solid", fgColor="C6EFCE")   # Correct
RED    = PatternFill("solid", fgColor="FFC7CE")   # Incorrect
YELLOW = PatternFill("solid", fgColor="FFEB9C")   # Partial
GREY   = PatternFill("solid", fgColor="D9D9D9")   # Unverifiable
BLUE_H = PatternFill("solid", fgColor="1F4E79")   # Header background
LIGHT  = PatternFill("solid", fgColor="DEEAF1")   # Alternating row

VERDICT_FILL = {
    "Correct":      GREEN,
    "Incorrect":    RED,
    "Partial":      YELLOW,
    "Unverifiable": GREY,
}

WHITE_BOLD  = Font(name="Arial", bold=True, color="FFFFFF", size=11)
DARK_BOLD   = Font(name="Arial", bold=True, color="1F4E79", size=11)
NORMAL      = Font(name="Arial", size=10)
SMALL_GREY  = Font(name="Arial", size=9, color="595959")

THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT   = Alignment(horizontal="left",   vertical="center", wrap_text=True)


def _style_header_row(ws, row_num: int, col_count: int):
    for col in range(1, col_count + 1):
        cell = ws.cell(row=row_num, column=col)
        cell.fill   = BLUE_H
        cell.font   = WHITE_BOLD
        cell.border = BORDER
        cell.alignment = CENTER


def _auto_col_width(ws, min_w=10, max_w=60):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, min_w), max_w)


# ── Sheet 1: Full Results ────────────────────────────────────────────────────
def _write_results_sheet(wb, results: list):
    ws = wb.active
    ws.title = "Full Results"
    ws.freeze_panes = "A3"

    # Title row
    ws.merge_cells("A1:I1")
    title_cell = ws["A1"]
    title_cell.value = f"AI Output Audit Report  |  Generated: {datetime.now().strftime('%d %b %Y %H:%M')}"
    title_cell.font = Font(name="Arial", bold=True, size=13, color="1F4E79")
    title_cell.alignment = CENTER
    ws.row_dimensions[1].height = 24

    # Header
    headers = ["#", "Category", "Question", "AI Answer", "Verdict",
               "Confidence %", "Matched Keyword", "Auditor Notes", "Wikipedia Snippet"]
    for col, h in enumerate(headers, 1):
        ws.cell(row=2, column=col).value = h
    _style_header_row(ws, 2, len(headers))
    ws.row_dimensions[2].height = 20

    # Data rows
    for i, r in enumerate(results, 3):
        row_fill = LIGHT if i % 2 == 0 else PatternFill("solid", fgColor="FFFFFF")
        data = [
            r["id"], r["category"], r["question"], r["ai_answer"],
            r["verdict"], r["confidence"], r["matched_keyword"],
            r["notes"], r["wiki_snippet"],
        ]
        for col, val in enumerate(data, 1):
            cell = ws.cell(row=i, column=col, value=val)
            cell.border = BORDER
            cell.font   = NORMAL
            cell.fill   = row_fill
            cell.alignment = CENTER if col in (1, 2, 5, 6, 7) else LEFT

        # Override verdict cell colour
        verdict_cell = ws.cell(row=i, column=5)
        verdict_cell.fill = VERDICT_FILL.get(r["verdict"], GREY)
        verdict_cell.font = Font(name="Arial", bold=True, size=10)

    # Column widths
    widths = [4, 12, 45, 22, 14, 12, 18, 50, 55]
    for col, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = w

    # Row height for data rows
    for row in ws.iter_rows(min_row=3, max_row=2 + len(results)):
        ws.row_dimensions[row[0].row].height = 36


# ── Sheet 2: Summary Dashboard ───────────────────────────────────────────────
def _write_summary_sheet(wb, results: list):
    ws = wb.create_sheet("Summary Dashboard")

    total   = len(results)
    correct = sum(1 for r in results if r["verdict"] == "Correct")
    incorrect = sum(1 for r in results if r["verdict"] == "Incorrect")
    partial = sum(1 for r in results if r["verdict"] == "Partial")
    unverif = sum(1 for r in results if r["verdict"] == "Unverifiable")
    accuracy = round(correct / total * 100, 1) if total else 0

    # ── Overall stats block ──
    ws.merge_cells("A1:F1")
    ws["A1"].value = "AI Output Audit — Summary Dashboard"
    ws["A1"].font  = Font(name="Arial", bold=True, size=14, color="1F4E79")
    ws["A1"].alignment = CENTER
    ws.row_dimensions[1].height = 28

    stats = [
        ("Total Questions Audited", total),
        ("✅ Correct",              correct),
        ("❌ Incorrect",            incorrect),
        ("⚠️  Partial",              partial),
        ("🔍 Unverifiable",         unverif),
        ("Overall AI Accuracy",    f"{accuracy}%"),
    ]

    ws.row_dimensions[2].height = 6  # spacer
    for i, (label, value) in enumerate(stats, 3):
        ws.cell(row=i, column=1, value=label).font = Font(name="Arial", bold=True, size=11)
        ws.cell(row=i, column=1).alignment = LEFT
        val_cell = ws.cell(row=i, column=2, value=value)
        val_cell.font = Font(name="Arial", bold=True, size=13, color="1F4E79")
        val_cell.alignment = CENTER
        ws.row_dimensions[i].height = 22

    # Big accuracy score
    ws.merge_cells("D3:F8")
    acc_cell = ws["D3"]
    acc_cell.value = f"{accuracy}%\nAI Accuracy"
    fill_color = "C6EFCE" if accuracy >= 80 else ("FFEB9C" if accuracy >= 60 else "FFC7CE")
    acc_cell.fill = PatternFill("solid", fgColor=fill_color)
    acc_cell.font = Font(name="Arial", bold=True, size=28, color="1F4E79")
    acc_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    acc_cell.border = BORDER

    # ── Per-category table ──
    categories = sorted(set(r["category"] for r in results))
    cat_start  = 11

    ws.merge_cells(f"A{cat_start-1}:F{cat_start-1}")
    ws.cell(row=cat_start-1, column=1, value="Accuracy by Category").font = DARK_BOLD
    ws.cell(row=cat_start-1, column=1).alignment = CENTER

    cat_headers = ["Category", "Total", "Correct", "Incorrect", "Partial", "Accuracy %"]
    for col, h in enumerate(cat_headers, 1):
        ws.cell(row=cat_start, column=col, value=h)
    _style_header_row(ws, cat_start, len(cat_headers))

    cat_rows = []
    for row_i, cat in enumerate(categories, cat_start + 1):
        cat_results = [r for r in results if r["category"] == cat]
        c_total   = len(cat_results)
        c_correct = sum(1 for r in cat_results if r["verdict"] == "Correct")
        c_wrong   = sum(1 for r in cat_results if r["verdict"] == "Incorrect")
        c_partial = sum(1 for r in cat_results if r["verdict"] == "Partial")
        c_acc     = round(c_correct / c_total * 100, 1) if c_total else 0

        row_data = [cat, c_total, c_correct, c_wrong, c_partial, f"{c_acc}%"]
        for col, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_i, column=col, value=val)
            cell.font   = NORMAL
            cell.border = BORDER
            cell.alignment = CENTER if col > 1 else LEFT
        cat_rows.append((row_i, c_acc))
        ws.row_dimensions[row_i].height = 20

    # Colour accuracy cells
    for row_i, acc_val in cat_rows:
        cell = ws.cell(row=row_i, column=6)
        if acc_val >= 80:
            cell.fill = GREEN
        elif acc_val >= 60:
            cell.fill = YELLOW
        else:
            cell.fill = RED
        cell.font = Font(name="Arial", bold=True, size=10)

    # Column widths
    for col, w in enumerate([20, 8, 10, 12, 10, 12], 1):
        ws.column_dimensions[get_column_letter(col)].width = w


# ── Sheet 3: Flagged Errors ──────────────────────────────────────────────────
def _write_errors_sheet(wb, results: list):
    ws = wb.create_sheet("Flagged Errors")
    ws.freeze_panes = "A3"

    errors = [r for r in results if r["verdict"] in ("Incorrect", "Partial")]

    ws.merge_cells("A1:G1")
    ws["A1"].value = f"Flagged Errors & Partial Matches  ({len(errors)} issues found)"
    ws["A1"].font  = Font(name="Arial", bold=True, size=13, color="C00000")
    ws["A1"].alignment = CENTER
    ws.row_dimensions[1].height = 24

    headers = ["#", "Category", "Question", "AI Answer (WRONG)",
               "Verdict", "Expected Keyword", "Auditor Notes"]
    for col, h in enumerate(headers, 1):
        ws.cell(row=2, column=col, value=h)
    _style_header_row(ws, 2, len(headers))

    for i, r in enumerate(errors, 3):
        row_data = [
            r["id"], r["category"], r["question"], r["ai_answer"],
            r["verdict"], r["matched_keyword"], r["notes"],
        ]
        for col, val in enumerate(row_data, 1):
            cell = ws.cell(row=i, column=col, value=val)
            cell.font   = NORMAL
            cell.border = BORDER
            cell.alignment = CENTER if col in (1, 2, 5, 6) else LEFT

        ws.cell(row=i, column=5).fill = VERDICT_FILL.get(r["verdict"], GREY)
        ws.cell(row=i, column=5).font = Font(name="Arial", bold=True, size=10)
        ws.row_dimensions[i].height = 36

    widths = [4, 12, 45, 22, 12, 18, 55]
    for col, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = w


# ── Main export function ─────────────────────────────────────────────────────
def generate_report(results: list, output_path: str):
    """Generate the full Excel audit report."""
    from openpyxl import Workbook
    wb = Workbook()

    print("  → Writing Full Results sheet...")
    _write_results_sheet(wb, results)

    print("  → Writing Summary Dashboard sheet...")
    _write_summary_sheet(wb, results)

    print("  → Writing Flagged Errors sheet...")
    _write_errors_sheet(wb, results)

    wb.save(output_path)
    print(f"  ✅ Report saved: {output_path}")
    return output_path
