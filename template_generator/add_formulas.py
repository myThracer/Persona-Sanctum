import os
import re
import shutil
import sys
import pymupdf

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def find_newest_built_template(prefix="2024_Template_v"):
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)(?:_fillable)?\.pdf$", re.IGNORECASE)
    matches = []
    for folder in (SCRIPT_DIR, os.path.join(SCRIPT_DIR, "Template Versions")):
        if not os.path.isdir(folder):
            continue
        for name in os.listdir(folder):
            if pattern.match(name):
                full_path = os.path.join(folder, name)
                matches.append((os.path.getmtime(full_path), full_path))
    if not matches:
        raise FileNotFoundError(f"Could not find any {prefix}*.pdf templates.")
    _, newest_path = max(matches)
    return newest_path

PDF_PATH = sys.argv[1] if len(sys.argv) > 1 else find_newest_built_template("2024_Template_v")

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

INIT_JS = """
event.value = this.getField("Modifier2").valueAsString;
"""

PASSIVE_JS = """
var perc = this.getField("Skill18").valueAsString.trim();
if (perc === "" || isNaN(Number(perc))) {
    event.value = "";
} else {
    event.value = 10 + Number(perc);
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
if (map[ab]) {
    event.value = this.getField(map[ab]).valueAsString;
} else {
    event.value = "";
}
"""

SPELL_DC_JS = """
var sm = this.getField("Spellcasting Modifier").valueAsString.trim();
var pb = Number(this.getField("Proficiency Bonus").valueAsString) || 0;
if (sm === "" || isNaN(Number(sm))) {
    event.value = "";
} else {
    event.value = 8 + pb + Number(sm);
}
"""

SPELL_ATK_JS = """
var sm = this.getField("Spellcasting Modifier").valueAsString.trim();
var pb = Number(this.getField("Proficiency Bonus").valueAsString) || 0;
if (sm === "" || isNaN(Number(sm))) {
    event.value = "";
} else {
    var tot = pb + Number(sm);
    event.value = (tot >= 0 ? "+" : "") + tot;
}
"""
SLOTS_JS = """
var lvl = Math.floor(Number(this.getField("LvL").valueAsString) || 0);
var rows = (
    "0,0,0,0,0,0,0,0,0|" +
    "2,0,0,0,0,0,0,0,0|" +
    "3,0,0,0,0,0,0,0,0|" +
    "4,2,0,0,0,0,0,0,0|" +
    "4,3,0,0,0,0,0,0,0|" +
    "4,3,2,0,0,0,0,0,0|" +
    "4,3,3,0,0,0,0,0,0|" +
    "4,3,3,1,0,0,0,0,0|" +
    "4,3,3,2,0,0,0,0,0|" +
    "4,3,3,3,1,0,0,0,0|" +
    "4,3,3,3,2,0,0,0,0|" +
    "4,3,3,3,2,1,0,0,0|" +
    "4,3,3,3,2,1,0,0,0|" +
    "4,3,3,3,2,1,1,0,0|" +
    "4,3,3,3,2,1,1,0,0|" +
    "4,3,3,3,2,1,1,1,0|" +
    "4,3,3,3,2,1,1,1,0|" +
    "4,3,3,3,3,1,1,1,1|" +
    "4,3,3,3,3,2,1,1,1|" +
    "4,3,3,3,3,2,2,1,1|" +
    "4,3,3,3,3,2,2,2,1"
).split("|");
if (lvl < 1 || lvl > 20) {{
    event.value = "";
}} else {{
    var cols = rows.at(lvl).split(",");
    var val = Number(cols.at({slot_idx}));
    event.value = val > 0 ? val : "";
}}
"""

SKILL_MAP = {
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

FORMULAS = {"Proficiency Bonus": PROF_JS}
for i in range(1, 7):
    FORMULAS[f"Modifier{i}"] = MOD_JS.format(ability=f"Ability{i}")
for sk, (mod_name, cb_name) in SKILL_MAP.items():
    FORMULAS[sk] = SKILL_JS.format(mod=mod_name, cb=cb_name)
FORMULAS["Initiative"] = INIT_JS
FORMULAS["Passive Perception"] = PASSIVE_JS
FORMULAS["Spellcasting Modifier"] = SPELL_MOD_JS
FORMULAS["Spell Save DC"] = SPELL_DC_JS
FORMULAS["Spell Attack Bonus"] = SPELL_ATK_JS
for s in range(1, 10):
    FORMULAS[f"Total Spell Slots{s}"] = SLOTS_JS.format(slot_idx=s - 1)

CALC_ORDER = [
    "Proficiency Bonus",
    *(f"Modifier{i}" for i in range(1, 7)),
    *(f"Skill{i}" for i in range(1, 25)),
    "Initiative",
    "Passive Perception",
    "Spellcasting Modifier",
    "Spell Save DC",
    "Spell Attack Bonus",
    *(f"Total Spell Slots{s}" for s in range(1, 10)),
]

doc = pymupdf.open(PDF_PATH)
xref_by_name = {}

for page in doc:
    for w in page.widgets():
        if w.field_name in FORMULAS:
            q_type, q_val = doc.xref_get_key(w.xref, "Q")
            align_val = int(q_val) if q_type == "int" else 0
            w.script_calc = FORMULAS[w.field_name]
            w.align = align_val
            w.update()
            doc.xref_set_key(w.xref, "Q", str(align_val))
            xref_by_name[w.field_name] = w.xref

catalog = doc.pdf_catalog()
acro_type, acro_val = doc.xref_get_key(catalog, "AcroForm")
if acro_type == "xref":
    acro_xref = int(next(iter(acro_val.split())))
    ordered_xrefs = [xref_by_name[name] for name in CALC_ORDER if name in xref_by_name]
    co_array = "[" + " ".join(f"{x} 0 R" for x in ordered_xrefs) + "]"
    doc.xref_set_key(acro_xref, "CO", co_array)

tmp_path = PDF_PATH + ".tmp"
doc.save(tmp_path, garbage=3, deflate=True)
doc.close()
os.replace(tmp_path, PDF_PATH)

for target in (
    os.path.join(SCRIPT_DIR, os.path.basename(PDF_PATH)),
    os.path.join(SCRIPT_DIR, "Template Versions", os.path.basename(PDF_PATH)),
):
    if os.path.abspath(target) != os.path.abspath(PDF_PATH) and os.path.isfile(target):
        shutil.copyfile(PDF_PATH, target)

print(f"Injected {len(xref_by_name)} auto-calc formulas into: {PDF_PATH}")
