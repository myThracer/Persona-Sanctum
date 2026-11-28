import csv
import os
import shutil
import tkinter as tk
from tkinter import filedialog
import pymupdf

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
csv_folder = os.path.join(SCRIPT_DIR, "layout_csv")
if not os.path.isdir(csv_folder):
    csv_folder = SCRIPT_DIR

root = tk.Tk()
root.withdraw()
root.attributes("-topmost", True)

# Step 1: Select the edited PDF from PdfCraft
PDF_PATH = filedialog.askopenfilename(
    title="Step 1: Select Edited PDF to Sync Changes FROM",
    initialdir=os.path.dirname(SCRIPT_DIR),
    filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
)
if not PDF_PATH:
    print("Canceled: No PDF selected.")
    raise SystemExit

# Step 2: Select the target Layout CSV to update
CSV_PATH = filedialog.askopenfilename(
    title="Step 2: Select Target Layout CSV to Update (e.g., 2024_Template_v8.csv)",
    initialdir=csv_folder,
    filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
)
if not CSV_PATH:
    print("Canceled: No CSV selected.")
    raise SystemExit

backup_path = os.path.splitext(CSV_PATH) + "_presync_backup.csv"
shutil.copyfile(CSV_PATH, backup_path)

align_to_str = {0: "left", 1: "center", 2: "right"}

# Read live widget properties from the selected PDF
doc = pymupdf.open(PDF_PATH)
pdf_fields = {}

for page in doc:
    for w in page.widgets():
        fname = (w.field_name or "").split(".", 1)[-1].strip()
        if not fname:
            continue
        is_cb = (w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX)
        q_type, q_val = doc.xref_get_key(w.xref, "Q")
        align_int = int(q_val) if (q_type == "int" and q_val.isdigit()) else 0

        pdf_fields[fname] = {
            "is_cb": is_cb,
            "x": round(w.rect.x0, 3),
            "y": round(w.rect.y0, 3),
            "width": round(w.rect.width, 3),
            "height": round(w.rect.height, 3),
            "font_size": round(w.text_fontsize, 2) if (w.text_fontsize is not None) else 0.0,
            "align": align_to_str.get(align_int, "left"),
        }

with open(CSV_PATH, mode="r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fieldnames = [fn.strip().lower() for fn in (reader.fieldnames or []) if fn is not None]
    rows = [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k is not None} for r in reader]

def num_differs(old_str, new_val):
    try:
        return abs(float(old_str) - float(new_val)) >= 0.005
    except ValueError:
        return True

updated_fields = set()
updated_cells = 0

for row in rows:
    fname = row.get("field_name", "")
    if fname not in pdf_fields:
        continue
    pf = pdf_fields[fname]

    # Sync geometry (x, y, width, height) whenever moved or resized by >= 0.005 pt
    for col in ("x", "y", "width", "height"):
        if num_differs(row.get(col, ""), pf[col]):
            row[col] = str(pf[col])
            updated_fields.add(fname)
            updated_cells += 1

    # Sync alignment and explicit (non-Auto) font size for text fields
    if not pf["is_cb"]:
        if row.get("align", "").lower() != pf["align"]:
            row["align"] = pf["align"]
            updated_fields.add(fname)
            updated_cells += 1

        try:
            csv_fs = float(row.get("font_size") or 0.0)
        except ValueError:
            csv_fs = 0.0

        # Preserve Auto (0.0) in CSV; only sync explicit font size changes
        if csv_fs > 0.0 and pf["font_size"] > 0.0 and abs(csv_fs - pf["font_size"]) >= 0.05:
            row["font_size"] = str(pf["font_size"])
            updated_fields.add(fname)
            updated_cells += 1

with open(CSV_PATH, mode="w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Done! Synced {updated_cells} changes across {len(updated_fields)} fields into {os.path.basename(CSV_PATH)}.")
print(f"Safety backup saved -> {os.path.basename(backup_path)}")
