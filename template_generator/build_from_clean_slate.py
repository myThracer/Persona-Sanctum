import csv
import os
import re
import shutil
import pymupdf

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SCRIPT_DIR)
VERSION_DIR = os.path.join(SCRIPT_DIR, "Template Versions")

def find_latest_file(prefix, ext, subfolders=("", "layout_csv", "Template Versions")):
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)(?:_fillable)?\.{re.escape(ext)}$", re.IGNORECASE)
    matches = []
    for base in (SCRIPT_DIR, PARENT_DIR):
        for sub in subfolders:
            folder = os.path.join(base, sub) if sub else base
            if not os.path.isdir(folder):
                continue
            for name in os.listdir(folder):
                m = pattern.match(name)
                if m:
                    matches.append((int(m.group(1)), os.path.join(folder, name)))
    if not matches:
        raise FileNotFoundError(f"Could not find any {prefix}*.{ext} files.")
    best_ver, best_path = max(matches)
    return best_path

TEMPLATE_PDF = find_latest_file("2024_Template_v", "pdf")
LAYOUT_CSV = find_latest_file("2024_Template_v", "csv")
print(f"Using latest template PDF: {TEMPLATE_PDF}")
print(f"Using latest layout CSV:   {LAYOUT_CSV}")

MOD_JS = """
var raw = this.getField("{ability}").valueAsString.trim();
if (raw === "" || isNaN(Number(raw))) {{
    event.value = "";
}} else {{
    var mod = Math.floor((Number(raw) - 10) / 2);
    event.value = (mod >= 0 ? "+" : "") + mod;
}}
"""

SKILL_JS = """
var modStr = this.getField("{mod}").valueAsString.trim();
if (modStr === "" || isNaN(Number(modStr))) {{
    event.value = "";
}} else {{
    var total = Number(modStr);
    var pb = Number(this.getField("Proficiency Bonus").valueAsString) || 0;
    var cb = this.getField("{cb}");
    if (cb && cb.value !== "Off" && cb.value !== "") {{
        total += pb;
    }}
    event.value = (total >= 0 ? "+" : "") + total;
}}
"""

PROF_JS = """
var lvl = Number(this.getField("LvL").valueAsString);
if (!lvl || lvl < 1) {
    event.value = "";
} else {
    var pb = Math.floor((lvl - 1) / 4) + 2;
    event.value = "+" + pb;
}
"""

INIT_JS = 'event.value = this.getField("Modifier2").valueAsString;'

PASSIVE_JS = """
var perc = this.getField("Skill18").valueAsString.trim();
event.value = (perc === "" || isNaN(Number(perc))) ? "" : (10 + Number(perc));
"""

SPELL_ABILITY_JS = """
var cls = (this.getField("Demographics 2").valueAsString + " " + this.getField("Demographics 3").valueAsString + " " + this.getField("Demographics 4").valueAsString + " " + this.getField("Demographics 5").valueAsString).toLowerCase();
if (cls.indexOf("artificer") !== -1 || cls.indexOf("wizard") !== -1 || cls.indexOf("eldritch knight") !== -1 || cls.indexOf("arcane trickster") !== -1) {
    event.value = "Intelligence";
} else if (cls.indexOf("cleric") !== -1 || cls.indexOf("druid") !== -1 || cls.indexOf("ranger") !== -1) {
    event.value = "Wisdom";
} else if (cls.indexOf("bard") !== -1 || cls.indexOf("paladin") !== -1 || cls.indexOf("sorcerer") !== -1 || cls.indexOf("warlock") !== -1) {
    event.value = "Charisma";
} else {
    event.value = "";
}
"""

SPELL_MOD_JS = """
var ab = this.getField("Spellcasting Ability").valueAsString.trim().toLowerCase();
var map = {
    "str": "Modifier1", "strength": "Modifier1",
    "dex": "Modifier2", "dexterity": "Modifier2",
    "con": "Modifier3", "constitution": "Modifier3",
    "int": "Modifier4", "intelligence": "Modifier4",
    "wis": "Modifier5", "wisdom": "Modifier5",
    "cha": "Modifier6", "charisma": "Modifier6"
};
event.value = map[ab] ? this.getField(map[ab]).valueAsString : "";
"""

SPELL_DC_JS = """
var sm = this.getField("Spellcasting Modifier").valueAsString.trim();
var pb = Number(this.getField("Proficiency Bonus").valueAsString) || 0;
event.value = (sm === "" || isNaN(Number(sm))) ? "" : (8 + pb + Number(sm));
"""

SPELL_ATK_JS = """
var sm = this.getField("Spellcasting Modifier").valueAsString.trim();
var pb = Number(this.getField("Proficiency Bonus").valueAsString) || 0;
if (sm === "" || isNaN(Number(sm))) {
    event.value = "";
} else {}
    var tot = pb + Number(sm);
    event.value = (tot >= 0 ? "+" : "") + tot;
"""
SLOTS_JS = """
var lvl = Math.floor(Number(this.getField("LvL").valueAsString) || 0);
var cls = (this.getField("Demographics 2").valueAsString + " " + this.getField("Demographics 3").valueAsString + " " + this.getField("Demographics 4").valueAsString + " " + this.getField("Demographics 5").valueAsString).toLowerCase();
var idx = {slot_idx};

var full = (
    "0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|" +
    "4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,1,0,0,0,0,0|4,3,3,2,0,0,0,0,0|4,3,3,3,1,0,0,0,0|" +
    "4,3,3,3,2,0,0,0,0|4,3,3,3,2,1,0,0,0|4,3,3,3,2,1,0,0,0|4,3,3,3,2,1,1,0,0|4,3,3,3,2,1,1,0,0|" +
    "4,3,3,3,2,1,1,1,0|4,3,3,3,2,1,1,1,0|4,3,3,3,3,1,1,1,1|4,3,3,3,3,2,1,1,1|4,3,3,3,3,2,2,1,1|" +
    "4,3,3,3,3,2,2,2,1"
).split("|");

var half = (
    "0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|" +
    "4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|" +
    "4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0|4,3,3,1,0,0,0,0,0|4,3,3,1,0,0,0,0,0|" +
    "4,3,3,2,0,0,0,0,0|4,3,3,2,0,0,0,0,0|4,3,3,3,1,0,0,0,0|4,3,3,3,1,0,0,0,0|4,3,3,3,2,0,0,0,0|" +
    "4,3,3,3,2,0,0,0,0"
).split("|");

var third = (
    "0,0,0,0,0,0,0,0,0|0,0,0,0,0,0,0,0,0|0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|" +
    "3,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|" +
    "4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|" +
    "4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,1,0,0,0,0,0|" +
    "4,3,3,1,0,0,0,0,0"
).split("|");

if (lvl < 1 || lvl > 20) {{
    event.value = "";
}} else if (cls.indexOf("warlock") !== -1) {{
    var pactLvl = Math.min(5, Math.ceil(lvl / 2));
    var pactSlots = (lvl === 1) ? 1 : (lvl <= 10 ? 2 : (lvl <= 16 ? 3 : 4));
    event.value = (idx + 1 === pactLvl) ? pactSlots : "";
}} else {{
    var tbl = full;
    if (cls.indexOf("artificer") !== -1 || cls.indexOf("paladin") !== -1 || cls.indexOf("ranger") !== -1) {{
        tbl = half;
    }} else if (cls.indexOf("eldritch knight") !== -1 || cls.indexOf("arcane trickster") !== -1) {{
        tbl = third;
    }} else if (cls.indexOf("bard") === -1 && cls.indexOf("cleric") === -1 && cls.indexOf("druid") === -1 && cls.indexOf("sorcerer") === -1 && cls.indexOf("wizard") === -1) {{
        tbl = null;
    }}
    if (!tbl) {{
        event.value = "";
    }} else {{
        var val = Number(tbl.slice(lvl, lvl + 1).join("").split(",").slice(idx, idx + 1).join(""));
        event.value = val > 0 ? val : "";
    }}
}}
"""
SKILL_MAP = {
    "Skill1": ("Modifier1", "Proficiency3"), "Skill2": ("Modifier1", "Proficiency5"),
    "Skill3": ("Modifier2", "Proficiency7"), "Skill4": ("Modifier2", "Proficiency9"),
    "Skill5": ("Modifier2", "Proficiency11"), "Skill6": ("Modifier2", "Proficiency13"),
    "Skill7": ("Modifier3", "Proficiency15"), "Skill8": ("Modifier4", "Proficiency1"),
    "Skill9": ("Modifier4", "Proficiency2"), "Skill10": ("Modifier4", "Proficiency4"),
    "Skill11": ("Modifier4", "Proficiency8"), "Skill12": ("Modifier4", "Proficiency10"),
    "Skill13": ("Modifier4", "Proficiency6"), "Skill14": ("Modifier5", "Proficiency12"),
    "Skill15": ("Modifier5", "Proficiency14"), "Skill16": ("Modifier5", "Proficiency16"),
    "Skill17": ("Modifier5", "Proficiency18"), "Skill18": ("Modifier5", "Proficiency19"),
    "Skill19": ("Modifier5", "Proficiency21"), "Skill20": ("Modifier6", "Proficiency20"),
    "Skill21": ("Modifier6", "Proficiency22"), "Skill22": ("Modifier6", "Proficiency23"),
    "Skill23": ("Modifier6", "Proficiency24"), "Skill24": ("Modifier6", "Proficiency25"),
}

FORMULAS = {"Proficiency Bonus": PROF_JS}
for i in range(1, 7):
    FORMULAS[f"Modifier{i}"] = MOD_JS.format(ability=f"Ability{i}")
for sk, (mod_name, cb_name) in SKILL_MAP.items():
    FORMULAS[sk] = SKILL_JS.format(mod=mod_name, cb=cb_name)
FORMULAS["Initiative"] = INIT_JS
FORMULAS["Passive Perception"] = PASSIVE_JS
FORMULAS["Spellcasting Ability"] = SPELL_ABILITY_JS
FORMULAS["Spellcasting Modifier"] = SPELL_MOD_JS
FORMULAS["Spell Save DC"] = SPELL_DC_JS
FORMULAS["Spell Attack Bonus"] = SPELL_ATK_JS
for s in range(1, 10):
    FORMULAS[f"Total Spell Slots{s}"] = SLOTS_JS.format(slot_idx=s - 1)

CALC_ORDER = [
    "Proficiency Bonus",
    *(f"Modifier{i}" for i in range(1, 7)),
    *(f"Skill{i}" for i in range(1, 25)),
    "Initiative", "Passive Perception",
    "Spellcasting Ability",
    "Spellcasting Modifier", "Spell Save DC", "Spell Attack Bonus",
    *(f"Total Spell Slots{s}" for s in range(1, 10)),
]

ALIGN_MAP = {"left": 0, "center": 1, "right": 2}

with open(LAYOUT_CSV, mode="r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    rows = [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k is not None} for r in reader]

rows.sort(key=lambda r: int(float(r.get("tab_order") or 0)))

doc = pymupdf.open(TEMPLATE_PDF)
for page in doc:
    for w in list(page.widgets()):
        page.delete_widget(w)

created = 0
align_by_name = {}

def apply_custom_checkbox_appearance(doc, widget):
    w = widget.rect.width
    h = widget.rect.height
    cx, cy = w / 2.0, h / 2.0
    fname = (widget.field_name or "").strip()

    if fname.startswith("Proficiency") and fname[11:].isdigit():
        # Filled circular dot for Saving Throw & Skill pips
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
        # 4-point concave diamond for Shield and Spell Table C/R/M pips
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

for row in rows:
    fname = row.get("field_name", "")
    if not fname:
        continue
    page_num = int(float(row.get("page") or 1)) - 1
    if page_num < 0 or page_num >= len(doc):
        continue

    page = doc[page_num]
    ftype = row.get("type", "text").lower()
    x, y, w, h = float(row["x"]), float(row["y"]), float(row["width"]), float(row["height"])

    widget = pymupdf.Widget()
    widget.field_name = fname
    widget.rect = pymupdf.Rect(x, y, x + w, y + h)

    if ftype == "checkbox":
        widget.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX
        widget.field_value = False
        widget.border_width = 0
        page.add_widget(widget)
    else:
        widget.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
        widget.field_value = ""
        widget.border_width = 0
        widget.text_font = "helv"
        fs_raw = row.get("font_size", "")
        widget.text_fontsize = float(fs_raw) if fs_raw not in ("", "0", "0.0") else 0.0
        align_int = ALIGN_MAP.get(row.get("align", "left").lower(), 0)
        align_by_name[fname] = align_int
        widget.align = align_int
        if row.get("multiline", "no").lower() in ("yes", "true", "1"):
            widget.field_flags |= pymupdf.PDF_TX_FIELD_IS_MULTILINE
        if fname in FORMULAS:
            widget.script_calc = FORMULAS[fname]
        page.add_widget(widget)

    created += 1

# Reload live widgets so PyMuPDF assigns valid xrefs, then lock /Q alignment and /CO calc order
xref_by_name = {}
for page in doc:
    for live_w in page.widgets():
        if live_w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX:
            apply_custom_checkbox_appearance(doc, live_w)
        elif live_w.field_type == pymupdf.PDF_WIDGET_TYPE_TEXT:
            a_val = align_by_name.get(live_w.field_name, 0)
            live_w.align = a_val
            live_w.update()
            doc.xref_set_key(live_w.xref, "Q", str(a_val))
            if live_w.field_name in FORMULAS:
                xref_by_name[live_w.field_name] = live_w.xref


catalog = doc.pdf_catalog()
acro_type, acro_val = doc.xref_get_key(catalog, "AcroForm")
if acro_type == "xref":
    acro_xref = int(next(iter(acro_val.split())))
    ordered_xrefs = [xref_by_name[name] for name in CALC_ORDER if name in xref_by_name]
    doc.xref_set_key(acro_xref, "CO", "[" + " ".join(f"{x} 0 R" for x in ordered_xrefs) + "]")

os.makedirs(VERSION_DIR, exist_ok=True)
stem = os.path.basename(TEMPLATE_PDF)[:-4]
m = re.search(r"^(.*_v)(\d+)", stem, re.IGNORECASE)
prefix, next_ver = (m.group(1), int(m.group(2)) + 1) if m else (f"{stem}_v", 2)

filename = f"{prefix}{next_ver}.pdf"
out_tools = os.path.join(SCRIPT_DIR, filename)
out_versions = os.path.join(VERSION_DIR, filename)

while os.path.exists(out_tools) or os.path.exists(out_versions):
    next_ver += 1
    filename = f"{prefix}{next_ver}.pdf"
    out_tools = os.path.join(SCRIPT_DIR, filename)
    out_versions = os.path.join(VERSION_DIR, filename)

doc.save(out_tools, garbage=3, deflate=True)
doc.close()
shutil.copyfile(out_tools, out_versions)

print(f"Done! Created {created} fields + {len(xref_by_name)} formulas from {os.path.basename(LAYOUT_CSV)}:")
print(f"  1) {out_tools}")
print(f"  2) {out_versions}")
