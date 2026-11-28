import csv
import os
import tkinter as tk
from tkinter import filedialog
import pymupdf

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

root = tk.Tk()
root.withdraw()
root.attributes("-topmost", True)

PDF_PATH = filedialog.askopenfilename(
    title="Select PDF to Export Field Layout to CSV",
    initialdir=SCRIPT_DIR,
    filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
)

if not PDF_PATH:
    print("Canceled: No PDF selected.")
    raise SystemExit

# Save output CSV into layout_csv\ (or SCRIPT_DIR if layout_csv doesn't exist)
out_folder = os.path.join(SCRIPT_DIR, "layout_csv")
if not os.path.isdir(out_folder):
    out_folder = SCRIPT_DIR

pdf_base_name = os.path.splitext(os.path.basename(PDF_PATH))[0]
OUTPUT_CSV = os.path.join(out_folder, f"{pdf_base_name}.csv")

align_to_str = {
    0: "left",
    1: "center",
    2: "right",
}

doc = pymupdf.open(PDF_PATH)
rows = []
tab_index = 1

for page_num, page in enumerate(doc, start=1):
    for w in page.widgets():
        is_cb = (w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX)
        ftype = "checkbox" if is_cb else "text"
        fname = (w.field_name or "").split(".", 1)[-1].strip()

        if is_cb:
            fsize = ""
            align = ""
            multiline = ""
        else:
            fsize = round(w.text_fontsize, 2) if w.text_fontsize is not None else 0
            q_type, q_val = doc.xref_get_key(w.xref, "Q")
            align_int = int(q_val) if (q_type == "int" and q_val.isdigit()) else 0
            align = align_to_str.get(align_int, "left")
            is_ml = bool(w.field_flags & pymupdf.PDF_TX_FIELD_IS_MULTILINE)
            multiline = "yes" if is_ml else "no"

        rows.append({
            "tab_order": tab_index,
            "page": page_num,
            "xref": w.xref,
            "field_name": fname,
            "type": ftype,
            "x": round(w.rect.x0, 3),
            "y": round(w.rect.y0, 3),
            "width": round(w.rect.width, 3),
            "height": round(w.rect.height, 3),
            "font_size": fsize,
            "align": align,
            "multiline": multiline,
        })
        tab_index += 1

fieldnames = [
    "tab_order", "page", "xref", "field_name", "type",
    "x", "y", "width", "height", "font_size", "align", "multiline"
]

with open(OUTPUT_CSV, mode="w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Done! Exported {len(rows)} fields from {os.path.basename(PDF_PATH)} -> {OUTPUT_CSV}")
