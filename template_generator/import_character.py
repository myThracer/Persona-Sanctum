import os
import re
import tkinter as tk
from tkinter import filedialog
import pymupdf

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SCRIPT_DIR)

def find_latest_template(prefix="2024_Template_v", subfolders=("", "templates", "_internal", "Template Versions")):
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)(?:_fillable)?\.pdf$", re.IGNORECASE)
    matches = []
    import sys
    exe_dir = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else SCRIPT_DIR
    bases = list(dict.fromkeys([SCRIPT_DIR, PARENT_DIR, exe_dir, os.path.join(exe_dir, "_internal"), os.path.dirname(exe_dir)]))
    for base in bases:
        for sub in subfolders:
            folder = os.path.join(base, sub) if sub else base
            if not os.path.isdir(folder):
                continue
            for name in os.listdir(folder):
                m = pattern.match(name)
                if m:
                    matches.append((int(m.group(1)), os.path.join(folder, name)))
    if not matches:
        raise FileNotFoundError(f"Could not find any {prefix}*.pdf templates.")
    best_ver, best_path = max(matches)
    return best_path

def build_versioned_output_path(char_pdf_path, template_pdf_path):
    out_dir = os.path.dirname(char_pdf_path)
    char_stem = os.path.basename(char_pdf_path)[:-4]
    tmpl_stem = os.path.basename(template_pdf_path)[:-4]

    t_match = re.search(r"_v(\d+)", tmpl_stem, re.IGNORECASE)
    tmpl_ver = t_match.group(1) if t_match else "1"

    c_match = re.search(r"^(.*?)_v(\d+)(?:\.(\d+))?(?:\.(\d+))?$", char_stem, re.IGNORECASE)
    if c_match:
        base_name = c_match.group(1)
        existing_major = c_match.group(2)
        existing_import = c_match.group(3)
        if existing_major == tmpl_ver:
            import_num = int(existing_import) + 1 if existing_import is not None else 1
        else:
            import_num = 1
    else:
        base_name = char_stem
        import_num = 1

    candidate = os.path.join(out_dir, f"{base_name}_v{tmpl_ver}.{import_num}.0.pdf")
    while os.path.exists(candidate):
        import_num += 1
        candidate = os.path.join(out_dir, f"{base_name}_v{tmpl_ver}.{import_num}.0.pdf")
    return candidate

BLANK_TEMPLATE = find_latest_template("2024_Template_v")
print(f"Auto-selected latest template: {BLANK_TEMPLATE}")

root = tk.Tk()
root.withdraw()
root.attributes("-topmost", True)

FILLED_PDF = filedialog.askopenfilename(
    title="Select Filled Character Sheet to Import Data From",
    initialdir=PARENT_DIR,
    filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")],
)

if not FILLED_PDF:
    print("Canceled: No character PDF selected.")
    raise SystemExit

OUTPUT_PDF = build_versioned_output_path(FILLED_PDF, BLANK_TEMPLATE)

MATCH_TOLERANCE = 35.0

CALCULATED_FIELDS = {
    "Proficiency Bonus",
    "Modifier1", "Modifier2", "Modifier3", "Modifier4", "Modifier5", "Modifier6",
    "Initiative",
    "Passive Perception",
    "Spellcasting Ability",
    "Spellcasting Modifier",
    "Spell Save DC",
    "Spell Attack Bonus",
    *{f"Skill{i}" for i in range(1, 25)},
    *{f"Total Spell Slots{i}" for i in range(1, 10)},
}

CALC_ORDER = [
    "Proficiency Bonus",
    *(f"Modifier{i}" for i in range(1, 7)),
    *(f"Skill{i}" for i in range(1, 25)),
    "Initiative", "Passive Perception",
    "Spellcasting Ability", "Spellcasting Modifier", "Spell Save DC", "Spell Attack Bonus",
    *(f"Total Spell Slots{s}" for s in range(1, 10)),
]
def is_checkbox_widget(doc, widget):
    if widget.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX:
        return True
    _, ft_val = doc.xref_get_key(widget.xref, "FT")
    if ft_val == "/Btn":
        return True
    _, ap_val = doc.xref_get_key(widget.xref, "AP")
    ap_str = ap_val or ""
    return ("/N" in ap_str and "/Off" in ap_str)

def is_checkbox_checked(doc, widget):
    val = widget.field_value
    if val not in (None, "", "Off", "/Off", False):
        return True
    _, v_val = doc.xref_get_key(widget.xref, "V")
    if v_val and v_val not in ("null", "/Off", "Off", "()"):
        return True
    _, as_val = doc.xref_get_key(widget.xref, "AS")
    if as_val and as_val not in ("null", "/Off", "Off"):
        return True
    return False
def apply_custom_checkbox_appearance(doc, widget):
    w = widget.rect.width
    h = widget.rect.height
    cx, cy = w / 2.0, h / 2.0
    fname = (widget.field_name or "").strip()

    if fname.startswith("Proficiency") and fname[11:].isdigit():
        r = min(w, h) * 0.34
        k = r * 0.55228475
        stream = (
            f"q 0 g "
            f"{cx + r:.3f} {cy:.3f} m "
            f"{cx + r:.3f} {cy + k:.3f} {cx + k:.3f} {cy + r:.3f} {cx:.3f} {cy + r:.3f} c "
            f"{cx - k:.3f} {cy + r:.3f} {cx - r:.3f} {cy + k:.3f} {cx - r:.3f} {cy:.3f} c "
            f"{cx - r:.3f} {cy - k:.3f} {cx - k:.3f} {cy - r:.3f} {cx:.3f} {cy - r:.3f} c "
            f"{cx + k:.3f} {cy - r:.3f} {cx + r:.3f} {cy - k:.3f} {cx + r:.3f} {cy:.3f} c "
            f"f Q"
        ).encode("ascii")
    else:
        r = min(w, h) * 0.42
        waist = r * 0.28
        stream = (
            f"q 0 g "
            f"{cx:.3f} {cy + r:.3f} m "
            f"{cx + waist:.3f} {cy + waist:.3f} l "
            f"{cx + r:.3f} {cy:.3f} l "
            f"{cx + waist:.3f} {cy - waist:.3f} l "
            f"{cx:.3f} {cy - r:.3f} l "
            f"{cx - waist:.3f} {cy - waist:.3f} l "
            f"{cx - r:.3f} {cy:.3f} l "
            f"{cx - waist:.3f} {cy + waist:.3f} l "
            f"h f Q"
        ).encode("ascii")

    ap_type, ap_val = doc.xref_get_key(widget.xref, "AP")
    if ap_type == "dict":
        m = re.search(r"/Yes\s+(\d+)\s+0\s+R", ap_val)
        if m:
            yes_xref = int(m.group(1))
            doc.update_stream(yes_xref, stream)

def _spell_cell_key(page_num, is_cb, fname, rect):
    if page_num == 1 and not is_cb and fname.startswith("Spell Table"):
        cy = (rect.y0 + rect.y1) / 2.0
        cx = (rect.x0 + rect.x1) / 2.0
        # Row 0..29 (row pitch ~19.73pt; Notes box sits ~4pt higher than Level/Name/Time/Range)
        adj_y = cy + (2.0 if cx > 280 else 0.0)
        row = max(0, min(29, round((adj_y - 184.5) / 19.73)))
        if cx < 35:
            col = "lvl"
        elif cx < 140:
            col = "name"
        elif cx < 185:
            col = "time"
        elif cx < 245:
            col = "range"
        else:
            col = "notes"
        return ("spell_cell", row, col)
    return None

def scan_flattened_page(src_page, tmpl_page, dst_doc, dst_page, calc_fields):
    scale = 3.0
    src_pix = src_page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY, annots=False)
    tmpl_pix = tmpl_page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY, annots=False)

    def _dark_ratio(pix, rect):
        r = pymupdf.Rect(rect.x0 + 1.0, rect.y0 + 1.0, rect.x1 - 1.0, rect.y1 - 1.0)
        x0, x1 = max(0, int(r.x0 * scale)), min(pix.width - 1, int(r.x1 * scale))
        y0, y1 = max(0, int(r.y0 * scale)), min(pix.height - 1, int(r.y1 * scale))
        if x1 <= x0 or y1 <= y0:
            return 0.0
        samples, stride = pix.samples, pix.stride
        dark, total = 0, (x1 - x0) * (y1 - y0)
        for y in range(y0, y1):
            row = y * stride
            for x in range(x0, x1):
                if samples[row + x] < 160:
                    dark += 1
        return dark / max(1, total)

    src_words = src_page.get_text('words')
    tmpl_words = tmpl_page.get_text('words')
    results = {}
    for dw in dst_page.widgets():
        fname = (dw.field_name or "").split(".", 1)[-1].strip()
        if not fname or fname in calc_fields:
            continue
        is_cb = is_checkbox_widget(dst_doc, dw)
        if is_cb:
            if (_dark_ratio(src_pix, dw.rect) - _dark_ratio(tmpl_pix, dw.rect)) > 0.14:
                results[(True, fname)] = {"is_cb": True, "val": True, "name": fname, "used": False}
        else:
            box = pymupdf.Rect(dw.rect.x0 - 2.0, dw.rect.y0 - 3.5, dw.rect.x1 + 2.0, dw.rect.y1 + 2.5)
            words = [w for w in src_words if box.contains(pymupdf.Point((w[0] + w[2]) / 2.0, (w[1] + w[3]) / 2.0))]
            tmpl_w = {w[4] for w in tmpl_words if box.contains(pymupdf.Point((w[0] + w[2]) / 2.0, (w[1] + w[3]) / 2.0))}
            words = [w for w in words if w[4] not in tmpl_w]
            if words:
                words.sort(key=lambda w: (round(w[1] / 5.0), w[0]))
                lines, cur_y, cur_line = [], None, []
                for w in words:
                    if cur_y is None or abs(w[1] - cur_y) <= 5.0:
                        cur_line.append(w[4])
                        if cur_y is None:
                            cur_y = w[1]
                    else:
                        lines.append(" ".join(cur_line))
                        cur_line, cur_y = [w[4]], w[1]
                if cur_line:
                    lines.append(" ".join(cur_line))
                raw_txt = "\n".join(lines).strip()
                if raw_txt:
                    results[(False, fname)] = {"is_cb": False, "val": raw_txt, "name": fname, "used": False}
    print(f"  -> Detected {len(results)} fields from flattened page")
    return results

src = pymupdf.open(FILLED_PDF)
dst = pymupdf.open(BLANK_TEMPLATE)
dst_pages = list(dst)

saved_scripts = {}
for page in dst_pages:
    for w in page.widgets():
        if w.field_name and w.script_calc:
            saved_scripts[w.field_name] = w.script_calc

catalog = dst.pdf_catalog()

copied_count = 0
cb_copied_count = 0

for page_num in range(min(len(src), len(dst_pages))):
    src_page = src[page_num]
    dst_page = dst_pages[page_num]

    src_items = []
    src_by_name = {}
    for sw in src_page.widgets():
        is_cb = is_checkbox_widget(src, sw)
        if is_cb:
            has_val = is_checkbox_checked(src, sw)
            val = True if has_val else False
        else:
            val = sw.field_value
            has_val = (val not in (None, ""))

        if has_val:
            cx = (sw.rect.x0 + sw.rect.x1) / 2
            cy = (sw.rect.y0 + sw.rect.y1) / 2
            clean_name = (sw.field_name or "").split(".", 1)[-1].strip()
            item = {
                "is_cb": is_cb,
                "cx": cx,
                "cy": cy,
                "val": val,
                "name": clean_name,
                "used": False,
            }
            src_items.append(item)
            sc_key = _spell_cell_key(page_num, is_cb, clean_name, sw.rect)
            if sc_key is not None:
                # Adjust source row index relative to first spell row (y~171.8 in WotC PDF vs ~184.5 in template)
                cy = (sw.rect.y0 + sw.rect.y1) / 2.0
                cx = (sw.rect.x0 + sw.rect.x1) / 2.0
                adj_y = cy + (2.0 if cx > 280 else 0.0)
                first_y = 178.0 if (src_page.first_widget and any((w.field_name or "").endswith("Spell Table 1") and w.rect.y0 < 178 for w in src_page.widgets())) else 190.5
                src_row = max(0, min(29, round((adj_y - first_y) / 19.73)))
                src_by_name[("spell_cell", src_row, sc_key[2])] = item
            elif clean_name:
                src_by_name[(is_cb, clean_name)] = item

    if not src_items:
        print(f"Page {page_num + 1}: No interactive widgets found — scanning flattened template geometry...")
        src_by_name = scan_flattened_page(src_page, dst_page, dst, dst_page, CALCULATED_FIELDS)
        src_items = list(src_by_name.values())

    for dw in dst_page.widgets():
        if dw.field_name in CALCULATED_FIELDS:
            continue

        dw_is_cb = is_checkbox_widget(dst, dw)
        matched_item = None

        dsc_key = _spell_cell_key(page_num, dw_is_cb, dw.field_name or "", dw.rect)
        if dsc_key is not None:
            matched_item = src_by_name.get(dsc_key)
        elif dw.field_name and (dw_is_cb, dw.field_name) in src_by_name:
            matched_item = src_by_name[(dw_is_cb, dw.field_name)]
        else:
            dcx = (dw.rect.x0 + dw.rect.x1) / 2
            dcy = (dw.rect.y0 + dw.rect.y1) / 2
            limit = 65.0 if (page_num == 1 and dcx > 400 and 560 <= dcy <= 680) else MATCH_TOLERANCE
            best_dist = limit

            for item in src_items:
                if item["used"] or item["is_cb"] != dw_is_cb or "cx" not in item:
                    continue
                dist = abs(item["cx"] - dcx) + abs(item["cy"] - dcy)
                if dist < best_dist:
                    best_dist = dist
                    matched_item = item

        if matched_item is not None:
            matched_item["used"] = True
            q_type, q_val = dst.xref_get_key(dw.xref, "Q")
            if dw_is_cb:
                dst.xref_set_key(dw.xref, "FT", "/Btn")
                dw = dst_page.load_widget(dw.xref)
                dw.field_value = dw.on_state()
                dw.update()
                apply_custom_checkbox_appearance(dst, dw)
                cb_copied_count += 1
            else:
                dw.text_font = "Helv"
                dw.field_value = str(matched_item["val"])
                if q_type == "int":
                    dw.align = int(q_val)
                dw.update()
            if q_type == "int":
                dst.xref_set_key(dw.xref, "Q", q_val)
            copied_count += 1
        elif dw_is_cb:
            apply_custom_checkbox_appearance(dst, dw)

    dst.xref_set_key(dst_page.xref, "Tabs", "/S")

vals = {}
checked_cbs = set()
for page in dst_pages:
    for w in page.widgets():
        if not w.field_name:
            continue
        if is_checkbox_widget(dst, w):
            if is_checkbox_checked(dst, w):
                checked_cbs.add(w.field_name)
        else:
            vals[w.field_name] = (w.field_value or "").strip()

calc_results = {}
try:
    lvl = int(float(vals.get("LvL", "")))
except ValueError:
    lvl = 0

pb = (lvl - 1) // 4 + 2 if lvl >= 1 else 0
if lvl >= 1:
    calc_results["Proficiency Bonus"] = f"+{pb}"

mods = {}
for i in range(1, 7):
    raw = vals.get(f"Ability{i}", "")
    try:
        m_val = (int(float(raw)) - 10) // 2
        mods[f"Modifier{i}"] = m_val
        calc_results[f"Modifier{i}"] = f"{'+' if m_val >= 0 else ''}{m_val}"
    except ValueError:
        pass

SKILL_DEFS = {
    "Skill1": ("Modifier1", "Proficiency1"),
    "Skill2": ("Modifier1", "Proficiency2"),
    "Skill3": ("Modifier2", "Proficiency3"),
    "Skill4": ("Modifier2", "Proficiency4"),
    "Skill5": ("Modifier2", "Proficiency5"),
    "Skill6": ("Modifier2", "Proficiency6"),
    "Skill7": ("Modifier3", "Proficiency7"),
    "Skill8": ("Modifier4", "Proficiency8"),
    "Skill9": ("Modifier4", "Proficiency9"),
    "Skill10": ("Modifier4", "Proficiency10"),
    "Skill11": ("Modifier4", "Proficiency11"),
    "Skill12": ("Modifier4", "Proficiency12"),
    "Skill13": ("Modifier4", "Proficiency13"),
    "Skill14": ("Modifier5", "Proficiency14"),
    "Skill15": ("Modifier5", "Proficiency15"),
    "Skill16": ("Modifier5", "Proficiency16"),
    "Skill17": ("Modifier5", "Proficiency17"),
    "Skill18": ("Modifier5", "Proficiency18"),
    "Skill19": ("Modifier5", "Proficiency19"),
    "Skill20": ("Modifier6", "Proficiency20"),
    "Skill21": ("Modifier6", "Proficiency21"),
    "Skill22": ("Modifier6", "Proficiency22"),
    "Skill23": ("Modifier6", "Proficiency23"),
    "Skill24": ("Modifier6", "Proficiency24"),
}

for sk, (m_key, cb_key) in SKILL_DEFS.items():
    if m_key in mods:
        tot = mods[m_key] + (pb if cb_key in checked_cbs else 0)
        calc_results[sk] = f"{'+' if tot >= 0 else ''}{tot}"

if "Modifier2" in calc_results:
    calc_results["Initiative"] = calc_results["Modifier2"]
if "Skill18" in calc_results:
    calc_results["Passive Perception"] = str(10 + int(calc_results["Skill18"]))

cls_text = f"{vals.get('Demographics 2', '')} {vals.get('Demographics 3', '')} {vals.get('Demographics 4', '')} {vals.get('Demographics 5', '')}".lower()
sc_ab_str = ""
if any(k in cls_text for k in ("artificer", "wizard", "eldritch knight", "arcane trickster")):
    sc_ab_str = "Intelligence"
elif any(k in cls_text for k in ("cleric", "druid", "ranger")):
    sc_ab_str = "Wisdom"
elif any(k in cls_text for k in ("bard", "paladin", "sorcerer", "warlock")):
    sc_ab_str = "Charisma"

if sc_ab_str:
    calc_results["Spellcasting Ability"] = sc_ab_str

ab_map = {"intelligence": "Modifier4", "wisdom": "Modifier5", "charisma": "Modifier6"}
if sc_ab_str.lower() in ab_map and ab_map[sc_ab_str.lower()] in mods:
    sm = mods[ab_map[sc_ab_str.lower()]]
    calc_results["Spellcasting Modifier"] = f"{'+' if sm >= 0 else ''}{sm}"
    calc_results["Spell Save DC"] = str(8 + pb + sm)
    sa = pb + sm
    calc_results["Spell Attack Bonus"] = f"{'+' if sa >= 0 else ''}{sa}"

FULL_SLOTS = (
    "0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|"
    "4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,1,0,0,0,0,0|4,3,3,2,0,0,0,0,0|4,3,3,3,1,0,0,0,0|"
    "4,3,3,3,2,0,0,0,0|4,3,3,3,2,1,0,0,0|4,3,3,3,2,1,0,0,0|4,3,3,3,2,1,1,0,0|4,3,3,3,2,1,1,0,0|"
    "4,3,3,3,2,1,1,1,0|4,3,3,3,2,1,1,1,0|4,3,3,3,3,1,1,1,1|4,3,3,3,3,2,1,1,1|4,3,3,3,3,2,2,1,1|"
    "4,3,3,3,3,2,2,2,1"
).split("|")

HALF_SLOTS = (
    "0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|"
    "4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|"
    "4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,1,0,0,0,0,0|4,3,3,1,0,0,0,0,0|"
    "4,3,3,2,0,0,0,0,0|4,3,3,2,0,0,0,0,0|4,3,3,3,1,0,0,0,0|4,3,3,3,1,0,0,0,0|4,3,3,3,2,0,0,0,0|"
    "4,3,3,3,2,0,0,0,0"
).split("|")

THIRD_SLOTS = (
    "0,0,0,0,0,0,0,0,0|0,0,0,0,0,0,0,0,0|0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|"
    "3,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|"
    "4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|"
    "4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,1,0,0,0,0,0|"
    "4,3,3,1,0,0,0,0,0"
).split("|")

if 1 <= lvl <= 20:
    if "warlock" in cls_text:
        pact_lvl = min(5, (lvl + 1) // 2)
        pact_slots = 1 if lvl == 1 else (2 if lvl <= 10 else (3 if lvl <= 16 else 4))
        calc_results[f"Total Spell Slots{pact_lvl}"] = str(pact_slots)
    else:
        chosen_tbl = None
        if any(k in cls_text for k in ("artificer", "paladin", "ranger")):
            chosen_tbl = HALF_SLOTS
        elif any(k in cls_text for k in ("eldritch knight", "arcane trickster")):
            chosen_tbl = THIRD_SLOTS
        elif any(k in cls_text for k in ("bard", "cleric", "druid", "sorcerer", "wizard")):
            chosen_tbl = FULL_SLOTS
        if chosen_tbl is not None:
            cols = chosen_tbl[lvl].split(",")
            for idx, slot_str in enumerate(cols, start=1):
                if int(slot_str) > 0:
                    calc_results[f"Total Spell Slots{idx}"] = slot_str

live_xref_by_name = {}
for page in dst_pages:
    for w in page.widgets():
        if w.field_name in calc_results or w.field_name in saved_scripts:
            q_type, q_val = dst.xref_get_key(w.xref, "Q")
            if w.field_name in calc_results:
                w.text_font = "Helv"
                w.field_value = calc_results[w.field_name]
            if w.field_name in saved_scripts:
                w.script_calc = saved_scripts[w.field_name]
            if q_type == "int":
                w.align = int(q_val)
            w.update()
            if q_type == "int":
                dst.xref_set_key(w.xref, "Q", q_val)
            if w.field_name in saved_scripts:
                live_xref_by_name[w.field_name] = w.xref

ordered_xrefs = [live_xref_by_name[name] for name in CALC_ORDER if name in live_xref_by_name]
co_str = "[" + " ".join(f"{x} 0 R" for x in ordered_xrefs) + "]"
cur_type, cur_val = dst.xref_get_key(catalog, "AcroForm")
if cur_type == "xref":
    dst.xref_set_key(int(next(iter(cur_val.split()))), "CO", co_str)
elif cur_type == "dict":
    cleaned = re.sub(r"/CO\s*\[[^\]]*\]", "", cur_val)
    dst.xref_set_key(catalog, "AcroForm", cleaned[:-2] + f"/CO {co_str}>>")

try:
    import sys as _sys
    _repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _repo_root not in _sys.path:
        _sys.path.insert(0, _repo_root)
    from sheet_engine import apply_snap_to_doc
    apply_snap_to_doc(dst)
    print("Applied snap-to-line alignment and font sizing.")
except Exception as _e:
    print(f"Note: auto-snap skipped ({_e})")
dst.save(OUTPUT_PDF)
dst.close()
src.close()
print(f"Done! Copied {copied_count} total fields ({cb_copied_count} checkboxes) and {len(live_xref_by_name)} formulas using {os.path.basename(BLANK_TEMPLATE)} into:\n{OUTPUT_PDF}")
