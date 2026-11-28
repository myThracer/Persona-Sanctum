import json
import os
import re
import tkinter as tk
from tkinter import filedialog
import pymupdf

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "snap_settings.json")
if not os.path.isfile(CONFIG_PATH):
    CONFIG_PATH = os.path.join(os.path.dirname(SCRIPT_DIR), "snap_settings.json")

FIELD_SIZE_RULES = {
    "Demographics 1": (8.0, 15.0),
    "Demographics 2-5": (8.5, 11.0),
    "HP": (10.0, 14.0),
    "Alignment": (8.5, 12.0),
    "Magic Item Attunement": (8.0, 11.0),
    "Attack": (8.0, 11.0),
    "Attack Notes": (7.5, 10.5),
    "Spell Table": (8.5, 11.0),
    "Spell Table Notes": (7.5, 10.5),
    "Notes 2Line": (7.5, 8.0),
}

FIELD_OFFSETS = {
    "Demographics 1": (3.15, 2.8),
    "Demographics 2-5": (3.15, 2.8),
    "HP": (3.275, 1.6),
    "Alignment": (3.15, 2.8),
    "Magic Item Attunement": (3.15, 2.8),
    "Attack": (3.15, 2.8),
    "Attack Notes 1Line": (3.5, 3.0),
    "Spell Table": (3.15, 2.8),
    "Spell Table Notes 1Line": (3.5, 3.0),
    "Notes 2Line": (-3.75, 2.0),
}

MULTILINE_SIZE_RULES = {
    "Class Features": (7.5, 10.0),
    "Species Traits": (7.5, 10.0),
    "Feats": (7.5, 10.0),
    "Appearance": (8.0, 10.5),
    "Backstory": (7.5, 10.0),
    "Languages": (8.0, 10.5),
    "Equipment": (7.5, 10.0),
    "Weapon Proficiencies": (7.5, 10.0),
    "Tool Proficiencies": (7.5, 10.0),
}

MULTILINE_FIELD_MAP = {
    "Species": "Species Traits",
    "Feats": "Feats",
    "Appearance": "Appearance",
    "Backstory": "Backstory",
    "Languages": "Languages",
    "Equipment": "Equipment",
    "Weapon Proficiencies": "Weapon Proficiencies",
    "Tool Proficiencies": "Tool Proficiencies",
}

FORMULA_FIELD_OFFSETS = {
    "LvL": [0.0, 0.0],
    "Proficiency Bonus": (0.0, 0.0),
    "Modifier1-6": (0.0, 0.0),
    "Skill1-24": (0.0, 0.0),
    "Initiative": (0.0, 0.0),
    "Passive Perception": (0.0, 0.0),
    "Spellcasting Modifier": (0.0, 0.0),
    "Spell Save DC": (0.0, 0.0),
    "Spell Attack Bonus": (0.0, 0.0),
    "Total Spell Slots1-9": (0.0, 0.0),
}

def get_formula_offset(fname):
    if fname in FORMULA_FIELD_OFFSETS:
        return FORMULA_FIELD_OFFSETS[fname]
    if fname.startswith("Modifier") and fname[8:].isdigit():
        return FORMULA_FIELD_OFFSETS.get("Modifier1-6", (0.0, 0.0))
    if fname.startswith("Skill") and fname[5:].isdigit():
        return FORMULA_FIELD_OFFSETS.get("Skill1-24", (0.0, 0.0))
    if fname.startswith("Total Spell Slots") and fname[17:].isdigit():
        return FORMULA_FIELD_OFFSETS.get("Total Spell Slots1-9", (0.0, 0.0))
    return None

FORMULA_FIELD_SIZE_RULES = {
    "LvL": 20.0,
    "Proficiency Bonus": 20.0,
    "Modifier1-6": 20.0,
    "Skill1-24": 12.0,
    "Initiative": 20.0,
    "Passive Perception": 18.0,
    "Spellcasting Ability": 14.0,
    "Spellcasting Modifier": 20.0,
    "Spell Save DC": 20.0,
    "Spell Attack Bonus": 20.0,
    "Total Spell Slots1-9": 12.0,
}


def get_formula_size(fname):
    if fname in FORMULA_FIELD_SIZE_RULES:
        return FORMULA_FIELD_SIZE_RULES[fname]
    if fname.startswith("Modifier") and fname[8:].isdigit():
        return FORMULA_FIELD_SIZE_RULES.get("Modifier1-6")
    if fname.startswith("Skill") and fname[5:].isdigit():
        return FORMULA_FIELD_SIZE_RULES.get("Skill1-24")
    if fname.startswith("Total Spell Slots") and fname[17:].isdigit():
        return FORMULA_FIELD_SIZE_RULES.get("Total Spell Slots1-9")
    return None

if os.path.isfile(CONFIG_PATH):
    with open(CONFIG_PATH, mode="r", encoding="utf-8-sig") as cf:
        cfg = json.load(cf)
    for k, v in cfg.get("FIELD_SIZE_RULES", {}).items():
        if isinstance(v, list) and len(v) == 2:
            lo, hi = v
            FIELD_SIZE_RULES[k] = (float(lo), float(hi))
    for k, v in cfg.get("FIELD_OFFSETS", {}).items():
        if isinstance(v, list) and len(v) == 2:
            off, pad = v
            FIELD_OFFSETS[k] = (float(off), float(pad))
    for k, v in cfg.get("MULTILINE_SIZE_RULES", {}).items():
        if isinstance(v, list) and len(v) == 2:
            lo, hi = v
            MULTILINE_SIZE_RULES[k] = (float(lo), float(hi))
    for k, v in cfg.get("FORMULA_FIELD_OFFSETS", {}).items():
        if isinstance(v, list) and len(v) == 2:
            dx, dy = v
            FORMULA_FIELD_OFFSETS[k] = (float(dx), float(dy))
    for k, v in cfg.get("FORMULA_FIELD_SIZE_RULES", {}).items():
        if isinstance(v, (int, float)):
            FORMULA_FIELD_SIZE_RULES[k] = float(v)
    print(f"Loaded settings from: {CONFIG_PATH}")
else:
    print(f"Warning: snap_settings.json not found at {CONFIG_PATH}; using built-in defaults.")

CENTERED_BADGE_FIELDS = {
    "AC1", "AC2", "Ability1", "Ability2", "Ability3", "Ability4",
    "Ability5", "Ability6", "Initiative", "LvL",
    "Modifier1", "Modifier2", "Modifier3", "Modifier4", "Modifier5", "Modifier6",
    "Passive Perception", "Proficiency Bonus", "Size", "Speed", "Spell Attack Bonus",
    "Spell Save DC", "Spellcasting Modifier",
}

ALWAYS_AUTOSIZE_PREFIXES = (
    "Magic Item Attunement ",
    "Attack",
    "Spell Table ",
    "Demographics 1",
    "Demographics 2",
    "Demographics 3",
    "Demographics 4",
    "Demographics 5",
    "HP1",
    "HP2",
    "Class1",
    "Class2",
    "Species",
    "Feats",
    "Weapon Proficiencies",
    "Tool Proficiencies",
    "Appearance",
    "Backstory",
    "Alignment",
    "Languages",
    "Equipment",
    "Spellcasting Ability",
)

def update_widget_preserve_q(doc, widget):
    q_type, q_val = doc.xref_get_key(widget.xref, "Q")
    if q_type == "int":
        widget.align = int(q_val)
    widget.update()
    if q_type == "int":
        doc.xref_set_key(widget.xref, "Q", q_val)

def find_printed_line_y(pix, scale, rect):
    x_start = max(0, int((rect.x0 + 3.0) * scale))
    x_end = min(pix.width - 1, int((rect.x1 - 3.0) * scale))
    if x_end <= x_start:
        return rect.y1

    y_min = max(0, int((rect.y1 - 6.0) * scale))
    y_max = min(pix.height - 1, int((rect.y1 + 6.0) * scale))
    samples, stride = pix.samples, pix.stride

    best_y = rect.y1
    lowest_avg = 255.0

    for y in range(y_min, y_max + 1):
        row_offset = y * stride
        dark_pixels = 0
        total_w = x_end - x_start
        for x in range(x_start, x_end):
            if samples[row_offset + x] < 180:
                dark_pixels += 1
        if dark_pixels >= total_w * 0.45:
            avg_val = sum(samples[row_offset + x] for x in range(x_start, x_end)) / total_w
            if avg_val < lowest_avg:
                lowest_avg = avg_val
                best_y = y / scale

    return best_y

def fit_single_line_font(text, max_width, min_pt, max_pt):
    if not text:
        return max_pt
    pt = max_pt
    while pt >= min_pt:
        if pymupdf.get_text_length(text, fontname="helv", fontsize=pt) <= max_width:
            return round(pt, 2)
        pt = round(pt - 0.25, 2)
    return min_pt

def wrap_text_lines(text, box_w, pt):
    avail_w = box_w - 4.0
    space_w = pymupdf.get_text_length(" ", fontname="helv", fontsize=pt)
    wrapped = []
    for p in (text.splitlines() or [text]):
        if p == "":
            wrapped.append("")
            continue
        words = p.split(" ")
        cur_line = ""
        cur_w = 0.0
        for w in words:
            ww = pymupdf.get_text_length(w, fontname="helv", fontsize=pt)
            if cur_w > 0 and cur_w + space_w + ww > avail_w:
                wrapped.append(cur_line)
                cur_line = w
                cur_w = ww
            else:
                cur_line = f"{cur_line} {w}" if cur_w > 0 else w
                cur_w = (cur_w + space_w + ww) if cur_w > 0 else ww
        wrapped.append(cur_line)
    return wrapped

def fit_multiline_font(text, box_w, box_h, min_pt=7.5, max_pt=8.0):
    if not text:
        return max_pt
    pt = max_pt
    while pt >= min_pt:
        lines = wrap_text_lines(text, box_w, pt)
        if len(lines) * (pt * 1.2) <= (box_h - 2.0):
            return round(pt, 2)
        pt = round(pt - 0.25, 2)
    return min_pt
def flow_class_columns(doc, w1, w2, min_pt, max_pt):
    v1 = (w1.field_value or "").strip()
    v2 = (w2.field_value or "").strip()
    if v1 and v2:
        combined = f"{v1}\n\n{v2}"
    else:
        combined = v1 or v2

    if not combined:
        w1.text_fontsize = max_pt
        w2.text_fontsize = max_pt
        update_widget_preserve_q(doc, w1)
        update_widget_preserve_q(doc, w2)
        return

    r1 = pymupdf.Rect(w1.rect)
    r2 = pymupdf.Rect(w2.rect)
    chosen_pt = min_pt
    chosen_lines = wrap_text_lines(combined, r1.width, min_pt)
    max_lines_col1 = max(1, int((r1.height - 2.0) // (min_pt * 1.2)))

    pt = max_pt
    while pt >= min_pt:
        lines = wrap_text_lines(combined, r1.width, pt)
        line_h = pt * 1.2
        cap1 = max(1, int((r1.height - 2.0) // line_h))
        cap2 = max(1, int((r2.height - 2.0) // line_h))
        if len(lines) <= cap1 + cap2:
            chosen_pt = round(pt, 2)
            chosen_lines = lines
            max_lines_col1 = cap1
            break
        pt = round(pt - 0.25, 2)

    col1_lines = chosen_lines[:max_lines_col1]
    col2_lines = chosen_lines[max_lines_col1:]
    while col2_lines and next(iter(col2_lines)) == "":
        col2_lines.pop(0)

    w1.field_flags |= pymupdf.PDF_TX_FIELD_IS_MULTILINE
    w2.field_flags |= pymupdf.PDF_TX_FIELD_IS_MULTILINE
    w1.field_value = "\n".join(col1_lines)
    w2.field_value = "\n".join(col2_lines)
    w1.text_fontsize = chosen_pt
    w2.text_fontsize = chosen_pt
    update_widget_preserve_q(doc, w1)
    update_widget_preserve_q(doc, w2)

def main():
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    pdf_paths = filedialog.askopenfilenames(
        title="Select Character PDF(s) to Snap to Printed Lines",
        filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
    )
    if not pdf_paths:
        print("Canceled: No PDF selected.")
        return

    scale = 4.0

    for pdf_path in pdf_paths:
        doc = pymupdf.open(pdf_path)
        snapped_count = 0

        for page in doc:
            pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY, annots=False)
            class_widgets = {}

            for widget in page.widgets():
                if widget.field_type != pymupdf.PDF_WIDGET_TYPE_TEXT:
                    continue

                fname = (widget.field_name or "").split(".", 1)[-1].strip()
                if fname in ("Class1", "Class2"):
                    class_widgets[fname] = widget
                    continue

                val = (widget.field_value or "").strip()
                rect = pymupdf.Rect(widget.rect)
                avail_w = rect.width - 4.0
                is_multiline = bool(widget.field_flags & pymupdf.PDF_TX_FIELD_IS_MULTILINE)

                f_off = get_formula_offset(fname)
                f_size = get_formula_size(fname)
                if f_off is not None or f_size is not None:
                    dx, dy = f_off if f_off is not None else (0.0, 0.0)
                    changed = False
                    if dx != 0.0 or dy != 0.0:
                        widget.rect = pymupdf.Rect(rect.x0 + dx, rect.y0 + dy, rect.x1 + dx, rect.y1 + dy)
                        changed = True
                    if f_size is not None and round(widget.text_fontsize, 2) != round(f_size, 2):
                        widget.text_fontsize = float(f_size)
                        changed = True
                    if changed:
                        update_widget_preserve_q(doc, widget)
                        snapped_count += 1
                    continue


                if fname in MULTILINE_FIELD_MAP:
                    ml_key = MULTILINE_FIELD_MAP[fname]
                    ml_min, ml_max = MULTILINE_SIZE_RULES[ml_key]
                    size = fit_multiline_font(val, rect.width, rect.height, min_pt=ml_min, max_pt=ml_max)
                    widget.text_fontsize = size
                    update_widget_preserve_q(doc, widget)
                    snapped_count += 1
                    continue

                size_key = None
                offset_key = None
                is_notes_col = False

                if fname == "Demographics 1":
                    size_key = offset_key = "Demographics 1"
                elif fname in ("Demographics 2", "Demographics 3", "Demographics 4", "Demographics 5"):
                    size_key = offset_key = "Demographics 2-5"
                elif fname in ("HP1", "HP2"):
                    size_key = offset_key = "HP"
                elif fname == "Alignment":
                    size_key = offset_key = "Alignment"
                elif fname.startswith("Magic Item Attunement "):
                    size_key = offset_key = "Magic Item Attunement"
                elif fname.startswith("Attack"):
                    num = int("".join(c for c in fname if c.isdigit()) or 0)
                    if num % 4 in (1, 2, 3):
                        size_key = offset_key = "Attack"
                    elif num % 4 == 0:
                        is_notes_col = True
                        size_key = "Attack Notes"
                        offset_key = "Attack Notes 1Line"
                elif fname.startswith("Spell Table "):
                    num = int("".join(c for c in fname if c.isdigit()) or 0)
                    if 1 <= num <= 150:
                        if num % 5 in (1, 2, 3, 4):
                            widget.field_flags &= ~pymupdf.PDF_TX_FIELD_IS_MULTILINE
                            is_multiline = False
                            size_key = offset_key = "Spell Table"
                        elif num % 5 == 0:
                            is_notes_col = True
                            size_key = "Spell Table Notes"
                            offset_key = "Spell Table Notes 1Line"

                if size_key is None:
                    continue

                min_pt, max_pt = FIELD_SIZE_RULES[size_key]

                if is_notes_col:
                    has_newline = ("\n" in val) or ("\r" in val)
                    fits_one_line = (not has_newline) and (
                        pymupdf.get_text_length(val, fontname="helv", fontsize=min_pt) <= avail_w
                    )

                    if fits_one_line:
                        widget.field_flags &= ~pymupdf.PDF_TX_FIELD_IS_MULTILINE
                        size = fit_single_line_font(val, avail_w, min_pt, max_pt)
                        line_y = find_printed_line_y(pix, scale, rect)
                        offset, height_pad = FIELD_OFFSETS[offset_key]
                        new_height = size + height_pad
                        new_y1 = line_y + offset
                        new_y0 = new_y1 - new_height
                        widget.rect = pymupdf.Rect(rect.x0, new_y0, rect.x1, new_y1)
                        widget.text_fontsize = size
                        update_widget_preserve_q(doc, widget)
                        snapped_count += 1
                    else:
                        widget.field_flags |= pymupdf.PDF_TX_FIELD_IS_MULTILINE
                        ml_min, ml_max = FIELD_SIZE_RULES["Notes 2Line"]
                        ml_offset, ml_pad = FIELD_OFFSETS["Notes 2Line"]
                        new_height = rect.height + ml_pad
                        new_y0 = rect.y0 + ml_offset
                        new_y1 = new_y0 + new_height
                        new_rect = pymupdf.Rect(rect.x0, new_y0, rect.x1, new_y1)
                        size = fit_multiline_font(val, new_rect.width, new_rect.height, min_pt=ml_min, max_pt=ml_max)
                        widget.rect = new_rect
                        widget.text_fontsize = size
                        update_widget_preserve_q(doc, widget)
                        snapped_count += 1
                    continue

                if not is_multiline:
                    size = fit_single_line_font(val, avail_w, min_pt, max_pt)
                    line_y = find_printed_line_y(pix, scale, rect)
                    offset, height_pad = FIELD_OFFSETS[offset_key]
                    new_height = size + height_pad
                    new_y1 = line_y + offset
                    new_y0 = new_y1 - new_height
                    widget.rect = pymupdf.Rect(rect.x0, new_y0, rect.x1, new_y1)
                    widget.text_fontsize = size
                    update_widget_preserve_q(doc, widget)
                    snapped_count += 1

            if "Class1" in class_widgets and "Class2" in class_widgets:
                cf_min, cf_max = MULTILINE_SIZE_RULES["Class Features"]
                flow_class_columns(doc, class_widgets["Class1"], class_widgets["Class2"], cf_min, cf_max)
                snapped_count += 2

        out_dir = os.path.dirname(pdf_path)
        stem = os.path.basename(pdf_path)[:-4]
        parts = stem.split(".")
        if len(parts) >= 3 and parts[-1].isdigit() and parts[-2].isdigit():
            prefix = ".".join(parts[:-1])
            snap_num = int(parts[-1]) + 1
        elif len(parts) == 2 and parts[-1].isdigit():
            prefix = stem
            snap_num = 1
        else:
            prefix = f"{stem}.0"
            snap_num = 1
        out_path = os.path.join(out_dir, f"{prefix}.{snap_num}.pdf")
        while os.path.exists(out_path):
            snap_num += 1
            out_path = os.path.join(out_dir, f"{prefix}.{snap_num}.pdf")

        doc.save(out_path)
        doc.close()
        print(f"Snapped {snapped_count} fields -> {os.path.basename(out_path)}")

if __name__ == "__main__":
    main()
