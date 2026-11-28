import csv
import math
import os
import re
import tkinter as tk
from tkinter import filedialog

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
csv_folder = os.path.join(SCRIPT_DIR, "layout_csv")
if not os.path.isdir(csv_folder):
    csv_folder = SCRIPT_DIR

root = tk.Tk()
root.withdraw()
root.attributes("-topmost", True)

# 1. Pick CSV A (Target / Reference Layout)
CSV_A = filedialog.askopenfilename(
    title="Step 1: Select CSV A (Target / Reference Layout)",
    initialdir=csv_folder,
    filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
)
if not CSV_A:
    print("Canceled: No CSV A selected.")
    raise SystemExit

# 2. Pick CSV B (Layout You Want to Update)
CSV_B = filedialog.askopenfilename(
    title="Step 2: Select CSV B (Layout to Check / Update)",
    initialdir=os.path.dirname(CSV_A),
    filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
)
if not CSV_B:
    print("Canceled: No CSV B selected.")
    raise SystemExit

def round_sig(val, sig=3):
    """Rounds a float to `sig` significant figures cleanly."""
    if val == 0 or not math.isfinite(val):
        return 0.0
    return round(val, sig - int(math.floor(math.log10(abs(val)))) - 1)

def format_sig(val, sig=3, signed=False):
    """Formats a float to 3 significant figures without scientific notation."""
    r = round_sig(val, sig)
    if r == 0:
        return "+0" if signed else "0"
    decimals = max(0, sig - int(math.floor(math.log10(abs(r)))) - 1)
    fmt = f"{{:{'+' if signed else ''}.{decimals}f}}"
    s = fmt.format(r)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s

def load_csv(path):
    with open(path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = [h.strip().lower() for h in (reader.fieldnames or []) if h is not None]
        rows = []
        for idx, raw_row in enumerate(reader, start=2):
            clean = {k.strip().lower(): (v or "").strip() for k, v in raw_row.items() if k is not None}
            clean["_excel_row"] = idx
            rows.append(clean)
    return headers, rows

def values_equal(val_a, val_b):
    if val_a == val_b:
        return True
    try:
        num_a = float(val_a)
        num_b = float(val_b)
        # Treat numbers equal if they match to 3 significant figures or within 0.005 pt
        return round_sig(num_a, 3) == round_sig(num_b, 3) or abs(num_b - num_a) < 0.005
    except ValueError:
        return False

def is_auto_font(row):
    fs = (row.get("font_size") or "").strip()
    if not fs:
        return False
    try:
        return float(fs) == 0.0
    except ValueError:
        return False

def natural_key(text):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", str(text))]

headers_a, rows_a = load_csv(CSV_A)
headers_b, rows_b = load_csv(CSV_B)

all_columns = list(dict.fromkeys(headers_a + headers_b))
compare_columns = [c for c in all_columns if c != "xref"]

def index_rows(rows):
    indexed = {}
    for i, r in enumerate(rows):
        key = r.get("field_name") or f"__row_{i}"
        indexed[key] = r
    return indexed

map_a = index_rows(rows_a)
map_b = index_rows(rows_b)

all_keys = list(dict.fromkeys(list(map_a.keys()) + list(map_b.keys())))
variances = []

for key in all_keys:
    in_a = key in map_a
    in_b = key in map_b

    if in_a and not in_b:
        row_num = map_a[key]["_excel_row"]
        variances.append({
            "column": "ENTIRE ROW",
            "field_name": key,
            "row_A": row_num,
            "row_B": "MISSING",
            "csv_A_value": "Present",
            "csv_B_value": "Deleted in B",
            "diff": "",
            "fix_B_to_A": "",
            "gridcraft_formula": "",
        })
        continue

    if in_b and not in_a:
        row_num = map_b[key]["_excel_row"]
        variances.append({
            "column": "ENTIRE ROW",
            "field_name": key,
            "row_A": "MISSING",
            "row_B": row_num,
            "csv_A_value": "Not in A",
            "csv_B_value": "Added in B",
            "diff": "",
            "fix_B_to_A": "",
            "gridcraft_formula": "",
        })
        continue

    ra = map_a[key]
    rb = map_b[key]

    row_has_auto = is_auto_font(ra) or is_auto_font(rb)
    is_single_line = (ra.get("multiline", "").lower() != "yes" and rb.get("multiline", "").lower() != "yes")

    for col in compare_columns:
        if row_has_auto and col in ("font_size", "height"):
            continue
        if row_has_auto and is_single_line and col == "y":
            continue

        va = ra.get(col, "")
        vb = rb.get(col, "")
        if not values_equal(va, vb):
            disp_a = va
            disp_b = vb
            diff_str = ""
            fix_str = ""
            formula_str = ""
            try:
                num_a = float(va)
                num_b = float(vb)
                delta = num_b - num_a
                correction = num_a - num_b

                disp_a = format_sig(num_a, 3, signed=False)
                disp_b = format_sig(num_b, 3, signed=False)
                diff_str = format_sig(delta, 3, signed=True)
                fix_str = format_sig(correction, 3, signed=True)
                formula_str = f"={disp_b}{fix_str}"
            except ValueError:
                pass

            variances.append({
                "column": col,
                "field_name": key,
                "row_A": ra["_excel_row"],
                "row_B": rb["_excel_row"],
                "csv_A_value": disp_a,
                "csv_B_value": disp_b,
                "diff": diff_str,
                "fix_B_to_A": fix_str,
                "gridcraft_formula": formula_str,
            })

variances.sort(key=lambda v: (v["column"].lower(), natural_key(v["field_name"])))

name_a = os.path.basename(CSV_A)
name_b = os.path.basename(CSV_B)

print("\n" + "=" * 112)
print(f"CSV COMPARISON (3 Sig Figs, Auto-Font Filtered):  A = {name_a}   vs.   B = {name_b}")
print("=" * 112)

if not variances:
    print("NO REAL VARIANCES FOUND! All fields match to 3 significant figures.")
else:
    header_fmt = "{:<12} | {:<22} | {:<6} | {:<6} | {:<12} | {:<12} | {:<8} | {:<9} | {:<16}"
    print(header_fmt.format("Column", "Field Name", "Row A", "Row B", "CSV A", "CSV B", "Diff", "Fix B->A", "Formula"))
    print("-" * 112)
    for v in variances:
        print(header_fmt.format(
            str(v["column"])[:12],
            str(v["field_name"])[:22],
            str(v["row_A"]),
            str(v["row_B"]),
            str(v["csv_A_value"])[:12],
            str(v["csv_B_value"])[:12],
            str(v["diff"])[:8],
            str(v["fix_B_to_A"])[:9],
            str(v["gridcraft_formula"])[:16],
        ))
    print("-" * 112)
    print(f"Total Real Variances Found: {len(variances)}")

    report_path = os.path.join(csv_folder, "csv_variance_report.csv")
    with open(report_path, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "column", "field_name", "row_A", "row_B",
                "csv_A_value", "csv_B_value", "diff", "fix_B_to_A", "gridcraft_formula"
            ],
        )
        writer.writeheader()
        writer.writerows(variances)
    print(f"Saved full spreadsheet report -> {report_path}\n")
