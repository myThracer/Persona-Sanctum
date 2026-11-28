@
import sys
import csv
import json
import os
import re
import pymupdf

SCRIPT_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
PARENT_DIR = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(SCRIPT_DIR)
SHORTHAND_OUT = os.path.join(SCRIPT_DIR, "shorthand_engine", "output")
CONDENSED_DIR = os.path.join(SHORTHAND_OUT, "Condensed")
REF_DATA_DIR = os.path.join(SCRIPT_DIR, "shorthand_engine", "reference_data", "data")
PERSONAS_DIR = os.path.join(PARENT_DIR, "Personas")
os.makedirs(PERSONAS_DIR, exist_ok=True)

ALLOWED_SOURCES = {"XPHB", "XDMG", "XMM", "EFA", "FRHoF", "BGG", "PSX"}
RARITY_ORDER = {"none": 0, "common": 1, "uncommon": 2, "rare": 3, "very rare": 4, "legendary": 5, "artifact": 6}
ABILITY_INDEX = {"Strength": 1, "Dexterity": 2, "Constitution": 3, "Intelligence": 4, "Wisdom": 5, "Charisma": 6}
AB_SHORT_TO_FULL = {"str": "Strength", "dex": "Dexterity", "con": "Constitution", "int": "Intelligence", "wis": "Wisdom", "cha": "Charisma"}
SAVE_TO_CB = {"Strength": "Proficiency3", "Dexterity": "Proficiency7", "Constitution": "Proficiency15", "Intelligence": "Proficiency1", "Wisdom": "Proficiency12", "Charisma": "Proficiency20"}

SKILL_DEFS = {
    "Skill1": ("Strength", "Proficiency3"), "Skill2": ("Strength", "Proficiency5"),
    "Skill3": ("Dexterity", "Proficiency7"), "Skill4": ("Dexterity", "Proficiency9"),
    "Skill5": ("Dexterity", "Proficiency11"), "Skill6": ("Dexterity", "Proficiency13"),
    "Skill7": ("Constitution", "Proficiency15"),
    "Skill8": ("Intelligence", "Proficiency1"), "Skill9": ("Intelligence", "Proficiency2"),
    "Skill10": ("Intelligence", "Proficiency4"), "Skill11": ("Intelligence", "Proficiency8"),
    "Skill12": ("Intelligence", "Proficiency10"), "Skill13": ("Intelligence", "Proficiency6"),
    "Skill14": ("Wisdom", "Proficiency12"), "Skill15": ("Wisdom", "Proficiency14"),
    "Skill16": ("Wisdom", "Proficiency16"), "Skill17": ("Wisdom", "Proficiency18"),
    "Skill18": ("Wisdom", "Proficiency19"), "Skill19": ("Wisdom", "Proficiency21"),
    "Skill20": ("Charisma", "Proficiency20"), "Skill21": ("Charisma", "Proficiency22"),
    "Skill22": ("Charisma", "Proficiency23"), "Skill23": ("Charisma", "Proficiency24"),
    "Skill24": ("Charisma", "Proficiency25"),
}

SKILL_NAME_TO_CB = {
    "athletics": "Proficiency5", "acrobatics": "Proficiency9", "sleight of hand": "Proficiency11",
    "stealth": "Proficiency13", "arcana": "Proficiency2", "history": "Proficiency4",
    "investigation": "Proficiency8", "nature": "Proficiency10", "religion": "Proficiency6",
    "animal handling": "Proficiency14", "insight": "Proficiency16", "medicine": "Proficiency18",
    "perception": "Proficiency19", "survival": "Proficiency21", "deception": "Proficiency22",
    "intimidation": "Proficiency23", "performance": "Proficiency24", "persuasion": "Proficiency25",
}

CLASS_STARTING_GOLD = {
    "Artificer": 150, "Barbarian": 75, "Bard": 100, "Cleric": 110, "Druid": 50,
    "Fighter": 155, "Monk": 50, "Paladin": 150, "Ranger": 150, "Rogue": 100,
    "Sorcerer": 50, "Warlock": 100, "Wizard": 55,
}

FULL_SLOTS = "0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,1,0,0,0,0,0|4,3,3,2,0,0,0,0,0|4,3,3,3,1,0,0,0,0|4,3,3,3,2,0,0,0,0|4,3,3,3,2,1,0,0,0|4,3,3,3,2,1,0,0,0|4,3,3,3,2,1,1,0,0|4,3,3,3,2,1,1,0,0|4,3,3,3,2,1,1,1,0|4,3,3,3,2,1,1,1,0|4,3,3,3,3,1,1,1,1|4,3,3,3,3,2,1,1,1|4,3,3,3,3,2,2,1,1|4,3,3,3,3,2,2,2,1".split("|")
HALF_SLOTS = "0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,1,0,0,0,0,0|4,3,3,1,0,0,0,0,0|4,3,3,2,0,0,0,0,0|4,3,3,2,0,0,0,0|4,3,3,3,1,0,0,0,0|4,3,3,3,1,0,0,0,0|4,3,3,3,2,0,0,0,0|4,3,3,3,2,0,0,0,0".split("|")
THIRD_SLOTS = "0,0,0,0,0,0,0,0,0|0,0,0,0,0,0,0,0,0|0,0,0,0,0,0,0,0,0|2,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|3,0,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,2,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,0,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|4,3,2,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,0,0,0,0,0,0|4,3,3,1,0,0,0,0,0|4,3,3,1,0,0,0,0,0".split("|")


def find_latest_template(prefix="2024_Template_v"):
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)(?:_fillable)?\.pdf$", re.IGNORECASE)
    matches = []
    for base in (SCRIPT_DIR, PARENT_DIR):
        for root, _, files in os.walk(base):
            for name in files:
                m = pattern.match(name)
                if m:
                    matches.append((int(m.group(1)), os.path.join(root, name)))
    if not matches:
        raise FileNotFoundError(f"Could not find {prefix}*.pdf in {PARENT_DIR}")
    return max(matches)[-1][1]


def _read_csv(path):
    if not os.path.isfile(path):
        return []
    with open(path, mode="r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _read_json(path):
    if not os.path.isfile(path):
        return {}
    with open(path, mode="r", encoding="utf-8") as f:
        return json.load(f)


def strip_5etools(text):
    if not isinstance(text, str):
        return ""
    return re.sub(r"\{@[a-zA-Z]+\s+([^|}]+)(?:\|[^}]*)?\}", r"\1", text)


def flatten_entries(entries):
    parts = []
    if isinstance(entries, str):
        parts.append(strip_5etools(entries))
    elif isinstance(entries, list):
        for item in entries:
            parts.append(flatten_entries(item))
    elif isinstance(entries, dict):
        if entries.get("name"):
            parts.append(f"{entries['name']}:")
        for key in ("entries", "items"):
            if key in entries:
                parts.append(flatten_entries(entries[key]))
    return " ".join(p.strip() for p in parts if p and p.strip())
'@ | Set-Content -Path "sheet_engine.py" -Encoding UTF8
@'
def pick_condensed_text(row, mode="Condensed"):
    if mode == "Full Text":
        return row.get("Original") or row.get("Condensed") or row.get("Max_Column") or ""
    if mode == "Max Shorthand":
        return row.get("Max_Column") or row.get("Max_Card") or row.get("Max_Condensed") or row.get("Condensed") or row.get("Original") or ""
    return row.get("Condensed") or row.get("Max_Column") or row.get("Original") or ""


def load_shorthand_glossary():
    glossary = {}
    for root, _, files in os.walk(os.path.join(SCRIPT_DIR, "shorthand_engine")):
        for fn in files:
            if fn.endswith(".csv") and ("registry" in fn.lower() or "shorthand" in fn.lower() or "abbrev" in fn.lower()):
                for row in _read_csv(os.path.join(root, fn)):
                    terms = [t.strip() for t in (row.get("Full Term") or "").split("/") if t.strip()]
                    pref = (row.get("Preferred") or "").strip().lstrip("'")
                    comp = (row.get("Compact/Symbol") or "").strip().lstrip("'")
                    if terms and (pref or comp):
                        glossary[terms[0]] = (pref or comp, comp or pref)
    return glossary


SHORTHAND_GLOSSARY = load_shorthand_glossary()


def format_reference_text(row, mode="Condensed"):
    base = row.get("Original") or row.get("Condensed") or row.get("Max_Column") or ""
    if mode == "Full Text" or not base:
        return base
    out = base
    for term in sorted(SHORTHAND_GLOSSARY.keys(), key=len, reverse=True):
        pref, comp = SHORTHAND_GLOSSARY[term]
        tok = pref if mode == "Max Shorthand" else comp
        if not tok or tok.lower() == term.lower():
            continue
        pattern = re.compile(rf"(?<![\w(])({re.escape(term)}s?)(?![\w)])", re.IGNORECASE)
        out = pattern.sub(lambda m, t=tok: f"{m.group(1)} ({t})", out, count=2)
    return out


class PersonaDatabase:
    def __init__(self):
        self.class_features = _read_csv(os.path.join(SHORTHAND_OUT, "2024_class_features.csv"))
        self.spells = _read_csv(os.path.join(SHORTHAND_OUT, "2024_spells.csv"))
        self.equip_1line = {r["Name"].strip(): r for r in _read_csv(os.path.join(SHORTHAND_OUT, "2024_equipment_1line.csv")) if r.get("Name")}
        self.feats_cond = {r["Name"].strip(): r for r in _read_csv(os.path.join(CONDENSED_DIR, "2024_feats_condensed.csv")) if r.get("Name")}
        self.items_cond = {r["Name"].strip(): r for r in _read_csv(os.path.join(CONDENSED_DIR, "2024_items_condensed.csv")) if r.get("Name")}
        self.sb_cond = _read_csv(os.path.join(CONDENSED_DIR, "2024_species_and_backgrounds_condensed.csv"))
        self.feat_cond_by_name = {r["Name"].strip().lower(): r for r in _read_csv(os.path.join(CONDENSED_DIR, "2024_features_condensed.csv")) if r.get("Name")}
        self.class_meta, self.subclasses_by_class, self.class_json_data = {}, {}, {}

        class_dir = os.path.join(REF_DATA_DIR, "class")
        if os.path.isdir(class_dir):
            for fn in os.listdir(class_dir):
                if fn.startswith("class-") and fn.endswith(".json"):
                    data = _read_json(os.path.join(class_dir, fn))
                    for c in data.get("class", []):
                        if c.get("source") not in ALLOWED_SOURCES:
                            continue
                        cname = c["name"]
                        self.class_json_data[cname] = data
                        saves = [AB_SHORT_TO_FULL[s.lower()] for s in c.get("proficiency", []) if s.lower() in AB_SHORT_TO_FULL]
                        sk_list = c.get("startingProficiencies", {}).get("skills") or []
                        choose = sk_list[0].get("choose", {}) if sk_list and isinstance(sk_list[0], dict) else {}
                        self.class_meta[cname] = {
                            "hd": c.get("hd", {}).get("faces", 8),
                            "saves": saves,
                            "skill_count": choose.get("count", 2),
                            "skill_pool": [s.title() for s in choose.get("from", [])],
                            "start_eq": [strip_5etools(x) for x in c.get("startingEquipment", {}).get("default", [])],
                        }
                    subs = [sc["name"] for sc in data.get("subclass", []) if sc.get("source") in ALLOWED_SOURCES]
                    if subs and data.get("class"):
                        self.subclasses_by_class[data["class"][0].get("name", "")] = sorted(set(subs))

        self.classes = sorted(self.class_meta.keys()) or sorted({r["Class"].strip() for r in self.class_features if r.get("Class")})
        self.species_list = sorted({r["Name"].strip() for r in self.sb_cond if r.get("Type") == "race"})
        self.backgrounds_list = sorted({r["Name"].strip() for r in self.sb_cond if r.get("Type") == "background"})

        self.bg_meta = {}
        for b in _read_json(os.path.join(REF_DATA_DIR, "backgrounds.json")).get("background", []):
            if b.get("source") in ALLOWED_SOURCES:
                feats = [list(f.keys())[0].split("|")[0].title() for f in b.get("feats", []) if isinstance(f, dict) and f]
                skills = [k.title() for sp in b.get("skillProficiencies", []) if isinstance(sp, dict) for k, v in sp.items() if v is True]
                seq = b.get("startingEquipment")
                eq_list = [strip_5etools(x) for x in seq[0].get("default", [])] if isinstance(seq, list) and seq and isinstance(seq[0], dict) else []
                self.bg_meta[b["name"]] = {"feat": feats[0] if feats else "", "skills": skills, "start_eq": eq_list}
'@ | Add-Content -Path "sheet_engine.py" -Encoding UTF8
@'
        self.feats_by_tier = {"Origin Feat": [], "General Feat": [], "Fighting Style Feat": [], "Epic Boon Feat": []}
        self.feat_lookup = {}
        cat_map = {"O": "Origin Feat", "G": "General Feat", "FS": "Fighting Style Feat", "EB": "Epic Boon Feat"}
        for ft in _read_json(os.path.join(REF_DATA_DIR, "feats.json")).get("feat", []):
            if ft.get("source") in ALLOWED_SOURCES:
                tier = cat_map.get(ft.get("category", "G"), "General Feat")
                row = self.feats_cond.get(ft["name"], {"Name": ft["name"], "Original": flatten_entries(ft.get("entries", []))})
                self.feats_by_tier[tier].append(row)
                self.feat_lookup[ft["name"]] = row

        self.opt_by_type, self.choice_desc_lookup = {}, {}
        for o in _read_json(os.path.join(REF_DATA_DIR, "optionalfeatures.json")).get("optionalfeature", []):
            if o.get("source") in ALLOWED_SOURCES and o.get("name"):
                oname = o["name"].strip()
                crow = self.feat_cond_by_name.get(oname.lower())
                orig = crow.get("Original") if crow and crow.get("Original") else flatten_entries(o.get("entries", []))
                row = {"Name": oname, "Original": orig, "Condensed": crow.get("Condensed") if crow and crow.get("Condensed") else orig}
                self.choice_desc_lookup[oname] = row
                for ft in o.get("featureType", []):
                    self.opt_by_type.setdefault(ft, []).append(row)

        self.equipment_items = []
        for fn in ("items-base.json", "items.json"):
            for it in _read_json(os.path.join(REF_DATA_DIR, fn)).get("baseitem" if "base" in fn else "item", []):
                if it.get("source") not in ALLOWED_SOURCES:
                    continue
                t = str(it.get("type", "")).split("|")
                is_magic = bool(it.get("rarity") and it.get("rarity") not in ("none", "unknown")) or bool(it.get("wondrous"))
                if t in ("LA", "MA", "HA", "S"):
                    cat, tag = "Armor", {"LA": "[L]", "MA": "[M]", "HA": "[Heavy]", "S": "[Shield]"}[t]
                elif t in ("M", "R") or it.get("weapon"):
                    cat = "Weapons"
                    wc = str(it.get("weaponCategory", "simple")).title()
                    tag = f"[{wc}, Ranged]" if t == "R" else f"[{wc}]"
                elif t == "A":
                    cat, tag = "Ammunition", "[Ammo]"
                elif it.get("wondrous") or is_magic:
                    cat, tag = "Wondrous Items", f"[{str(it.get('rarity', 'Common')).title()}]"
                else:
                    cat, tag = "Adventuring Gear", "[Gear]"
                crow, one = self.items_cond.get(it["name"], {}), self.equip_1line.get(it["name"], {})
                self.equipment_items.append({"name": it["name"], "category": cat, "tag": tag, "is_magic": is_magic, "rarity_rank": RARITY_ORDER.get(str(it.get("rarity", "none")).lower(), 1), "cost_gp": round(float(it.get("value", 0)) / 100.0, 2), "attune": bool(it.get("reqAttune")), "original": crow.get("Original") or flatten_entries(it.get("entries", [])), "condensed": crow.get("Condensed") or crow.get("Original") or "", "one_line": one.get("Equipment_1Line", it["name"])})
        self.equipment_lookup = {x["name"]: x for x in self.equipment_items}
        self.spell_lookup = {r["Name"].strip(): r for r in self.spells if r.get("Name")}
        self.spell_classes = _read_json(os.path.join(REF_DATA_DIR, "generated", "gendata-spell-source-lookup.json"))

    def _extract_choice_nodes(self, feat_obj, lvl, results):
        fname = feat_obj.get("name", "").strip()
        if not fname or fname.lower() in ("ability score improvement", "epic boon"):
            return
        def walk(entries):
            if not isinstance(entries, list):
                return
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                et = entry.get("type", "")
                if et == "options":
                    cnt, opts = int(entry.get("count", 1) or 1), []
                    for opt in entry.get("entries", []):
                        if isinstance(opt, dict):
                            oname = (opt.get("name") or (opt.get("optionalfeature") or "").split("|")).strip()
                            if oname:
                                opts.append(oname)
                                if oname not in self.choice_desc_lookup:
                                    orig = flatten_entries(opt.get("entries", []))
                                    self.choice_desc_lookup[oname] = {"Name": oname, "Original": orig, "Condensed": orig}
                    if len(opts) >= 2:
                        for i in range(cnt):
                            results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}" if cnt == 1 else f"[Lvl {lvl}] {fname} (#{i+1})", "options": opts})
                elif et == "list":
                    bopts = [it["name"].strip().rstrip(".") for it in entry.get("items", []) if isinstance(it, dict) and it.get("name")]
                    for it in entry.get("items", []):
                        if isinstance(it, dict) and it.get("name") and it["name"].strip().rstrip(".") not in self.choice_desc_lookup:
                            orig = flatten_entries(it.get("entries", it.get("entry", [])))
                            self.choice_desc_lookup[it["name"].strip().rstrip(".")] = {"Name": it["name"].strip().rstrip("."), "Original": orig, "Condensed": orig}
                    if len(bopts) >= 2 and any(k in fname.lower() for k in ("order", "versatility", "strike", "fury", "prey", "tactic", "scholar", "totem", "aspect", "terrain", "favored", "land", "circle")):
                        results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}", "options": bopts})
                if "entries" in entry:
                    walk(entry["entries"])
        walk(feat_obj.get("entries", []))

    def get_dynamic_class_choices(self, cls_name, sub_name, level):
        if not cls_name:
            return []
        data, results = self.class_json_data.get(cls_name, {}), []
        for grp, target in (("class", cls_name), ("subclass", sub_name)):
            for obj in data.get(grp, []):
                if obj.get("name") == target and obj.get("source") in ALLOWED_SOURCES:
                    for prog in obj.get("optionalfeatureProgression", []):
                        pool = sorted({r["Name"] for ft in prog.get("featureType", []) for r in self.opt_by_type.get(ft, [])})
                        arr = prog.get("progression", [])
                        if len(pool) >= 2 and isinstance(arr, list):
                            prev = 0
                            for ilvl in range(1, min(level, len(arr)) + 1):
                                cnt = int(arr[ilvl - 1] or 0)
                                for s in range(prev + 1, cnt + 1):
                                    results.append({"level": ilvl, "label": f"[Lvl {ilvl}] {prog.get('name', 'Option')} (#{s})", "options": pool})
                                prev = max(prev, cnt)
        for cf in data.get("classFeature", []):
            if cf.get("source") in ALLOWED_SOURCES and int(cf.get("level", 99)) <= level:
                self._extract_choice_nodes(cf, int(cf.get("level", 1)), results)
        if sub_name:
            sc_short = next((sc.get("shortName", sub_name) for sc in data.get("subclass", []) if sc.get("name") == sub_name and sc.get("source") in ALLOWED_SOURCES), sub_name)
            for scf in data.get("subclassFeature", []):
                if scf.get("source") in ALLOWED_SOURCES and int(scf.get("level", 99)) <= level and scf.get("subclassShortName") in (sc_short, sub_name):
                    self._extract_choice_nodes(scf, int(scf.get("level", 3)), results)
        seen, ordered = set(), []
        for item in sorted(results, key=lambda x: (x["level"], x["label"])):
            if item["label"] not in seen:
                seen.add(item["label"])
                ordered.append(item)
        return ordered
'@ | Add-Content -Path "sheet_engine.py" -Encoding UTF8
@'
    def get_choice_row(self, name):
        return (
            self.choice_desc_lookup.get(name)
            or self.feat_lookup.get(name)
            or self.feat_cond_by_name.get(name.lower())
            or next((r for r in self.class_features if r.get("Name", "").strip().lower() == name.lower()), None)
        )

    def get_spells_for_class(self, cls_name, max_spell_lvl=9):
        if not cls_name:
            return sorted(self.spell_lookup.keys())
        out = []
        for sp_name, row in self.spell_lookup.items():
            slvl = int(row.get("Level", "0")) if str(row.get("Level", "0")).isdigit() else 0
            if slvl <= max_spell_lvl:
                cls_map = self.spell_classes.get(row.get("Source", "XPHB").lower(), {}).get(sp_name.lower(), {}).get("class", {}).get("XPHB", {})
                if not cls_map or cls_name in cls_map:
                    out.append(sp_name)
        return sorted(out)

    def get_auto_class_features(self, cls_name, sub_name, level):
        return [
            r for r in self.class_features
            if r.get("Class", "").strip().lower() == cls_name.lower()
            and int(float(r.get("Level", "99") or 99)) <= level
            and (r.get("Type") == "classFeature" or (sub_name and sub_name.lower() in r.get("Name", "").lower()))
        ]


def compute_sheet_fields(state, db: PersonaDatabase):
    lvl = max(1, min(20, int(state.get("level", 1))))
    pb, cmode = (lvl - 1) // 4 + 2, state.get("condense_mode", "Condensed")
    scores = state.get("scores", {k: 10 for k in ABILITY_INDEX})
    mods = {k: (int(scores.get(k, 10)) - 10) // 2 for k in ABILITY_INDEX}
    fields = {
        "LvL": str(lvl), "Demographics 1": state.get("name", ""),
        "Demographics 2": state.get("background", ""), "Demographics 3": state.get("class", ""),
        "Demographics 4": state.get("species", ""), "Demographics 5": state.get("subclass", ""),
        "Proficiency Bonus": f"+{pb}",
        "Initiative": f"{'+' if mods['Dexterity'] >= 0 else ''}{mods['Dexterity']}",
        "HP": str(state.get("max_hp", 10)),
        "Appearance": state.get("appearance", ""), "Backstory": state.get("backstory", ""),
        "Alignment": state.get("alignment", ""), "Languages": state.get("languages", ""),
    }
    for ab, idx in ABILITY_INDEX.items():
        fields[f"Ability{idx}"] = str(scores.get(ab, 10))
        fields[f"Modifier{idx}"] = f"{'+' if mods[ab] >= 0 else ''}{mods[ab]}"
    profs = set(state.get("proficiencies", []))
    for sk_key, (ab_name, cb_name) in SKILL_DEFS.items():
        tot = mods[ab_name] + (pb if cb_name in profs else 0)
        fields[sk_key] = f"{'+' if tot >= 0 else ''}{tot}"
    fields["Passive Perception"] = str(10 + int(fields["Skill18"]))
    cls_blob = f"{state.get('class', '')} {state.get('subclass', '')}".lower()
    sc_ab = "Intelligence" if any(k in cls_blob for k in ("artificer", "wizard", "eldritch knight", "arcane trickster")) else ("Wisdom" if any(k in cls_blob for k in ("cleric", "druid", "ranger")) else ("Charisma" if any(k in cls_blob for k in ("bard", "paladin", "sorcerer", "warlock")) else ""))
    slot_vals = ["0"] * 9
    if sc_ab:
        sm = mods[sc_ab]
        fields["Spellcasting Ability"] = sc_ab
        fields["Spellcasting Modifier"] = f"{'+' if sm >= 0 else ''}{sm}"
        fields["Spell Save DC"] = str(8 + pb + sm)
        fields["Spell Attack Bonus"] = f"{'+' if (pb + sm) >= 0 else ''}{pb + sm}"
        if "warlock" in cls_blob:
            slot_vals[min(5, (lvl + 1) // 2) - 1] = str(1 if lvl == 1 else (2 if lvl <= 10 else (3 if lvl <= 16 else 4)))
        else:
            slot_vals = (HALF_SLOTS if any(k in cls_blob for k in ("artificer", "paladin", "ranger")) else (THIRD_SLOTS if any(k in cls_blob for k in ("eldritch knight", "arcane trickster")) else FULL_SLOTS))[lvl].split(",")
    auto_feats = db.get_auto_class_features(state.get("class", ""), state.get("subclass", ""), lvl)
    choice_lines = [f"{ch}: {pick_condensed_text(db.get_choice_row(ch), cmode)}" if db.get_choice_row(ch) else ch for ch in state.get("class_choices", [])]
    lines = "\n".join([f"{r['Name']}: {pick_condensed_text(r, cmode)}" for r in auto_feats] + choice_lines).splitlines()
    fields["Class1"], fields["Class2"], fields["Equipment"] = "\n".join(lines[:36]), "\n".join(lines[36:72]), "\n".join(state.get("equipment", []))
    for i in range(3):
        fields[f"Magic Item Attunement {i+1}"] = state.get("attunement", ["", "", ""])[i]
    for row_idx, sp_name in enumerate(state.get("spells", [])[:30]):
        sp, b = db.spell_lookup.get(sp_name, {}), row_idx * 5
        fields[f"Spell Table {b+1}"], fields[f"Spell Table {b+2}"], fields[f"Spell Table {b+3}"], fields[f"Spell Table {b+4}"], fields[f"Spell Table {b+5}"] = sp.get("Level", ""), sp_name, sp.get("Cast_Time", ""), sp.get("Range", ""), sp.get("Spell_Notes_2Line", "")
    return fields, profs, slot_vals


def render_persona_pdf(state, db: PersonaDatabase, output_path: str):
    doc = pymupdf.open(find_latest_template("2024_Template_v"))
    fields, profs, slot_vals = compute_sheet_fields(state, db)
    slot_widgets = []
    for page in doc:
        for w in page.widgets():
            fname = (w.field_name or "").strip()
            if not fname:
                continue
            if "Spell Slots" in fname:
                slot_widgets.append(w)
            elif w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX and fname in profs:
                w.field_value = w.on_state()
                w.update()
            elif fname in fields:
                q_type, q_val = doc.xref_get_key(w.xref, "Q")
                w.text_font, w.field_value = "Helv", str(fields[fname])
                if q_type == "int":
                    w.align = int(q_val)
                w.update()
                if q_type == "int":
                    doc.xref_set_key(w.xref, "Q", q_val)
    slot_widgets.sort(key=lambda w: (round(w.rect.x0 / 40), round(w.rect.y0, 1)))
    for idx, w in enumerate(slot_widgets[:9]):
        if int(slot_vals[idx]) > 0:
            w.text_font, w.field_value = "Helv", slot_vals[idx]
            w.update()
    doc.save(output_path)
    doc.close()
    return output_path
'@ | Add-Content -Path "sheet_engine.py" -Encoding UTF8
@'
import os
import random
import tempfile
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
import pymupdf

from sheet_engine import (
    ABILITY_INDEX,
    CLASS_STARTING_GOLD,
    PERSONAS_DIR,
    SAVE_TO_CB,
    SKILL_DEFS,
    SKILL_NAME_TO_CB,
    PersonaDatabase,
    format_reference_text,
    render_persona_pdf,
)

SKILL_LABELS = {
    "Skill1": "Strength Save", "Skill2": "Athletics (Str)",
    "Skill3": "Dexterity Save", "Skill4": "Acrobatics (Dex)",
    "Skill5": "Sleight of Hand (Dex)", "Skill6": "Stealth (Dex)",
    "Skill7": "Constitution Save",
    "Skill8": "Intelligence Save", "Skill9": "Arcana (Int)",
    "Skill10": "History (Int)", "Skill11": "Investigation (Int)",
    "Skill12": "Nature (Int)", "Skill13": "Religion (Int)",
    "Skill14": "Wisdom Save", "Skill15": "Animal Handling (Wis)",
    "Skill16": "Insight (Wis)", "Skill17": "Medicine (Wis)",
    "Skill18": "Perception (Wis)", "Skill19": "Survival (Wis)",
    "Skill20": "Charisma Save", "Skill21": "Deception (Cha)",
    "Skill22": "Intimidation (Cha)", "Skill23": "Performance (Cha)",
    "Skill24": "Persuasion (Cha)",
}

ALIGNMENTS = [
    "Lawful Good", "Neutral Good", "Chaotic Good",
    "Lawful Neutral", "True Neutral", "Chaotic Neutral",
    "Lawful Evil", "Neutral Evil", "Chaotic Evil", "Unaligned",
]

LANGUAGES_2024 = [
    "Common", "Common Sign Language", "Draconic", "Dwarvish", "Elvish",
    "Giant", "Gnomish", "Goblin", "Halfling", "Orc",
    "Abyssal", "Celestial", "Deep Speech", "Infernal", "Primordial",
    "Sylvan", "Undercommon", "Druidic", "Thieves' Cant",
]

SPECIES_SUBCHOICES = {
    "Elf": ("Lineage", ["Drow", "High Elf", "Wood Elf"]),
    "Gnome": ("Lineage", ["Forest Gnome", "Rock Gnome"]),
    "Tiefling": ("Fiendish Legacy", ["Abyssal", "Chthonic", "Infernal"]),
    "Dragonborn": ("Draconic Ancestry", ["Black", "Blue", "Brass", "Bronze", "Copper", "Gold", "Green", "Red", "Silver", "White"]),
    "Goliath": ("Giant Ancestry", ["Cloud's Jaunt", "Fire's Burn", "Frost's Chill", "Hill's Tumble", "Stone's Endurance", "Storm's Thunder"]),
    "Human": ("Versatile Origin Feat", []),
}

POINT_BUY_COSTS = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}
SAVE_CBS = set(SAVE_TO_CB.values())


class PersonaSanctumApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Persona Sanctum — 2024 D&D Persona Builder")
        self.geometry("1280x850")
        self.db = PersonaDatabase()

        self.var_condense = tk.StringVar(value="Condensed")
        self.var_level = tk.IntVar(value=1)
        self.var_name = tk.StringVar()
        self.var_class = tk.StringVar()
        self.var_subclass = tk.StringVar()
        self.var_species = tk.StringVar()
        self.var_species_sub = tk.StringVar()
        self.var_bg = tk.StringVar()
        self.var_custom_feat = tk.StringVar()
        self.var_custom_asi1 = tk.StringVar(value="Strength +2")
        self.var_custom_asi2 = tk.StringVar(value="Constitution +1")
        self.var_hp = tk.IntVar(value=10)
        self.var_ac = tk.StringVar()
        self.var_shield = tk.BooleanVar(value=False)
        self.var_score_mode = tk.StringVar(value="Direct")

        self.dynamic_choice_vars = {}
        self.score_vars = {ab: tk.IntVar(value=10) for ab in ABILITY_INDEX}
        self.prof_vars = {cb: tk.BooleanVar(value=False) for _, cb in SKILL_DEFS.values()}
        self.prof_checks = {}

        self.var_cls_start_eq = tk.BooleanVar(value=False)
        self.var_bg_start_eq = tk.BooleanVar(value=False)
        self.var_gold_override = tk.StringVar()
        self.magic_toggles = {k: tk.BooleanVar(value=(k == "Wondrous Items")) for k in ("Armor", "Weapons", "Ammunition", "Wondrous Items", "Adventuring Gear")}
        self.equip_cart = []
        self.attune_vars = [tk.StringVar(), tk.StringVar(), tk.StringVar()]
        self.selected_spells = []
        self.var_align_dd = tk.BooleanVar(value=True)
        self.var_align_choice = tk.StringVar(value="True Neutral")
        self.var_lang_dd = tk.BooleanVar(value=True)

        self._build_topbar()
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=8, pady=6)
        self.tabs = [ttk.Frame(self.nb) for _ in range(7)]
        titles = ["1. Identity, Species, Background & Class", "2. Stats & Skills", "3. Feats", "4. Equipment & Attunement", "5. Spells", "6. Bio & Persona", "7. Preview"]
        for t, title in zip(self.tabs, titles):
            self.nb.add(t, text=title)
        for fn in (self._build_tab1, self._build_tab2, self._build_tab3, self._build_tab4, self._build_tab5, self._build_tab6, self._build_tab7):
            fn()
'@ | Set-Content -Path "sheet_builder_gui.py" -Encoding UTF8
@'
    def _build_topbar(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=10, pady=6)
        ttk.Label(bar, text="Persona Sanctum", font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Label(bar, text="Text Condensation:").pack(side="left", padx=(24, 4))
        for mode in ("Full Text", "Condensed", "Max Shorthand"):
            ttk.Radiobutton(bar, text=mode, variable=self.var_condense, value=mode, command=self.on_core_change).pack(side="left", padx=4)
        ttk.Button(bar, text="Export Persona PDF", command=self.export_pdf).pack(side="right", padx=4)
        ttk.Button(bar, text="Refresh Preview", command=self.refresh_preview).pack(side="right", padx=4)

    def _build_tab1(self):
        left = ttk.Frame(self.tabs[0], padding=8)
        left.pack(side="left", fill="both", expand=True)
        right = ttk.LabelFrame(self.tabs[0], text="Species, Background, Class & Choice Reference", padding=8)
        right.pack(side="right", fill="both", expand=True, padx=6, pady=6)
        self.txt_ref = scrolledtext.ScrolledText(right, wrap="word", font=("Segoe UI", 9))
        self.txt_ref.pack(fill="both", expand=True)

        top_cols = ttk.Frame(left)
        top_cols.pack(fill="x", pady=2)
        col1 = ttk.LabelFrame(top_cols, text="Identity, Species & Background", padding=8)
        col1.pack(side="left", fill="both", expand=True, padx=(0, 4))
        col2 = ttk.LabelFrame(top_cols, text="Class & Subclass", padding=8)
        col2.pack(side="left", fill="both", expand=True, padx=(4, 0))

        ttk.Label(col1, text="Level (1-20):").grid(row=0, column=0, sticky="w", pady=3)
        ttk.Spinbox(col1, from_=1, to=20, textvariable=self.var_level, width=8, command=self.on_core_change).grid(row=0, column=1, sticky="w", pady=3)
        ttk.Label(col1, text="Persona Name:").grid(row=1, column=0, sticky="w", pady=3)
        ttk.Entry(col1, textvariable=self.var_name, width=26).grid(row=1, column=1, sticky="w", pady=3)
        ttk.Label(col1, text="Species:").grid(row=2, column=0, sticky="w", pady=3)
        self.cb_species = ttk.Combobox(col1, textvariable=self.var_species, values=self.db.species_list, state="readonly", width=24)
        self.cb_species.grid(row=2, column=1, sticky="w", pady=3)
        self.cb_species.bind("<<ComboboxSelected>>", lambda e: self.on_core_change())
        self.frm_species_sub = ttk.Frame(col1)
        self.frm_species_sub.grid(row=3, column=0, columnspan=2, sticky="ew", pady=2)
        ttk.Label(col1, text="Background:").grid(row=4, column=0, sticky="w", pady=3)
        self.cb_bg = ttk.Combobox(col1, textvariable=self.var_bg, values=["Custom Background (2024 DMG)"] + self.db.backgrounds_list, state="readonly", width=24)
        self.cb_bg.grid(row=4, column=1, sticky="w", pady=3)
        self.cb_bg.bind("<<ComboboxSelected>>", lambda e: self.on_core_change())

        self.frm_custom_bg = ttk.LabelFrame(col1, text="Custom Background (2024 DMG)", padding=6)
        self.frm_custom_bg.grid(row=5, column=0, columnspan=2, sticky="ew", pady=4)
        self.frm_custom_bg.grid_remove()
        origin_names = sorted(r["Name"] for r in self.db.feats_by_tier["Origin Feat"])
        ttk.Label(self.frm_custom_bg, text="Origin Feat:").grid(row=0, column=0, sticky="w")
        cb_cf = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_feat, values=origin_names, state="readonly", width=22)
        cb_cf.grid(row=0, column=1, sticky="w", padx=4)
        cb_cf.bind("<<ComboboxSelected>>", lambda e: self.sync_origin_feat())
        ttk.Label(self.frm_custom_bg, text="ASI (+2 / +1):").grid(row=1, column=0, sticky="w")
        ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_asi1, values=[f"{a} +2" for a in ABILITY_INDEX], state="readonly", width=13).grid(row=1, column=1, sticky="w", padx=4)
        ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_asi2, values=[f"{a} +1" for a in ABILITY_INDEX], state="readonly", width=13).grid(row=2, column=1, sticky="w", padx=4)

        ttk.Label(col2, text="Class:").grid(row=0, column=0, sticky="w", pady=3)
        self.cb_class = ttk.Combobox(col2, textvariable=self.var_class, values=self.db.classes, state="readonly", width=26)
        self.cb_class.grid(row=0, column=1, sticky="w", pady=3)
        self.cb_class.bind("<<ComboboxSelected>>", lambda e: self.on_core_change(reset_choices=True))
        ttk.Label(col2, text="Subclass:").grid(row=1, column=0, sticky="w", pady=3)
        self.cb_subclass = ttk.Combobox(col2, textvariable=self.var_subclass, state="readonly", width=26)
        self.cb_subclass.grid(row=1, column=1, sticky="w", pady=3)
        self.cb_subclass.bind("<<ComboboxSelected>>", lambda e: self.on_core_change())

        ch_box = ttk.LabelFrame(left, text="Class & Subclass Feature Choices (Ordered by Level 1–20)", padding=6)
        ch_box.pack(fill="both", expand=True, pady=(8, 0))
        ch_canvas = tk.Canvas(ch_box, highlightthickness=0)
        ch_scroll = ttk.Scrollbar(ch_box, orient="vertical", command=ch_canvas.yview)
        self.frm_dynamic_choices = ttk.Frame(ch_canvas)
        self.frm_dynamic_choices.bind("<Configure>", lambda e: ch_canvas.configure(scrollregion=ch_canvas.bbox("all")))
        ch_canvas.create_window((0, 0), window=self.frm_dynamic_choices, anchor="nw")
        ch_canvas.configure(yscrollcommand=ch_scroll.set)
        ch_canvas.pack(side="left", fill="both", expand=True)
        ch_scroll.pack(side="right", fill="y")

    def _build_tab2(self):
        frm = ttk.Frame(self.tabs[1], padding=10)
        frm.pack(fill="both", expand=True)
        ab_box = ttk.LabelFrame(frm, text="Ability Scores & Vitals", padding=8)
        ab_box.pack(fill="x", pady=4)
        mode_row = ttk.Frame(ab_box)
        mode_row.pack(fill="x", pady=2)
        for m in ("Direct", "Point Buy (27)", "Standard Array", "4d6 Drop Low"):
            ttk.Radiobutton(mode_row, text=m, variable=self.var_score_mode, value=m, command=self.update_point_buy_label).pack(side="left", padx=6)
        ttk.Button(mode_row, text="Apply / Roll", command=self.roll_scores).pack(side="right")
        self.lbl_pb = ttk.Label(ab_box, text="Point Buy Remaining: 27 / 27")
        self.lbl_pb.pack(anchor="w")
        grid_ab = ttk.Frame(ab_box)
        grid_ab.pack(fill="x", pady=4)
        for idx, ab in enumerate(ABILITY_INDEX):
            ttk.Label(grid_ab, text=ab[:3].upper()).grid(row=0, column=idx, padx=8)
            ttk.Spinbox(grid_ab, from_=3, to=20, textvariable=self.score_vars[ab], width=6, command=self.update_point_buy_label).grid(row=1, column=idx, padx=8)
        vit = ttk.Frame(ab_box)
        vit.pack(fill="x", pady=4)
        ttk.Label(vit, text="Max HP:").pack(side="left")
        ttk.Spinbox(vit, from_=1, to=999, textvariable=self.var_hp, width=6).pack(side="left", padx=4)
        ttk.Button(vit, text="Roll Hit Dice HP", command=self.roll_hit_die_hp).pack(side="left", padx=4)
        ttk.Button(vit, text="Avg HP", command=self.avg_hit_die_hp).pack(side="left", padx=2)
        ttk.Label(vit, text="AC Override:").pack(side="left", padx=(14, 0))
        ttk.Entry(vit, textvariable=self.var_ac, width=5).pack(side="left", padx=4)
        ttk.Checkbutton(vit, text="Shield (+2)", variable=self.var_shield).pack(side="left", padx=6)
        sk_frame = ttk.LabelFrame(frm, text="Saving Throws (Class-Locked) & Skills", padding=8)
        sk_frame.pack(fill="both", expand=True, pady=6)
        self.lbl_skill_rules = ttk.Label(sk_frame, text="Select Class & Background to highlight allowed skills.", font=("Segoe UI", 8, "italic"))
        self.lbl_skill_rules.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))
        for idx, (sk_key, (_, cb_name)) in enumerate(SKILL_DEFS.items()):
            r, c = divmod(idx, 4)
            chk = ttk.Checkbutton(sk_frame, text=SKILL_LABELS[sk_key], variable=self.prof_vars[cb_name])
            if cb_name in SAVE_CBS:
                chk.configure(state="disabled")
            chk.grid(row=r + 1, column=c, sticky="w", padx=8, pady=2)
            self.prof_checks[cb_name] = chk
'@ | Add-Content -Path "sheet_builder_gui.py" -Encoding UTF8
@'
    def _build_tab3(self):
        left, right = ttk.Frame(self.tabs, padding=8), ttk.LabelFrame(self.tabs, text="Feat Description", padding=8)
        left.pack(side="left", fill="both", expand=True)
        right.pack(side="right", fill="both", expand=True, padx=6, pady=6)
        self.txt_feat_desc = scrolledtext.ScrolledText(right, wrap="word", font=("Segoe UI", 9))
        self.txt_feat_desc.pack(fill="both", expand=True)
        ft_frame = ttk.LabelFrame(left, text="Feats by Tier & Unlock Progression", padding=8)
        ft_frame.pack(fill="x", pady=6)
        self.feat_vars, self.feat_combos, self.feat_tier_lbls = {}, {}, {}
        for r_idx, tier in enumerate(["Origin Feat", "General Feat", "Fighting Style Feat", "Epic Boon Feat"]):
            lbl = ttk.Label(ft_frame, text=f"{tier}:", width=26)
            lbl.grid(row=r_idx, column=0, sticky="w", pady=5)
            self.feat_tier_lbls[tier], v = lbl, tk.StringVar()
            self.feat_vars[tier] = v
            cb = ttk.Combobox(ft_frame, textvariable=v, values=[""] + sorted(r["Name"] for r in self.db.feats_by_tier[tier]), state="readonly", width=32)
            cb.grid(row=r_idx, column=1, sticky="w", padx=6, pady=5)
            cb.bind("<<ComboboxSelected>>", lambda e, var=v: self.show_feat_desc(var.get()))
            self.feat_combos[tier] = cb

    def _build_tab4(self):
        left, right = ttk.Frame(self.tabs, padding=8), ttk.Frame(self.tabs, padding=8)
        left.pack(side="left", fill="both", expand=True)
        right.pack(side="right", fill="both", expand=True)
        top_eq = ttk.LabelFrame(left, text="Starting Equipment & Gold Wallet", padding=6)
        top_eq.pack(fill="x", pady=4)
        ttk.Checkbutton(top_eq, text="Populate Class Starting Equipment", variable=self.var_cls_start_eq, command=self.apply_starting_gear).pack(anchor="w")
        ttk.Checkbutton(top_eq, text="Populate Background Starting Equipment", variable=self.var_bg_start_eq, command=self.apply_starting_gear).pack(anchor="w")
        g_row = ttk.Frame(top_eq)
        g_row.pack(fill="x", pady=3)
        self.lbl_gold = ttk.Label(g_row, text="Gold Wallet: 100.00 GP", font=("Segoe UI", 9, "bold"))
        self.lbl_gold.pack(side="left")
        ttk.Label(g_row, text="Custom GP:").pack(side="left", padx=(12, 2))
        ttk.Entry(g_row, textvariable=self.var_gold_override, width=7).pack(side="left")
        ttk.Button(g_row, text="Set", command=self.recalc_gold).pack(side="left", padx=4)
        cat_box = ttk.LabelFrame(left, text="Add Equipment by Category", padding=6)
        cat_box.pack(fill="x", pady=4)
        self.eq_combos = {}
        for r_idx, cat in enumerate(["Armor", "Weapons", "Ammunition", "Wondrous Items", "Adventuring Gear"]):
            ttk.Label(cat_box, text=f"{cat}:").grid(row=r_idx, column=0, sticky="w", pady=3)
            cb = ttk.Combobox(cat_box, state="readonly", width=34)
            cb.grid(row=r_idx, column=1, padx=4, pady=3)
            cb.bind("<<ComboboxSelected>>", lambda e, c=cat: self.on_eq_select(c))
            self.eq_combos[cat] = cb
            ttk.Checkbutton(cat_box, text="Magical", variable=self.magic_toggles[cat], command=lambda c=cat: self.refresh_eq_dropdown(c)).grid(row=r_idx, column=2, padx=4)
            ttk.Button(cat_box, text="Add", width=6, command=lambda c=cat: self.add_equipment(c)).grid(row=r_idx, column=3, padx=2)
            self.refresh_eq_dropdown(cat)
        self.eq_combos["Ammunition"].configure(state="disabled")
        att_box = ttk.LabelFrame(left, text="Attunement Slots (Populated from Equipment List)", padding=6)
        att_box.pack(fill="x", pady=4)
        self.attune_combos = [ttk.Combobox(att_box, textvariable=self.attune_vars[i], state="readonly", width=36) for i in range(3)]
        for i, acb in enumerate(self.attune_combos):
            ttk.Label(att_box, text=f"Slot {i+1}:").grid(row=i, column=0, sticky="w", pady=2)
            acb.grid(row=i, column=1, padx=4, pady=2)
        desc_box, list_box = ttk.LabelFrame(right, text="Item Description", padding=6), ttk.LabelFrame(right, text="Persona Equipment List", padding=6)
        desc_box.pack(fill="both", expand=True, pady=(0, 4))
        list_box.pack(fill="both", expand=True, pady=(4, 0))
        self.txt_eq_desc, self.lst_equip = scrolledtext.ScrolledText(desc_box, height=11, wrap="word", font=("Segoe UI", 9)), tk.Listbox(list_box, height=11)
        self.txt_eq_desc.pack(fill="both", expand=True)
        self.lst_equip.pack(fill="both", expand=True)
        ttk.Button(list_box, text="Remove Selected Item", command=self.remove_equipment).pack(anchor="e", pady=4)

    def _build_tab5(self):
        left, right = ttk.Frame(self.tabs, padding=8), ttk.LabelFrame(self.tabs, text="Spell Description", padding=8)
        left.pack(side="left", fill="both", expand=True)
        right.pack(side="right", fill="both", expand=True, padx=6, pady=6)
        self.txt_spell_desc = scrolledtext.ScrolledText(right, wrap="word", font=("Segoe UI", 9))
        self.txt_spell_desc.pack(fill="both", expand=True)
        src_box = ttk.LabelFrame(left, text="Spells by Source (Species, Feats, Class & Subclass)", padding=6)
        src_box.pack(fill="x", pady=4)
        self.lbl_auto_spells = ttk.Label(src_box, text="Select Class & Level to filter unlocked class spells.", wraplength=520, justify="left")
        self.lbl_auto_spells.pack(anchor="w", pady=4)
        add_box = ttk.LabelFrame(left, text="Add Prepared / Known Spell (Filtered by Class & Level)", padding=6)
        add_box.pack(fill="both", expand=True, pady=4)
        self.cb_spell = ttk.Combobox(add_box, state="readonly", width=38)
        self.cb_spell.pack(anchor="w", pady=3)
        self.cb_spell.bind("<<ComboboxSelected>>", lambda e: self.show_spell_desc(self.cb_spell.get()))
        ttk.Button(add_box, text="Add Spell to Sheet", command=self.add_spell).pack(anchor="w", pady=2)
        self.lst_spells = tk.Listbox(add_box, height=14)
        self.lst_spells.pack(fill="both", expand=True, pady=4)
        self.lst_spells.bind("<<ListboxSelect>>", lambda e: self.on_spell_list_select())
        ttk.Button(add_box, text="Remove Selected Spell", command=self.remove_spell).pack(anchor="e")

    def _build_tab6(self):
        frm = ttk.Frame(self.tabs, padding=10)
        frm.pack(fill="both", expand=True)
        ttk.Label(frm, text="Appearance (Template Box: 184 × 70 pt — ~7 lines)").pack(anchor="w")
        self.txt_appear = tk.Text(frm, width=42, height=6, wrap="word", font=("Consolas", 9))
        self.txt_appear.pack(anchor="w", pady=(2, 8))
        ttk.Label(frm, text="Backstory & Personality (Template Box: 184 × 142 pt — ~15 lines)").pack(anchor="w")
        self.txt_backstory = tk.Text(frm, width=42, height=13, wrap="word", font=("Consolas", 9))
        self.txt_backstory.pack(anchor="w", pady=(2, 8))
        al_row, lg_row = ttk.Frame(frm), ttk.Frame(frm)
        al_row.pack(anchor="w", pady=4)
        lg_row.pack(anchor="w", pady=4)
        ttk.Checkbutton(al_row, text="Alignment Dropdown (Uncheck for Custom Text):", variable=self.var_align_dd, command=self.toggle_bio_inputs).pack(side="left")
        self.cb_align, self.ent_align = ttk.Combobox(al_row, textvariable=self.var_align_choice, values=ALIGNMENTS, state="readonly", width=24), ttk.Entry(al_row, width=32)
        self.cb_align.pack(side="left", padx=6)
        ttk.Checkbutton(lg_row, text="Languages Dropdown (Uncheck for Custom Text):", variable=self.var_lang_dd, command=self.toggle_bio_inputs).pack(side="left")
        self.cb_lang, self.btn_add_lang = ttk.Combobox(lg_row, values=LANGUAGES_2024, state="readonly", width=22), ttk.Button(lg_row, text="Add Language", command=self.add_language)
        self.cb_lang.pack(side="left", padx=6)
        self.btn_add_lang.pack(side="left")
        self.txt_langs = tk.Text(frm, width=42, height=3, wrap="word", font=("Consolas", 9))
        self.txt_langs.insert("1.0", "Common")
        self.txt_langs.pack(anchor="w", pady=4)
'@ | Add-Content -Path "sheet_builder_gui.py" -Encoding UTF8
@'
    def _build_tab7(self):
        top = ttk.Frame(self.tabs, padding=6)
        top.pack(fill="x")
        ttk.Button(top, text="Render Preview", command=self.refresh_preview).pack(side="left", padx=4)
        ttk.Button(top, text="Pop Out Preview Window", command=self.popout_preview).pack(side="left", padx=4)
        self.preview_canvas = tk.Canvas(self.tabs, bg="#2b2b2b")
        self.preview_canvas.pack(fill="both", expand=True, padx=8, pady=8)

    def on_dynamic_choice_selected(self, choice_name):
        row = self.db.get_choice_row(choice_name) if choice_name else None
        if row:
            self.txt_ref.delete("1.0", "end")
            self.txt_ref.insert("1.0", f"=== Selected Choice: {choice_name} ===\n\n{format_reference_text(row, self.var_condense.get())}")

    def sync_origin_feat(self):
        feat = self.var_custom_feat.get() if self.var_bg.get() == "Custom Background (2024 DMG)" else self.db.bg_meta.get(self.var_bg.get(), {}).get("feat", "")
        if feat:
            self.feat_vars["Origin Feat"].set(feat)
        self.show_feat_desc(self.feat_vars["Origin Feat"].get())

    def roll_hit_die_hp(self):
        hd, lvl, con_mod = self.db.class_meta.get(self.var_class.get(), {}).get("hd", 8), self.var_level.get(), (self.score_vars["Constitution"].get() - 10) // 2
        self.var_hp.set(max(1, hd + con_mod + sum(max(1, random.randint(1, hd) + con_mod) for _ in range(lvl - 1))))

    def avg_hit_die_hp(self):
        hd, lvl, con_mod = self.db.class_meta.get(self.var_class.get(), {}).get("hd", 8), self.var_level.get(), (self.score_vars["Constitution"].get() - 10) // 2
        self.var_hp.set(max(1, (hd + con_mod) + max(0, lvl - 1) * max(1, (hd // 2) + 1 + con_mod)))

    def on_core_change(self, reset_choices=False):
        cls_name, lvl, cmode = self.var_class.get(), self.var_level.get(), self.var_condense.get()
        subs = sorted(self.db.subclasses_by_class.get(cls_name, []))
        self.cb_subclass.configure(values=subs)
        if self.var_subclass.get() not in subs:
            self.var_subclass.set(subs if subs else "")
        cmeta, bmeta = self.db.class_meta.get(cls_name, {}), self.db.bg_meta.get(self.var_bg.get(), {})
        locked_saves = {SAVE_TO_CB[s] for s in cmeta.get("saves", []) if s in SAVE_TO_CB}
        for cb_name in SAVE_CBS:
            self.prof_vars[cb_name].set(cb_name in locked_saves)
        for sk in bmeta.get("skills", []):
            if sk.lower() in SKILL_NAME_TO_CB:
                self.prof_vars[SKILL_NAME_TO_CB[sk.lower()]].set(True)
        self.lbl_skill_rules.configure(text=f"Choose {cmeta.get('skill_count', 2)} from: {', '.join(cmeta.get('skill_pool', [])) or 'Any'} | BG Skills: {', '.join(bmeta.get('skills', [])) or 'None'}")
        self.feat_tier_lbls["Origin Feat"].configure(text="Origin Feat (Unlocked):")
        self.feat_tier_lbls["General Feat"].configure(text="General Feat (Unlocked):" if lvl >= 4 else "General Feat (Unlocks Lvl 4):")
        self.feat_tier_lbls["Fighting Style Feat"].configure(text="Fighting Style (Unlocked):" if cls_name in ("Fighter", "Paladin", "Ranger") else "Fighting Style (Class Req):")
        self.feat_tier_lbls["Epic Boon Feat"].configure(text="Epic Boon (Unlocked):" if lvl >= 19 else "Epic Boon (Unlocks Lvl 19):")
        for w in self.frm_species_sub.winfo_children():
            w.destroy()
        sp = self.var_species.get()
        if sp in SPECIES_SUBCHOICES:
            lbl_txt, opts = SPECIES_SUBCHOICES[sp]
            ttk.Label(self.frm_species_sub, text=f"{sp} {lbl_txt}:").pack(side="left")
            ttk.Combobox(self.frm_species_sub, textvariable=self.var_species_sub, values=opts or sorted(r["Name"] for r in self.db.feats_by_tier["Origin Feat"]), state="readonly", width=22).pack(side="left", padx=6)
        self.frm_custom_bg.grid() if self.var_bg.get() == "Custom Background (2024 DMG)" else self.frm_custom_bg.grid_remove()
        self.sync_origin_feat()

        prev_vals = {} if reset_choices else {k: v.get() for k, v in self.dynamic_choice_vars.items()}
        for w in self.frm_dynamic_choices.winfo_children():
            w.destroy()
        self.dynamic_choice_vars = {}
        dyn_choices = self.db.get_dynamic_class_choices(cls_name, self.var_subclass.get(), lvl)
        if not dyn_choices:
            ttk.Label(self.frm_dynamic_choices, text="No multi-option class/subclass choices unlocked at this level.", font=("Segoe UI", 8, "italic")).grid(row=0, column=0, sticky="w", pady=4)
        else:
            for r_idx, ch in enumerate(dyn_choices):
                lbl, opts = ch["label"], [""] + ch["options"]
                ttk.Label(self.frm_dynamic_choices, text=f"{lbl}:").grid(row=r_idx, column=0, sticky="w", pady=3, padx=(2, 8))
                v = tk.StringVar(value=prev_vals.get(lbl, "") if prev_vals.get(lbl, "") in opts else "")
                self.dynamic_choice_vars[lbl] = v
                cb = ttk.Combobox(self.frm_dynamic_choices, textvariable=v, values=opts, state="readonly", width=36)
                cb.grid(row=r_idx, column=1, sticky="w", pady=3)
                cb.bind("<<ComboboxSelected>>", lambda e, var=v: self.on_dynamic_choice_selected(var.get()))

        max_sp = 0 if cls_name in ("Barbarian", "Fighter", "Monk", "Rogue") else (min(5, (lvl + 1) // 2) if cls_name == "Warlock" else (min(5, (lvl + 3) // 4) if cls_name in ("Artificer", "Paladin", "Ranger") else min(9, (lvl + 1) // 2)))
        sp_vals = self.db.get_spells_for_class(cls_name, max_sp)
        self.cb_spell.configure(values=sp_vals)
        self.lbl_auto_spells.configure(text=f"Showing {len(sp_vals)} {cls_name or 'All'} spells up to Spell Level {max_sp}.")
        ref_parts = [f"=== {lbl}: {key} ===\n{format_reference_text(r, cmode)}\n" for lbl, key in [("Species", sp), ("Background", self.var_bg.get())] for r in self.db.sb_cond if r.get("Name", "").strip().lower() == key.lower()]
        ref_parts += [f"[{r.get('Level', '')}] {r['Name']}\n{format_reference_text(r, cmode)}\n" for r in self.db.get_auto_class_features(cls_name, self.var_subclass.get(), lvl)]
        self.txt_ref.delete("1.0", "end")
        self.txt_ref.insert("1.0", "\n".join(ref_parts))
        self.recalc_gold()
'@ | Add-Content -Path "sheet_builder_gui.py" -Encoding UTF8


