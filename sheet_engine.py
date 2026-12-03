import sys
import csv
import json
import os
import re
import pymupdf
SCRIPT_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
PARENT_DIR = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(SCRIPT_DIR)
USER_ENGINE_DIR = os.path.join(PARENT_DIR, "user_data")
_ACTIVE_ENGINE = USER_ENGINE_DIR if os.path.isdir(os.path.join(USER_ENGINE_DIR, "output")) else os.path.join(SCRIPT_DIR, "shorthand_engine")
SHORTHAND_OUT = os.path.join(_ACTIVE_ENGINE, "output")
CONDENSED_DIR = os.path.join(SHORTHAND_OUT, "Condensed")
REF_DATA_DIR = os.path.join(_ACTIVE_ENGINE, "reference_data", "data")
PERSONAS_DIR = os.path.join(PARENT_DIR, "Personas")
os.makedirs(PERSONAS_DIR, exist_ok=True)
DEFAULT_2024_SOURCES = {"XPHB","AU","XDMG","XMM","EFA","FRHoF","FRAiF","NF","BGG","PSX","ABH","LFL","RHW","PL","WoW","HBTD","UtHftLH","ScoEE","DrDe","BQGT","HotB","AUD","XMtS"}
ALLOWED_SOURCES = set(DEFAULT_2024_SOURCES)
RARITY_ORDER = {"none": 0, "common": 1, "uncommon": 2, "rare": 3, "very rare": 4, "legendary": 5, "artifact": 6}
ABILITY_INDEX = {"Strength": 1, "Dexterity": 2, "Constitution": 3, "Intelligence": 4, "Wisdom": 5, "Charisma": 6}
AB_SHORT_TO_FULL = {"str": "Strength", "dex": "Dexterity", "con": "Constitution", "int": "Intelligence", "wis": "Wisdom", "cha": "Charisma"}
SAVE_TO_CB = {"Strength": "Proficiency1", "Dexterity": "Proficiency3", "Constitution": "Proficiency7", "Intelligence": "Proficiency8", "Wisdom": "Proficiency14", "Charisma": "Proficiency20"}
SKILL_DEFS = {
    "Skill1": ("Strength", "Proficiency1"), "Skill2": ("Strength", "Proficiency2"),
    "Skill3": ("Dexterity", "Proficiency3"), "Skill4": ("Dexterity", "Proficiency4"),
    "Skill5": ("Dexterity", "Proficiency5"), "Skill6": ("Dexterity", "Proficiency6"),
    "Skill7": ("Constitution", "Proficiency7"),
    "Skill8": ("Intelligence", "Proficiency8"), "Skill9": ("Intelligence", "Proficiency9"),
    "Skill10": ("Intelligence", "Proficiency10"), "Skill11": ("Intelligence", "Proficiency11"),
    "Skill12": ("Intelligence", "Proficiency12"), "Skill13": ("Intelligence", "Proficiency13"),
    "Skill14": ("Wisdom", "Proficiency14"), "Skill15": ("Wisdom", "Proficiency15"),
    "Skill16": ("Wisdom", "Proficiency16"), "Skill17": ("Wisdom", "Proficiency17"),
    "Skill18": ("Wisdom", "Proficiency18"), "Skill19": ("Wisdom", "Proficiency19"),
    "Skill20": ("Charisma", "Proficiency20"), "Skill21": ("Charisma", "Proficiency21"),
    "Skill22": ("Charisma", "Proficiency22"), "Skill23": ("Charisma", "Proficiency23"),
    "Skill24": ("Charisma", "Proficiency24"),
}
SKILL_NAME_TO_CB = {
    "athletics": "Proficiency2", "acrobatics": "Proficiency4", "sleight of hand": "Proficiency5",
    "stealth": "Proficiency6", "arcana": "Proficiency9", "history": "Proficiency10",
    "investigation": "Proficiency11", "nature": "Proficiency12", "religion": "Proficiency13",
    "animal handling": "Proficiency15", "insight": "Proficiency16", "medicine": "Proficiency17",
    "perception": "Proficiency18", "survival": "Proficiency19", "deception": "Proficiency21",
    "intimidation": "Proficiency22", "performance": "Proficiency23", "persuasion": "Proficiency24",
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
    return max(matches)[-1]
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
    ab_map = {"str": "Strength", "dex": "Dexterity", "con": "Constitution", "int": "Intelligence", "wis": "Wisdom", "cha": "Charisma"}
    text = re.sub(r"\{@actSave\s+([a-zA-Z]+)\}", lambda m: f"{ab_map.get(m.group(1).lower(), m.group(1).title())} Saving Throw", text)
    text = re.sub(r"\{@actSaveFail(?:\s+\d+)?\}", "Failure:", text)
    text = re.sub(r"\{@actSaveSuccess(?:\s+\d+)?\}", "Success:", text)
    text = re.sub(r"\{@actSaveSuccessOrFail\}", "Failure or Success:", text)
    text = re.sub(r"\{@actTrigger\}", "Trigger:", text)
    text = re.sub(r"\{@actResponse(?:\s+d)?\}", "Response:", text)
    def _atkr(m):
        parts = [p.strip().lower() for p in m.group(1).split(",")]
        has_m, has_r = "m" in parts, "r" in parts
        kind = "Melee or Ranged" if (has_m and has_r) else ("Melee" if has_m else ("Ranged" if has_r else ""))
        src = "Spell" if "s" in parts else "Weapon"
        return f"{kind} {src} Attack Roll:".strip()
    text = re.sub(r"\{@atkr\s+([^}]+)\}", _atkr, text)
    text = re.sub(r"\{@atk\s+([^}]+)\}", _atkr, text)
    text = re.sub(r"\{@h\}", "Hit: ", text)
    text = re.sub(r"\{@dc\s+([^|}]+)(?:\|[^}]*)?\}", r"DC \1", text)
    text = re.sub(r"\{@hit\s+([+-]?\d+)\}", lambda m: m.group(1) if m.group(1).startswith(("+", "-")) else f"+{m.group(1)}", text)
    def _fmt_filter(m):
        disp, _, filt = m.group(1).strip(), m.group(2), m.group(3)
        if disp:
            return disp
        kv = dict(p.split("=", 1) for p in filt.split("|") if "=" in p)
        rar = kv.get("rarity", "").replace(";", "/").title()
        tps = [t.strip() for t in kv.get("type", "").split(";") if t.strip()]
        inc = [t.title() for t in tps if not t.startswith("!")]
        exc = [t[1:].title() for t in tps if t.startswith("!")]
        base = f"Any {rar} {', '.join(inc) if inc else 'Magic Item'}".strip()
        return f"{base} (excl. {', '.join(exc)})" if exc else base
    text = re.sub(r"\{@filter\s*([^|}]*)\|([^|}]*)(?:\|([^}]*))?\}", _fmt_filter, text)
    text = re.sub(r"\{@book\s+(\d+)\|([^|}]+)(?:\|[^}]*)?\}", r"Chapter \1: \2", text)
    text = re.sub(r"\{@[a-zA-Z]+\s*([^|}]+)(?:\|[^}]*)?\}", r"\1", text)
    text = re.sub(r"\{@filter\s+([^|}]+)\|[^}]+\}", r"\1", text)
    text = re.sub(r"\{=[a-zA-Z0-9_]+\}", "", text)
    text = re.sub(r"@([TS])\b", lambda m: "Touch" if m.group(1) == "T" else "Self", text)
    text = re.sub(r"\{@[a-zA-Z]+\}", "", text)
    return text
def flatten_entries(entries):
    blocks = []
    if isinstance(entries, str):
        t = strip_5etools(entries).strip()
        if t:
            blocks.append(t)
    elif isinstance(entries, list):
        for item in entries:
            sub = flatten_entries(item)
            if sub:
                blocks.append(sub)
    elif isinstance(entries, dict):
        etype = entries.get("type", "")
        name = strip_5etools(entries.get("name", "")).strip()
        if etype == "table":
            def _cell_txt(c):
                return flatten_entries(c).replace("\n", " ").strip() if isinstance(c, (dict, list)) else strip_5etools(str(c)).strip()
            tlines = []
            if entries.get("caption"):
                tlines.append(f"[{strip_5etools(entries['caption'])}]")
            if entries.get("colLabels"):
                tlines.append(" | ".join(_cell_txt(c) for c in entries["colLabels"]))
            for row in entries.get("rows", []):
                cells = row.get("row", []) if isinstance(row, dict) else row
                tlines.append(" | ".join(_cell_txt(c) for c in cells))
            if tlines:
                blocks.append("\n".join(tlines))
        elif etype == "list":
            litems = []
            for it in entries.get("items", []):
                if isinstance(it, dict):
                    iname = strip_5etools(it.get("name", "")).strip().rstrip(":")
                    ibody = flatten_entries(it.get("entries") or it.get("entry") or "")
                    litems.append(f"• {iname}: {ibody}" if iname and ibody else f"• {iname or ibody}")
                else:
                    litems.append(f"• {flatten_entries(it)}")
            if litems:
                blocks.append("\n".join(litems))
        else:
            inner_parts = []
            if isinstance(entries.get("entry"), str):
                inner_parts.append(strip_5etools(entries["entry"]).strip())
            if "entries" in entries:
                inner_parts.append(flatten_entries(entries["entries"]))
            if "items" in entries:
                inner_parts.append(flatten_entries(entries["items"]))
            body = "\n\n".join(p for p in inner_parts if p)
            if name and body:
                blocks.append(f"{name}. {body}" if etype == "entries" and len(body) < 160 and "\n" not in body else f"{name}:\n{body}")
            elif name or body:
                blocks.append(name or body)
    return "\n\n".join(b for b in blocks if b)
def _condense_hb(orig):
    if not orig:
        return orig
    out = orig
    for term in sorted(SHORTHAND_GLOSSARY.keys(), key=len, reverse=True):
        pref, comp = SHORTHAND_GLOSSARY[term]
        tok = comp or pref
        if tok and tok.lower() != term.lower():
            out = re.sub(rf"(?<![\w(])({re.escape(term)}s?)(?![\w)])", tok, out, flags=re.IGNORECASE)
    return out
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
def _engine_path(*rel_parts):
    user_p = os.path.join(USER_ENGINE_DIR, *rel_parts)
    if os.path.isfile(user_p) and os.path.getsize(user_p) > 0:
        return user_p
    return os.path.join(SCRIPT_DIR, "shorthand_engine", *rel_parts)
def _engine_dir(*rel_parts):
    user_d = os.path.join(USER_ENGINE_DIR, *rel_parts)
    if os.path.isdir(user_d) and os.listdir(user_d):
        return user_d
    return os.path.join(SCRIPT_DIR, "shorthand_engine", *rel_parts)
HOMEBREW_DIRS = [os.path.join(SCRIPT_DIR, "user_data", "homebrew"), os.path.join(USER_ENGINE_DIR, "homebrew")]
def _load_homebrew_bundles():
    out, seen_fn = [], set()
    for hdir in HOMEBREW_DIRS:
        if not os.path.isdir(hdir): continue
        for fn in sorted(os.listdir(hdir)):
            if fn.lower().endswith(".json") and fn not in seen_fn:
                d = _read_json(os.path.join(hdir, fn))
                if isinstance(d, dict) and "_meta" in d:
                    out.append(d); seen_fn.add(fn)
    return out

def get_available_books():
    b14, b24, seen = [], [], set()
    for b in _read_json(_engine_path("reference_data", "data", "books.json")).get("book", []) + _read_json(_engine_path("reference_data", "data", "adventures.json")).get("adventure", []):
        bid = (b.get("id") or b.get("source") or "").strip()
        if bid and bid not in seen:
            seen.add(bid); pub = str(b.get("published") or "")
            (b24 if pub >= "2024-09-17" else b14).append({"id": bid, "abbr": bid, "name": b.get("name", bid), "published": pub, "is_homebrew": False})
    for hb in _load_homebrew_bundles():
        ed = str(hb.get("_meta", {}).get("edition", "")).lower()
        for s in hb.get("_meta", {}).get("sources", []):
            sid = (s.get("json") or "").strip()
            if sid and sid not in seen:
                seen.add(sid); ver = str(s.get("version") or "")
                (b24 if (ed == "one" or ver >= "2024-09-17") else b14).append({"id": sid, "abbr": (s.get("abbreviation") or sid).strip(), "name": (s.get("full") or sid).strip(), "published": ver, "is_homebrew": True})
    ua_sources = set()
    for rel in ("races.json", "backgrounds.json", "feats.json"):
        jd = _read_json(_engine_path("reference_data", "data", rel))
        for lst in jd.values():
            if isinstance(lst, list):
                for item in lst:
                    if isinstance(item, dict) and str(item.get("source", "")).startswith("UA"):
                        ua_sources.add(item["source"].strip())
    cdir = _engine_dir("reference_data", "data", "class")
    if os.path.isdir(cdir):
        for fn in os.listdir(cdir):
            if fn.endswith(".json"):
                jd = _read_json(os.path.join(cdir, fn))
                for lst in jd.values():
                    if isinstance(lst, list):
                        for item in lst:
                            if isinstance(item, dict) and str(item.get("source", "")).startswith("UA"):
                                ua_sources.add(item["source"].strip())
    for uid in sorted(ua_sources):
        if uid not in seen:
            seen.add(uid)
            pretty = re.sub(r"([a-z])([A-Z])", r"\1 \2", re.sub(r"^UA(\d{4})?", lambda m: f"Unearthed Arcana ({m.group(1)}): " if m.group(1) else "Unearthed Arcana: ", uid)).strip(": ")
            yr = uid[2:6] if len(uid) >= 6 and uid[2:6].isdigit() else "2017"
            (b24 if yr >= "2024" else b14).append({"id": uid, "abbr": uid, "name": pretty, "published": f"{yr}-01-01", "is_homebrew": False})
    ALLOW_2014 = {
        "PHB", "XGE", "TCE", "MPMM", "FTD", "BGG", "BMT",
        "SCAG", "ERLW", "EGW", "GGR", "MOT", "VRGR", "SCC",
        "AAG", "SatO", "DSotDQ", "AI", "WBtW", "LR", "OGA", "AWM"
    }
    ALLOW_2024 = {
        "XPHB", "FRHoF", "EFA", "AU", "UA", "DnDBeyondDrops", "ABH", "LFL", "RHW", "WoW"
    }
    b14 = [b for b in b14 if b["id"] in ALLOW_2014 or b["id"].upper().startswith("UA") or "unearthed arcana" in b["name"].lower()]
    b24 = [b for b in b24 if b["id"] in ALLOW_2024 or b["id"].upper().startswith("UA") or "unearthed arcana" in b["name"].lower()]
    return sorted(b14, key=lambda x: x["name"].lower()), sorted(b24, key=lambda x: x["name"].lower())
def _parse_prof_choices(skill_list, tool_list):
    all_skills = sorted(k.title() for k in SKILL_NAME_TO_CB)
    artisans = [
        "Alchemist's Supplies", "Brewer's Supplies", "Calligrapher's Supplies",
        "Carpenter's Tools", "Cartographer's Tools", "Cobbler's Tools",
        "Cook's Utensils", "Glassblower's Tools", "Jeweler's Tools",
        "Leatherworker's Tools", "Mason's Tools", "Painter's Supplies",
        "Potter's Tools", "Smith's Tools", "Tinker's Tools",
        "Weaver's Tools", "Woodcarver's Tools",
    ]
    instruments = ["Bagpipes", "Drum", "Dulcimer", "Flute", "Horn", "Lute", "Lyre", "Pan Flute", "Shawm", "Viol"]
    gaming = ["Dice Set", "Dragonchess Set", "Playing Card Set", "Three-Dragon Ante Set"]
    all_tools = sorted(artisans + instruments + gaming + ["Disguise Kit", "Forgery Kit", "Herbalism Kit", "Navigator's Tools", "Poisoner's Kit", "Thieves' Tools"])

    fixed_skills, skill_choices = [], []
    for sp in (skill_list or []):
        if not isinstance(sp, dict): continue
        for k, v in sp.items():
            if k == "choose" and isinstance(v, dict):
                cnt = int(v.get("count", 1) or 1)
                pool = [s.title() for s in v.get("from", []) if s.lower() in SKILL_NAME_TO_CB] or all_skills
                for i in range(cnt):
                    skill_choices.append({"label": "Skill Choice" if cnt == 1 else f"Skill Choice #{i+1}", "options": sorted(dict.fromkeys(pool))})
            elif k == "any" and isinstance(v, int):
                for i in range(v):
                    skill_choices.append({"label": "Skill Choice" if v == 1 else f"Skill Choice #{i+1}", "options": all_skills})
            elif v is True and k.lower() in SKILL_NAME_TO_CB and k.title() not in fixed_skills:
                fixed_skills.append(k.title())

    fixed_tools, tool_choices = [], []
    for tp in (tool_list or []):
        if not isinstance(tp, dict): continue
        for k, v in tp.items():
            if k == "choose" and isinstance(v, dict):
                cnt = int(v.get("count", 1) or 1)
                pool = []
                for item in v.get("from", []):
                    il = str(item).lower()
                    if "artisan" in il: pool.extend(artisans)
                    elif "musical" in il or "instrument" in il: pool.extend(instruments)
                    elif "gaming" in il: pool.extend(gaming)
                    else: pool.append(strip_5etools(str(item)).title())
                pool = sorted(dict.fromkeys(pool)) or all_tools
                for i in range(cnt):
                    tool_choices.append({"label": "Tool Choice" if cnt == 1 else f"Tool Choice #{i+1}", "options": pool})
            elif k == "anyArtisansTool" and isinstance(v, int):
                for i in range(v): tool_choices.append({"label": "Artisan's Tools" if v == 1 else f"Artisan's Tools #{i+1}", "options": artisans})
            elif k == "anyMusicalInstrument" and isinstance(v, int):
                for i in range(v): tool_choices.append({"label": "Musical Instrument" if v == 1 else f"Musical Instrument #{i+1}", "options": instruments})
            elif k == "anyGamingSet" and isinstance(v, int):
                for i in range(v): tool_choices.append({"label": "Gaming Set" if v == 1 else f"Gaming Set #{i+1}", "options": gaming})
            elif k == "any" and isinstance(v, int):
                for i in range(v): tool_choices.append({"label": "Tool Choice" if v == 1 else f"Tool Choice #{i+1}", "options": all_tools})
            elif v is True:
                tname = re.sub(r"(?<=['’])([A-Z])", lambda m: m.group(1).lower(), strip_5etools(k).title())
                tl = tname.lower()
                if "gaming set" in tl:
                    tool_choices.append({"label": "Gaming Set", "options": gaming})
                elif "artisan" in tl:
                    tool_choices.append({"label": "Artisan's Tools", "options": artisans})
                elif "musical" in tl or "instrument" in tl:
                    tool_choices.append({"label": "Musical Instrument", "options": instruments})
                elif tname not in fixed_tools:
                    fixed_tools.append(tname)
    return fixed_skills, skill_choices, fixed_tools, tool_choices
def _build_class_core_traits(c, cname, saves, cch_sk, cf_sk, cch_tl, cf_tl):
    hd = c.get("hd", {}).get("faces", 8)
    pa = ", ".join(k.upper() for d in (c.get("primaryAbility") or []) if isinstance(d, dict) for k, v in d.items() if v) or "—"
    sv = ", ".join(s.title() for s in saves) or "—"
    sk_opts = cch_sk[0]["options"] if cch_sk else []
    sk_str = (f"Choose {len(cch_sk)}: {', '.join(sk_opts)}" if sk_opts else (", ".join(cf_sk) or "None"))
    tl_str = ", ".join(cf_tl + [f"Choose {c['label']}" for c in cch_tl])
    sp = c.get("startingProficiencies") or {}
    wp = ", ".join(strip_5etools(str(w)).title() for w in sp.get("weapons", [])) or "None"
    ar = ", ".join(strip_5etools(str(a)).title() for a in sp.get("armor", [])) or "None"
    eq = "; ".join(strip_5etools(x) for x in (c.get("startingEquipment") or {}).get("default", [])) or "—"
    lines = [
        f"Primary Ability: {pa}",
        f"Hit Point Die: D{hd} per {cname} level",
        f"Hit Points at Level 1: {hd} + Con. modifier",
        f"Saving Throw Proficiencies: {sv}",
        f"Skill Proficiencies: {sk_str}",
    ]
    if tl_str:
        lines.append(f"Tool Proficiencies: {tl_str}")
    lines += [f"Weapon Proficiencies: {wp}", f"Armor Training: {ar}", f"Starting Equipment: {eq}"]
    return "\n".join(lines)

class PersonaDatabase:
    def __init__(self, active_sources=None):
        srcs = set(active_sources) if active_sources is not None else set(ALLOWED_SOURCES)
        self.srcs = srcs
        self.srcs = srcs
        self.class_features = _read_csv(_engine_path("output", "2024_class_features.csv"))
        self.spells = [r for r in _read_csv(_engine_path("output", "2024_spells.csv")) if not r.get("Source") or r.get("Source").strip() in srcs]
        self.equip_1line = {r["Name"].strip(): r for r in _read_csv(_engine_path("output", "2024_equipment_1line.csv")) if r.get("Name")}
        self.feats_cond = {r["Name"].strip(): r for r in _read_csv(_engine_path("output", "Condensed", "2024_feats_condensed.csv")) if r.get("Name")}
        self.items_cond = {r["Name"].strip(): r for r in _read_csv(_engine_path("output", "Condensed", "2024_items_condensed.csv")) if r.get("Name")}
        self.sb_cond = _read_csv(_engine_path("output", "Condensed", "2024_species_and_backgrounds_condensed.csv"))
        self.feat_cond_by_name = {r["Name"].strip().lower(): r for r in _read_csv(_engine_path("output", "Condensed", "2024_features_condensed.csv")) if r.get("Name")}
        self.class_meta, self.subclasses_by_class, self.class_json_data = {}, {}, {}
        class_dir = _engine_dir("reference_data", "data", "class")
        if os.path.isdir(class_dir):
            for fn in os.listdir(class_dir):
                if fn.startswith("class-") and fn.endswith(".json"):
                    data = _read_json(os.path.join(class_dir, fn))
                    for c in data.get("class", []):
                        if c.get("source") not in srcs:
                            continue
                        cname = c["name"]
                        self.class_json_data[cname] = data
                        saves = [AB_SHORT_TO_FULL[s.lower()] for s in c.get("proficiency", []) if s.lower() in AB_SHORT_TO_FULL]
                        sk_list = (c.get("startingProficiencies") or {}).get("skills") or []
                        sp_raw = c.get("startingProficiencies") or {}
                        tl_list = sp_raw.get("toolProficiencies") or sp_raw.get("tools") or []
                        cf_sk, cch_sk, cf_tl, cch_tl = _parse_prof_choices(sk_list, tl_list)
                        choose = sk_list[0].get("choose", {}) if sk_list and isinstance(sk_list[0], dict) else {}
                        _new_cm = {
                            "fixed_skills": cf_sk, "skill_choices": cch_sk, "tools": cf_tl, "tool_choices": cch_tl,
                            "core_traits": _build_class_core_traits(c, cname, saves, cch_sk, cf_sk, cch_tl, cf_tl),
                            "hd": c.get("hd", {}).get("faces", 8),
                            "saves": saves,
                            "skill_count": choose.get("count", 2),
                            "skill_pool": [s.title() for s in choose.get("from", [])],
                            "armor_profs": [(a.get("proficiency") or a.get("full") or "").lower() if isinstance(a, dict) else strip_5etools(str(a)).lower() for a in (c.get("startingProficiencies") or {}).get("armor", [])],
                            "weapon_profs": [str(w).lower() for w in (c.get("startingProficiencies") or {}).get("weapons", [])],
                            "start_eq": [strip_5etools(x) for x in (c.get("startingEquipment") or {}).get("default", [])],
                        }
                        if c.get("startingProficiencies") or cname not in self.class_meta:
                            self.class_meta[cname] = _new_cm
                    subs = [sc["name"] for sc in data.get("subclass", []) if sc.get("source") in srcs]
                    if subs and data.get("class"):
                        self.subclasses_by_class[data["class"][0].get("name", "")] = sorted(set(subs))
        self.classes = sorted(self.class_meta.keys()) or sorted({r["Class"].strip() for r in self.class_features if r.get("Class")})
        # Load all species & subraces directly from races.json (resolving _copy & fluff fallback)
        _raw_races = []
        self.species_meta = {}
        _races_json = _read_json(_engine_path("reference_data", "data", "races.json"))
        _fluff_json = _read_json(_engine_path("reference_data", "data", "fluff-races.json"))
        _fluff_map = {
            (fl.get("name", "").strip().lower(), fl.get("source", "").strip().lower()): flatten_entries(fl.get("entries", []))
            for fl in _fluff_json.get("raceFluff", []) if isinstance(fl, dict)
        }
        _base_race_map = {}
        for rc in _races_json.get("race", []):
            rname = (rc.get("name") or "").strip()
            rsrc = (rc.get("source") or "").strip()
            if rname and rsrc:
                _base_race_map[(rname.lower(), rsrc.lower())] = rc

        def _resolve_race_entries(rc_obj, depth=0):
            if not isinstance(rc_obj, dict) or depth > 5:
                return []
            ents = list(rc_obj.get("entries") or [])
            cp = rc_obj.get("_copy")
            if isinstance(cp, dict):
                t_name = (cp.get("name") or "").strip().lower()
                t_src = (cp.get("source") or "").strip().lower()
                parent = _base_race_map.get((t_name, t_src))
                if parent:
                    p_ents = _resolve_race_entries(parent, depth + 1)
                    # Apply _mod remove/replace if present
                    mods = (cp.get("_mod") or {}).get("entries", [])
                    if isinstance(mods, dict):
                        mods = [mods]
                    rem_names = {m.get("names", "").lower() for m in mods if isinstance(m, dict) and m.get("mode") == "removeArr" and isinstance(m.get("names"), str)}
                    if isinstance(mods, list):
                        for m in mods:
                            if isinstance(m, dict) and m.get("mode") == "removeArr" and isinstance(m.get("names"), list):
                                rem_names.update(x.lower() for x in m["names"] if isinstance(x, str))
                    filtered_p = [e for e in p_ents if not (isinstance(e, dict) and (e.get("name") or "").lower() in rem_names)]
                    ents = filtered_p + ents
            return ents

        for rc in _races_json.get("race", []):
            rname = (rc.get("name") or "").strip()
            rsrc = (rc.get("source") or "").strip()
            if rname and rsrc in srcs:
                orig = flatten_entries(_resolve_race_entries(rc)).strip()
                if not orig:
                    orig = _fluff_map.get((rname.lower(), rsrc.lower()), "")
                f_sk, ch_sk, f_tl, ch_tl = _parse_prof_choices(rc.get("skillProficiencies"), rc.get("toolProficiencies"))
                self.species_meta[(rname.lower(), rsrc.lower())] = {"size": rc.get("size", []), "skills": f_sk, "skill_choices": ch_sk, "tools": f_tl, "tool_choices": ch_tl}
                self.species_meta.setdefault((rname.lower(), ""), self.species_meta[(rname.lower(), rsrc.lower())])
                _raw_races.append((rname, rsrc, orig))

        for sr in _races_json.get("subrace", []):
            sname = (sr.get("name") or "").strip()
            rname = (sr.get("raceName") or "").strip()
            ssrc = (sr.get("source") or sr.get("raceSource") or "").strip()
            if not rname or ssrc not in srcs:
                continue
            disp_base = f"{rname} ({sname})" if sname else rname
            base_rc = _base_race_map.get((rname.lower(), (sr.get("raceSource") or ssrc).lower()), {})
            orig = flatten_entries(_resolve_race_entries(base_rc) + list(sr.get("entries") or [])).strip()
            if not orig:
                orig = _fluff_map.get((rname.lower(), ssrc.lower()), "")
            f_sk, ch_sk, f_tl, ch_tl = _parse_prof_choices(list(base_rc.get("skillProficiencies") or []) + list(sr.get("skillProficiencies") or []), list(base_rc.get("toolProficiencies") or []) + list(sr.get("toolProficiencies") or []))
            self.species_meta[(disp_base.lower(), ssrc.lower())] = {"size": sr.get("size") or base_rc.get("size", []), "skills": f_sk, "skill_choices": ch_sk, "tools": f_tl, "tool_choices": ch_tl}
            self.species_meta.setdefault((disp_base.lower(), ""), self.species_meta[(disp_base.lower(), ssrc.lower())])
            _raw_races.append((disp_base, ssrc, orig))

        # Preserve any condensed CSV entries whose Source is active and not yet covered
        _seen_pair = {(n.lower(), s.lower()) for n, s, _ in _raw_races}
        for r in self.sb_cond:
            if r.get("Type") == "race":
                rn = (r.get("Name") or "").strip()
                rs = (r.get("Source") or "XPHB").strip()
                if rn and rs in srcs and (rn.lower(), rs.lower()) not in _seen_pair:
                    _raw_races.append((rn, rs, r.get("Original", "")))
                    _seen_pair.add((rn.lower(), rs.lower()))
        self._raw_races = _raw_races
        self.species_list = []

        _bg_fluff_json = _read_json(_engine_path("reference_data", "data", "fluff-backgrounds.json"))
        _bg_fluff_map = {
            (fl.get("name", "").strip().lower(), fl.get("source", "").strip().lower()): flatten_entries(fl.get("entries", [])).strip()
            for fl in _bg_fluff_json.get("backgroundFluff", []) if isinstance(fl, dict)
        }
        _bg_fluff_by_name = {}
        for (fn_k, fs_k), ftxt in _bg_fluff_map.items():
            if ftxt and (fs_k.upper() in {s.upper() for s in srcs} or fn_k not in _bg_fluff_by_name):
                _bg_fluff_by_name[fn_k] = ftxt

        for r in self.sb_cond:
            if r.get("Type") == "background":
                bn_k = (r.get("Name") or "").strip().lower()
                bs_k = (r.get("Source") or "XPHB").strip().lower()
                fluff_txt = _bg_fluff_map.get((bn_k, bs_k)) or _bg_fluff_by_name.get(bn_k, "")
                orig_txt = (r.get("Original") or "").strip()
                if fluff_txt and fluff_txt.lower() not in orig_txt.lower():
                    r["Original"] = f"{fluff_txt}\n\n{orig_txt}".strip() if orig_txt else fluff_txt

        self.bg_meta = {}
        _seen_bg = {(r.get("Name") or "").strip().lower() for r in self.sb_cond if r.get("Type") == "background"}
        for b in _read_json(_engine_path("reference_data", "data", "backgrounds.json")).get("background", []):
            if b.get("source") in srcs:
                feats = [list(f.keys())[0].split("|")[0].title() for f in b.get("feats", []) if isinstance(f, dict) and f]
                skills = [k.title() for sp in b.get("skillProficiencies", []) if isinstance(sp, dict) for k, v in sp.items() if v is True]
                seq = b.get("startingEquipment")
                eq_list = [strip_5etools(x) for x in seq[0].get("default", [])] if isinstance(seq, list) and seq and isinstance(seq[0], dict) else []
                bf_sk, bch_sk, bf_tl, bch_tl = _parse_prof_choices(b.get("skillProficiencies"), b.get("toolProficiencies"))
                self.bg_meta[b["name"]] = {"feat": feats[0] if feats else "", "skills": list(dict.fromkeys(skills + bf_sk)), "skill_choices": bch_sk, "tools": bf_tl, "tool_choices": bch_tl, "start_eq": eq_list, "abilities": b.get("ability", [])}
                if b["name"].strip().lower() not in _seen_bg:
                    fluff_txt = _bg_fluff_map.get((b["name"].strip().lower(), b["source"].strip().lower())) or _bg_fluff_by_name.get(b["name"].strip().lower(), "")
                    mech_txt = flatten_entries(b.get("entries", [])).strip()
                    full_orig = f"{fluff_txt}\n\n{mech_txt}".strip() if (fluff_txt and mech_txt) else (fluff_txt or mech_txt)
                    self.sb_cond.append({"Name": b["name"].strip(), "Type": "background", "Source": b["source"], "Original": full_orig, "Condensed": _condense_hb(mech_txt or full_orig)})
                    _seen_bg.add(b["name"].strip().lower())

        self.backgrounds_list = sorted({r["Name"].strip() for r in self.sb_cond if r.get("Type") == "background"})
        self.feats_by_tier = {"Origin Feat": [], "General Feat": [], "Fighting Style Feat": [], "Epic Boon Feat": []}
        self.feat_lookup, self.feat_json_by_name, self.repeatable_feats = {}, {}, set()
        cat_map = {"O": "Origin Feat", "G": "General Feat", "FS": "Fighting Style Feat", "EB": "Epic Boon Feat"}
        for ft in _read_json(_engine_path("reference_data", "data", "feats.json")).get("feat", []):
            if ft.get("source") in srcs:
                tier = cat_map.get(str(ft.get("category", "G")).split(":").pop(0), "General Feat")
                row = self.feats_cond.get(ft["name"], {"Name": ft["name"], "Original": flatten_entries(ft.get("entries", []))})
                self.feats_by_tier[tier].append(row)
                self.feat_lookup[ft["name"]] = row
                self.feat_json_by_name[ft["name"]] = ft
                if ft.get("repeatable"):
                    self.repeatable_feats.add(ft["name"])
        self.opt_by_type, self.choice_desc_lookup = {}, {}
        for o in _read_json(_engine_path("reference_data", "data", "optionalfeatures.json")).get("optionalfeature", []):
            if o.get("source") in srcs and o.get("name"):
                oname = o["name"].strip()
                crow = self.feat_cond_by_name.get(oname.lower())
                orig = crow.get("Original") if crow and crow.get("Original") else flatten_entries(o.get("entries", []))
                row = {"Name": oname, "Original": orig, "Condensed": crow.get("Condensed") if crow and crow.get("Condensed") else orig}
                self.choice_desc_lookup[oname] = row
                for ft in o.get("featureType", []):
                    self.opt_by_type.setdefault(ft, []).append(row)
        PROP_NAMES = {"A": "Ammunition", "F": "Finesse", "H": "Heavy", "L": "Light", "LD": "Loading", "R": "Reach", "T": "Thrown", "2H": "Two-Handed", "V": "Versatile", "S": "Special"}
        DMG_NAMES = {"B": "Bludgeoning", "P": "Piercing", "S": "Slashing", "F": "Fire", "C": "Cold", "L": "Lightning", "A": "Acid", "T": "Thunder", "N": "Necrotic", "R": "Radiant", "O": "Force", "Y": "Psychic"}
        item_srcs = set(srcs)
        if item_srcs & {"XPHB", "FRHoF", "EFA", "AU", "ABH", "RHW"}: item_srcs.add("XDMG")
        if item_srcs & {"PHB", "TCE", "XGE", "FTD", "MPMM", "BGG", "SCAG", "ERLW", "EGW", "VRGR", "WbtW", "BMT", "SatO", "DSotDQ", "AI"}: item_srcs.add("DMG")
        seen_items = {}
        self.equipment_items, self.magic_variants = [], []
        for fn in ("items-base.json", "items.json", "magicvariants.json"):
            jd = _read_json(_engine_path("reference_data", "data", fn))
            key_it = "baseitem" if "base" in fn else ("magicvariant" if "variant" in fn else "item")
            for raw_it in jd.get(key_it, []):
                it = dict(raw_it.get("inherits") or {}) if key_it == "magicvariant" else {}
                it.update({k: v for k, v in raw_it.items() if k != "inherits"})
                src = it.get("source", "")
                if key_it == "magicvariant" and src == "AU":
                    continue
                if src not in item_srcs or it.get("name", "").strip().lower() == "psychic blade": continue
                nk = it.get("name", "").strip().lower()
                is_2024_src = src in {"XPHB", "XDMG", "XMM", "FRHoF", "EFA", "AU", "ABH", "RHW", "LFL", "WoW"}
                if nk in seen_items and (seen_items[nk]["is_2024"] or not is_2024_src): continue
                t = str(it.get("type", "")).split("|")[0]
                rar_raw = str(it.get("rarity", "none")).lower()
                is_magic = bool(rar_raw not in ("none", "unknown", "")) or bool(it.get("wondrous")) or key_it == "magicvariant"
                rar_lbl = rar_raw.title() if rar_raw not in ("none", "unknown", "") else "Common"
                cost_gp = round(float(it.get("value", 0)) / 100.0, 2)
                wt_str = f"{it['weight']} lb." if it.get("weight") else "-"
                stat_lines = []
                req_blob = json.dumps(raw_it.get("requires", [])).lower() if key_it == "magicvariant" else ""
                is_var_armor = key_it == "magicvariant" and any(k in req_blob for k in ('"armor"', '"la"', '"ma"', '"ha"', '"s"', '"la|', '"ma|', '"ha|', '"s|', '"shield"', 'armor|', 'shield|'))
                is_var_wep = key_it == "magicvariant" and any(k in req_blob for k in ('"weapon"', '"m"', '"r"', '"m|', '"r|', '"sword"', '"axe"', '"bow"', '"crossbow"', '"net"', '"firearm"', '"weaponcategory"', '"dmgtype"', '"ammo"'))
                if t in ("LA", "MA", "HA", "S") or is_var_armor:
                    ac_val = it.get("ac", 10)
                    if t == "LA": ac_str, tag = f"AC {ac_val} + Dex", "[L]"
                    elif t == "MA": ac_str, tag = f"AC {ac_val} + Dex (max 2)", "[M]"
                    elif t == "HA": ac_str, tag = f"AC {ac_val}", "[H]"
                    elif t == "S" or '"s"' in req_blob or '"s|' in req_blob or '"shield"' in req_blob or 'shield|' in req_blob: ac_str, tag = f"+{ac_val if t == 'S' else 2} AC", "[Shield]"
                    else: ac_str, tag = f"Base Armor ({rar_lbl})", "[L/M/H]"
                    cat = "Magic Armor" if is_magic else "Armor"
                    stat_lines.append(f"Armor Class: {ac_str} | Cost: {cost_gp:g} gp | Weight: {wt_str}")
                    if it.get("strength"): stat_lines.append(f"Strength Requirement: Str {it['strength']}")
                    if it.get("stealth"): stat_lines.append("Stealth: Disadvantage")
                elif t in ("M", "R") or it.get("weapon") or is_var_wep:
                    cat = "Magic Weapons" if is_magic else "Weapons"
                    wc = str(it.get("weaponCategory", "Any")).title()
                    tag = f"[{wc}, Ranged]" if t == "R" else f"[{wc}]"
                    dmg1, dtype = it.get("dmg1", ""), DMG_NAMES.get(str(it.get("dmgType", "")), str(it.get("dmgType", "")))
                    dmg_str = f"{dmg1} {dtype}".strip() or "Base Weapon Damage"
                    props = [PROP_NAMES.get(str(p).split("|")[0], str(p).split("|")[0]) for p in it.get("property", [])]
                    mast = ", ".join(str(m).split("|")[0].title() for m in it.get("mastery", []))
                    stat_lines.append(f"Category: {wc} Weapon | Cost: {cost_gp:g} gp | Weight: {wt_str}")
                    stat_lines.append(f"Damage: {dmg_str}")
                    if props: stat_lines.append(f"Properties: {', '.join(props)}")
                    if mast: stat_lines.append(f"Weapon Mastery (2024): {mast}")
                elif is_magic:
                    cat = "Misc. Magic Items" if t in ("RG", "RD", "WD", "ST", "P", "SC", "A") else "Wondrous Items"
                    tag = f"[{rar_lbl}]"
                elif t in ("A", "AF", "SCF", "EXP"):
                    cat, tag = "Combat & Ammo", "[Combat]"
                    stat_lines.append(f"Combat / Focus / Ammo | Cost: {cost_gp:g} gp | Weight: {wt_str}")
                elif t in ("MNT", "TAH", "VEH", "SHP", "FD", "TG", "$", "$G"):
                    cat, tag = "Daily Life & Mounts", "[Daily]"
                    stat_lines.append(f"Daily Life / Mounts / Vehicles | Cost: {cost_gp:g} gp | Weight: {wt_str}")
                else:
                    cat, tag = "Adventuring Gear", "[Gear]"
                    stat_lines.append(f"Adventuring Gear | Cost: {cost_gp:g} gp | Weight: {wt_str}")
                crow, one = self.items_cond.get(it["name"], {}), self.equip_1line.get(it["name"], {})
                body_orig = crow.get("Original") or flatten_entries(it.get("entries", []))
                body_cond = crow.get("Condensed") or body_orig
                head = chr(10).join(stat_lines)
                full_orig = f"{head}{chr(10)*2}{body_orig}".strip() if head and body_orig else (head or body_orig)
                full_cond = f"{head}{chr(10)*2}{body_cond}".strip() if head and body_cond else (head or body_cond)
                rec = {"name": it["name"], "category": cat, "tag": tag, "is_magic": is_magic, "rarity": rar_lbl, "rarity_rank": RARITY_ORDER.get(rar_raw, 1), "cost_gp": cost_gp, "attune": bool(it.get("reqAttune")), "original": full_orig, "condensed": full_cond, "one_line": one.get("Equipment_1Line", it["name"])}
                rec["source"], rec["is_core_book"] = src, (src in {"XPHB", "XDMG", "PHB", "DMG"})
                rec["is_variant"], rec["variant_requires"] = (key_it == "magicvariant"), (raw_it.get("requires") or [])
                if nk in seen_items:
                    self.equipment_items[seen_items[nk]["idx"]] = rec
                else:
                    seen_items[nk] = {"is_2024": is_2024_src, "idx": len(self.equipment_items)}
                    self.equipment_items.append(rec)
                if key_it == "magicvariant": self.magic_variants.append(rec)
        self.equipment_lookup = {x["name"]: x for x in self.equipment_items}
        self.spell_lookup = {r["Name"].strip(): r for r in self.spells if r.get("Name")}
        self.spell_classes = _read_json(_engine_path("reference_data", "data", "generated", "gendata-spell-source-lookup.json"))
        self._ingest_homebrew_bundles(srcs)
        existing_cf = {(r.get("Class", "").strip().lower(), r.get("Subclass", "").strip().lower(), r.get("Name", "").strip().lower(), str(r.get("Level", ""))) for r in self.class_features}
        for cname, cdata in self.class_json_data.items():
            short_to_full = {sc.get("shortName", sc.get("name", "")).strip().lower(): sc.get("name", "").strip() for sc in cdata.get("subclass", []) if sc.get("source") in srcs}
            scf_by_uid = {f"{x.get('name')}|{x.get('className')}|{x.get('classSource')}|{x.get('subclassShortName')}|{x.get('source')}|{x.get('level')}": x for x in cdata.get("subclassFeature", [])}
            def _exp_cls_refs(entries):
                out = []
                for e in (entries or []):
                    if isinstance(e, dict) and e.get("type") in ("refSubclassFeature", "refClassFeature"):
                        ro = scf_by_uid.get(e.get("subclassFeature") or e.get("classFeature") or "")
                        if ro: out.append({"type": "entries", "name": ro.get("name", ""), "entries": _exp_cls_refs(ro.get("entries", []))})
                    elif isinstance(e, dict) and "entries" in e:
                        ec = dict(e); ec["entries"] = _exp_cls_refs(e["entries"]); out.append(ec)
                    else:
                        out.append(e)
                return out
            for cf in cdata.get("classFeature", []):
                if cf.get("source") in srcs:
                    fn, lv = cf.get("name", "").strip(), str(cf.get("level", 1))
                    key = (cname.lower(), "", fn.lower(), lv)
                    if fn and key not in existing_cf:
                        orig = flatten_entries(_exp_cls_refs(cf.get("entries", [])))
                        if orig:
                            self.class_features.append({"Class": cname, "Subclass": "", "Level": lv, "Name": fn, "Type": "classFeature", "Source": cf["source"], "Original": orig, "Condensed": _condense_hb(orig)})
                            existing_cf.add(key)
            for scf in cdata.get("subclassFeature", []):
                if scf.get("source") in srcs:
                    sc_full = short_to_full.get(scf.get("subclassShortName", "").strip().lower(), scf.get("subclassShortName", "").strip())
                    fn, lv = scf.get("name", "").strip(), str(scf.get("level", 3))
                    key = (cname.lower(), sc_full.lower(), fn.lower(), lv)
                    if fn and sc_full and key not in existing_cf:
                        orig = flatten_entries(_exp_cls_refs(scf.get("entries", [])))
                        if orig:
                            self.class_features.append({"Class": cname, "Subclass": sc_full, "Level": lv, "Name": fn, "Type": "subclassFeature", "Source": scf["source"], "Original": orig, "Condensed": _condense_hb(orig)})
                            existing_cf.add(key)
        self.sub_feat_owner = {}
        for cname, cdata in self.class_json_data.items():
            short_to_full = {sc.get("shortName", sc.get("name", "")).strip().lower(): sc.get("name", "").strip().lower() for sc in cdata.get("subclass", []) if sc.get("source") in srcs}
            for scf in cdata.get("subclassFeature", []):
                if scf.get("source") in srcs:
                    sc_full = short_to_full.get(scf.get("subclassShortName", "").strip().lower(), scf.get("subclassShortName", "").strip().lower())
                    fname = scf.get("name", "").strip().lower()
                    if cname and fname and sc_full:
                        self.sub_feat_owner[(cname.lower(), fname)] = sc_full
    def _ingest_homebrew_bundles(self, srcs):
        SCHOOL = {"A":"Abjuration","C":"Conjuration","D":"Divination","E":"Enchantment","V":"Evocation","I":"Illusion","N":"Necromancy","T":"Transmutation"}
        CAT = {"O":"Origin Feat","G":"General Feat","FS":"Fighting Style Feat","EB":"Epic Boon Feat"}
        for hb in _load_homebrew_bundles():
            for sc in hb.get("subclass", []):
                if sc.get("source") in srcs:
                    cn, sn = sc.get("className","").strip(), sc.get("name","").strip()
                    if cn and sn: self.subclasses_by_class[cn] = sorted(set(self.subclasses_by_class.get(cn,[]))|{sn})
            scf_by_uid = {f"{x.get('name')}|{x.get('className')}|{x.get('classSource')}|{x.get('subclassShortName')}|{x.get('source')}|{x.get('level')}": x for x in hb.get("subclassFeature", [])}
            def _expand_refs(entries):
                out = []
                for e in (entries or []):
                    if isinstance(e, dict) and e.get("type") in ("refSubclassFeature", "refClassFeature"):
                        ref_obj = scf_by_uid.get(e.get("subclassFeature") or e.get("classFeature") or "")
                        if ref_obj:
                            out.append({"type": "entries", "name": ref_obj.get("name", ""), "entries": _expand_refs(ref_obj.get("entries", []))})
                    elif isinstance(e, dict) and "entries" in e:
                        ec = dict(e); ec["entries"] = _expand_refs(e["entries"]); out.append(ec)
                    else:
                        out.append(e)
                return out
            referenced_uids = {e.get("subclassFeature") for x in hb.get("subclassFeature", []) for e in x.get("entries", []) if isinstance(e, dict) and e.get("type") == "refSubclassFeature"}
            for scf in hb.get("subclassFeature", []):
                uid = f"{scf.get('name')}|{scf.get('className')}|{scf.get('classSource')}|{scf.get('subclassShortName')}|{scf.get('source')}|{scf.get('level')}"
                if scf.get("source") in srcs and uid not in referenced_uids:
                    orig = flatten_entries(_expand_refs(scf.get("entries", [])))
                    if orig:
                        self.class_features.append({"Class": scf.get("className", "").strip(), "Subclass": scf.get("subclassShortName", "").strip(), "Level": str(scf.get("level", 3)), "Name": scf.get("name", ""), "Type": "subclassFeature", "Source": scf["source"], "Original": orig, "Condensed": _condense_hb(orig)})
            for rc in hb.get("race", []):
                if rc.get("source") in srcs:
                    rn = rc["name"].strip()
                    orig = flatten_entries(rc.get("entries", []))
                    self._raw_races.append((rn, rc["source"], orig)); self.species_meta.setdefault((rn.lower(), rc["source"].lower()), {})["size"] = rc.get("size", [])
            for bg in hb.get("background", []):
                if bg.get("source") in srcs:
                    bn, orig = bg["name"].strip(), flatten_entries(bg.get("entries",[]))
                    hf_sk, hch_sk, hf_tl, hch_tl = _parse_prof_choices(bg.get("skillProficiencies"), bg.get("toolProficiencies"))
                    self.bg_meta[bn] = {"feat":"","skills":hf_sk,"skill_choices":hch_sk,"tools":hf_tl,"tool_choices":hch_tl,"start_eq":[],"abilities":bg.get("ability",[])}
                    if bn not in self.backgrounds_list: self.backgrounds_list = sorted(set(self.backgrounds_list)|{bn}); self.sb_cond.append({"Name":bn,"Type":"background","Source":bg["source"],"Original":orig,"Condensed":_condense_hb(orig)})
            for ft in hb.get("feat", []):
                if ft.get("source") in srcs and ft["name"] not in self.feat_lookup:
                    has4 = any(isinstance(p,dict) and p.get("level",1)>=4 for p in ft.get("prerequisite",[]))
                    tier = CAT.get(ft.get("category","G"), "General Feat" if has4 else "Origin Feat")
                    orig = flatten_entries(ft.get("entries",[])); row = {"Name":ft["name"],"Original":orig,"Condensed":_condense_hb(orig)}
                    self.feats_by_tier[tier].append(row); self.feat_lookup[ft["name"]] = row; self.feat_json_by_name[ft["name"]] = ft
            for sp in hb.get("spell", []):
                if sp.get("source") in srcs and sp.get("name"):
                    sn, orig = sp["name"].strip(), flatten_entries(sp.get("entries", []))
                    t0 = next(iter(sp.get("time") or []), {})
                    self.spell_lookup[sn] = {"Name":sn,"Level":str(sp.get("level",0)),"School":SCHOOL.get(sp.get("school",""),""),"Cast_Time":f"{t0.get('number',1)} {str(t0.get('unit','action')).title()}","Range":"","Source":sp["source"],"Original":orig,"Condensed":_condense_hb(orig),"Spell_Notes_2Line":orig[:95]}
                    cnames = [c.get("name") for c in (sp.get("classes",{}).get("fromClassList",[])+sp.get("classes",{}).get("fromClassListVariant",[])) if isinstance(c,dict) and c.get("name")]
                    if cnames: self.spell_classes.setdefault(sp["source"].lower(),{}).setdefault(sn.lower(),{}).setdefault("class",{})["XPHB"] = {cn:True for cn in cnames}
            for kn in ("baseitem","item"):
                for it in hb.get(kn, []):
                    if it.get("source") in srcs and it["name"] not in self.equipment_lookup:
                        orig = flatten_entries(it.get("entries",[])); is_m = bool(it.get("rarity") and it.get("rarity") not in ("none","unknown")) or bool(it.get("wondrous"))
                        rec = {"name":it["name"],"category":"Weapons" if it.get("weapon") else ("Wondrous Items" if is_m else "Adventuring Gear"),"tag":"[Drop]","is_magic":is_m,"rarity_rank":RARITY_ORDER.get(str(it.get("rarity","none")).lower(),1),"cost_gp":round(float(it.get("value",0))/100.0,2),"attune":bool(it.get("reqAttune")),"original":orig,"condensed":_condense_hb(orig),"one_line":it["name"]}
                        self.equipment_items.append(rec); self.equipment_lookup[it["name"]] = rec

        # Disambiguate duplicate species names across books with [SOURCE] and upgrade Original from races.json
        from collections import Counter
        _sp_counts = Counter(n.lower() for n, _, _ in self._raw_races)
        _sb_by_key = {(r.get("Name","").strip().lower(), r.get("Type",""), r.get("Source","").strip().lower()): r for r in self.sb_cond}
        _sb_by_name = {(r.get("Name","").strip().lower(), r.get("Type","")): r for r in self.sb_cond}
        _final_sp = []
        for rn, rs, orig in self._raw_races:
            label = f"{rn} [{rs}]" if (_sp_counts[rn.lower()] > 1 or rs == "WoW") else rn
            if label not in _final_sp:
                _final_sp.append(label)
            rec = _sb_by_key.get((label.lower(), "race", rs.lower())) or _sb_by_key.get((rn.lower(), "race", rs.lower())) or _sb_by_name.get((label.lower(), "race"))
            if rec is not None and orig:
                rec["Name"], rec["Source"], rec["Original"] = label, rs, orig
            elif (label.lower(), "race") not in _sb_by_name:
                new_r = {"Name": label, "Type": "race", "Source": rs, "Original": orig, "Condensed": _condense_hb(orig)}
                self.sb_cond.append(new_r)
                _sb_by_name[(label.lower(), "race")] = new_r
        self.species_list = sorted(_final_sp, key=lambda x: x.lower())

    _GLOBAL_WS_BEASTS = None
    def _load_wildshape_beasts(self):
        if PersonaDatabase._GLOBAL_WS_BEASTS is not None:
            return PersonaDatabase._GLOBAL_WS_BEASTS
        import os
        beasts = []
        b_dir = _engine_dir("reference_data", "data", "bestiary")
        if not os.path.isdir(b_dir):
            return self._ws_beasts
        cr_map = {"0": 0.0, "1/8": 0.125, "1/4": 0.25, "1/2": 0.5}
        seen = set()
        for fn in sorted(os.listdir(b_dir)):
            if not fn.startswith("bestiary-") or not fn.endswith(".json"):
                continue
            jd = _read_json(os.path.join(b_dir, fn))
            for m in jd.get("monster", []):
                if not isinstance(m, dict) or m.get("_copy"):
                    continue
                src = (m.get("source") or "").strip()
                if ALLOWED_SOURCES and src not in ALLOWED_SOURCES:
                    continue
                mtype = m.get("type")
                t_raw = mtype.get("type") if isinstance(mtype, dict) else mtype; t_str = str(t_raw.get("type") if isinstance(t_raw, dict) else (t_raw or "")).lower()
                name = (m.get("name") or "").strip()
                is_elem = name in ("Air Elemental", "Earth Elemental", "Fire Elemental", "Water Elemental")
                if t_str != "beast" and not is_elem:
                    continue
                cr_raw = m.get("cr")
                if isinstance(cr_raw, dict):
                    cr_raw = cr_raw.get("cr", "0")
                cr_s = str(cr_raw or "0").strip()
                try:
                    cr_val = cr_map[cr_s] if cr_s in cr_map else float(cr_s)
                except Exception:
                    continue
                spd = m.get("speed") or {}
                has_fly = bool(spd.get("fly"))
                has_swim = bool(spd.get("swim"))
                key = (name.lower(), src.lower())
                if key in seen:
                    continue
                seen.add(key)
                beasts.append({
                    "name": name, "source": src, "cr_str": cr_s, "cr_val": cr_val,
                    "has_fly": has_fly, "has_swim": has_swim, "is_elem": is_elem, "raw": m
                })
        beasts.sort(key=lambda x: (x["cr_val"], x["name"], x["source"]))
        PersonaDatabase._GLOBAL_WS_BEASTS = beasts
        return beasts

    def get_wildshape_options(self, cls_name, sub_name, level):
        if "druid" not in (cls_name or "").lower() or level < 2:
            return 0, []
        is_2024 = "[2014]" not in (cls_name or "")
        is_moon = "moon" in (sub_name or "").lower()
        if is_2024:
            slots = 4 if level < 4 else (6 if level < 8 else 8)
            max_cr = max(1, level // 3) if (is_moon and level >= 3) else (0.25 if level < 4 else (0.5 if level < 8 else 1.0))
            allow_fly = level >= 8
            allow_swim = True
            allow_elem = False
        else:
            slots = 4 if level < 8 else 6
            if is_moon:
                max_cr = 1.0 if level < 6 else float(level // 3)
            else:
                max_cr = 0.25 if level < 4 else (0.5 if level < 8 else 1.0)
            allow_fly = level >= 8
            allow_swim = level >= 4
            allow_elem = is_moon and level >= 10
        opts = []
        for b in self._load_wildshape_beasts():
            if b["is_elem"]:
                if allow_elem:
                    _lbl = f"{b['name']} (CR {b['cr_str']}, Elemental)"
                    if _lbl not in opts:
                        opts.append(_lbl)
                continue
            if b["cr_val"] > max_cr:
                continue
            if b["has_fly"] and not allow_fly:
                continue
            if b["has_swim"] and not allow_swim:
                continue
            _lbl = f"{b['name']} (CR {b['cr_str']})"
            if _lbl not in opts:
                opts.append(_lbl)
        return slots, opts

    def get_companion_statblocks(self, cls_name, sub_name, level, scores, pb, choices_low=None, sub_picks=None):
        cl = re.sub(r"\s*\[[^\]]+\]$", "", (cls_name or "")).strip().lower()
        sl = (sub_name or "").strip().lower()
        ch = choices_low or set()
        picks = {k: v.strip().lower() for k, v in (sub_picks or {}).items() if v.strip()}
        mod = lambda ab: (int(scores.get(ab, 10)) - 10) // 2
        int_m, wis_m, cha_m = mod("Intelligence"), mod("Wisdom"), mod("Charisma")
        out = []
        if cl == "artificer" and "battle smith" in sl and level >= 3:
            out.append(f"=== COMPANION: Steel Defender (Medium Construct) ===\nAC: {12 + int_m} | HP: {5 + 5 * level} ({level}d8) | Speed: 40 ft.\nSTR 14 (+2) | DEX 12 (+1) | CON 14 (+2) | INT 4 (-3) | WIS 10 (+0) | CHA 6 (-2)\n  * [Trait] Steel Bond: +{pb} to ability checks and saving throws.\n  * [Action] Force-Empowered Rend: +{pb + int_m} to hit, 1d8 + {int_m} Force.\n  * [Action] Repair (3/Day): Restore 2d8 + {int_m} HP to self/Construct/object.\n  * [Reaction] Deflect Attack: Impose Disadvantage on attack within 5 ft.")
        if cl == "artificer" and "artillerist" in sl and level >= 3 and picks.get("eldritch_cannon"):
            dc, atk, dice, pk = 8 + pb + int_m, pb + int_m, ("3d8" if level >= 9 else "2d8"), picks["eldritch_cannon"]
            modes = {"flamethrower": f"  * [Bonus Action] Flamethrower: 15-ft. Cone, Dex Save DC {dc}, {dice} Fire (half on save).", "force ballista": f"  * [Bonus Action] Force Ballista: +{atk} ranged spell attack (120 ft.), {dice} Force + push 5 ft.", "protector": f"  * [Bonus Action] Protector: Grant 1d8 + {int_m} Temp HP to you & allies within 10 ft."}
            if pk in modes: out.append(f"=== COMPANION: Eldritch Cannon — {pk.title()} ===\nAC: 18 | HP: {5 * level} | Speed: 15 ft.\n{modes[pk]}")
        if cl == "ranger" and "beast master" in sl and level >= 3 and picks.get("primal_companion"):
            atk, dc, pk = pb + wis_m, 8 + pb + wis_m, picks["primal_companion"]
            beasts = {"beast of the land": f"=== COMPANION: Primal Companion — Beast of the Land ===\nAC: {13 + wis_m} | HP: {5 + 5 * level} ({level}d8) | Speed: 40 ft., Climb 40 ft.\nSTR 14 (+2) | DEX 14 (+2) | CON 15 (+2) | INT 8 (-1) | WIS 14 (+2) | CHA 11 (+0)\n  * [Trait] Primal Bond: +{pb} to checks/saves.\n  * [Action] Maul: +{atk} to hit, 1d8 + {2 + wis_m} Slashing (+1d6 & Prone on 20-ft. charge).", "beast of the sea": f"=== COMPANION: Primal Companion — Beast of the Sea ===\nAC: {13 + wis_m} | HP: {5 + 5 * level} ({level}d8) | Speed: 5 ft., Swim 60 ft.\nSTR 14 (+2) | DEX 14 (+2) | CON 15 (+2) | INT 8 (-1) | WIS 14 (+2) | CHA 11 (+0)\n  * [Trait] Amphibious & Primal Bond: +{pb} to checks/saves.\n  * [Action] Binding Strike: +{atk} to hit, 1d6 + {2 + wis_m} Piercing/Bludgeoning + Grappled (DC {dc}).", "beast of the sky": f"=== COMPANION: Primal Companion — Beast of the Sky ===\nAC: {13 + wis_m} | HP: {4 + 4 * level} ({level}d6) | Speed: 10 ft., Fly 60 ft.\nSTR 6 (-2) | DEX 16 (+3) | CON 13 (+1) | INT 8 (-1) | WIS 14 (+2) | CHA 11 (+0)\n  * [Trait] Flyby & Primal Bond: +{pb} to checks/saves.\n  * [Action] Shred: +{atk} to hit, 1d4 + {3 + wis_m} Slashing."}
            if pk in beasts: out.append(beasts[pk])
        if "pact of the chain" in ch and picks.get("chain_familiar"):
            dc, target = 8 + pb + cha_m, picks["chain_familiar"]
            m_dir = _engine_dir("reference_data", "data", "bestiary")
            if os.path.isdir(m_dir):
                for fn in sorted(os.listdir(m_dir)):
                    if fn.startswith("bestiary-") and fn.endswith(".json"):
                        for m in _read_json(os.path.join(m_dir, fn)).get("monster", []):
                            mn = (m.get("name") or "").strip()
                            if mn.lower() == target and m.get("source") in self.srcs:
                                ac_v = next(iter(m.get("ac") or []), 10)
                                ac_v = ac_v.get("ac", 10) if isinstance(ac_v, dict) else ac_v
                                hp_v = m.get("hp", {}).get("average", "?") if isinstance(m.get("hp"), dict) else m.get("hp", "?")
                                acts = [f"  * {a['name']}: {re.sub(r'DC \d+', f'DC {dc}', flatten_entries(a.get('entries', [])))}" for a in (m.get("action") or []) if isinstance(a, dict) and a.get("name")]
                                out.append(f"=== CHAIN FAMILIAR: {mn} (Warlock Spell Save DC {dc}) ===\nAC: {ac_v} | HP: {hp_v} | STR {m.get('str',10)} DEX {m.get('dex',10)} CON {m.get('con',10)} INT {m.get('int',10)} WIS {m.get('wis',10)} CHA {m.get('cha',10)}\n" + "\n".join(acts))
                                return out
        return out

    def format_wildshape_statblock(self, form_label, cls_name, sub_name, level, druid_scores, druid_skills, pb, druid_hp=0):
        if not form_label:
            return ""
        import re
        m_lbl = re.match(r"^(.+?)\s*\[([^\]]+)\]", form_label.strip())
        if m_lbl:
            b_name, b_src = m_lbl.group(1).strip().lower(), m_lbl.group(2).strip().lower()
            beast = next((b for b in self._load_wildshape_beasts() if b["name"].lower() == b_name and b["source"].lower() == b_src), None)
        else:
            b_name = re.sub(r"\s*\(CR\s+[^)]+\)$", "", form_label.strip(), flags=re.IGNORECASE).strip().lower()
            matches = [b for b in self._load_wildshape_beasts() if b["name"].lower() == b_name]
            beast = next((b for b in matches if b["source"] in ("XMM", "XPHB")), matches[0] if matches else None)
        if not beast:
            return ""
        m = beast["raw"]
        is_2024 = "[2014]" not in (cls_name or "")
        is_moon = "moon" in (sub_name or "").lower()
        d_int, d_wis, d_cha = druid_scores.get("INT", 10), druid_scores.get("WIS", 10), druid_scores.get("CHA", 10)
        wis_mod = (d_wis - 10) // 2

        ac_raw = (m.get("ac") or [10])[0]
        base_ac = ac_raw.get("ac", 10) if isinstance(ac_raw, dict) else int(ac_raw or 10)
        ac_note = ""
        if is_2024 and ("moon" in (sub_name or "").lower()):
            eff_ac = max(base_ac, 13 + wis_mod)
            ac_note = ""
        else:
            eff_ac = base_ac

        hp_obj = m.get("hp") or {}
        beast_hp = f"{hp_obj.get('average', '?')} ({hp_obj.get('formula', '')})" if isinstance(hp_obj, dict) else str(hp_obj)
        if is_2024:
            thp = (3 * level) if (is_moon and level >= 3) else level
            hp_line = f"HP: {druid_hp} + {thp} Temp HP"
        else:
            hp_line = f"Form HP: {beast_hp}"

        spd = m.get("speed") or {}
        spd_parts = []
        for sk in ("walk", "burrow", "climb", "fly", "swim"):
            if sk in spd:
                sv = spd[sk]
                num = sv.get("number") if isinstance(sv, dict) else sv
                spd_parts.append(f"{sk.title()} {num} ft." if sk != "walk" else f"{num} ft.")

        scores = {
            "STR": m.get("str", 10), "DEX": m.get("dex", 10), "CON": m.get("con", 10),
            "INT": d_int, "WIS": d_wis, "CHA": d_cha
        }
        mod_s = lambda v: f"{(v-10)//2:+d}"
        stat_row = " | ".join(f"{k} {v} ({mod_s(v)})" for k, v in scores.items())

        skill_map = {
            "acrobatics":"DEX","animal handling":"WIS","arcana":"INT","athletics":"STR","deception":"CHA",
            "history":"INT","insight":"WIS","intimidation":"CHA","investigation":"INT","medicine":"WIS",
            "nature":"INT","perception":"WIS","performance":"CHA","persuasion":"CHA","religion":"INT",
            "sleight of hand":"DEX","stealth":"DEX","survival":"WIS"
        }
        merged_skills = []
        for sk_name, sk_val in (m.get("skill") or {}).items():
            ab = skill_map.get(sk_name.lower(), "WIS")
            b_bonus = int(str(sk_val).replace("+", ""))
            d_bonus = (scores[ab] - 10) // 2 + (pb if sk_name.lower() in druid_skills else 0)
            merged_skills.append(f"{sk_name.title()} {max(b_bonus, d_bonus):+d}")

        notes = []
        if is_2024 and ("moon" in (sub_name or "").lower()):
            notes.append("Radiant Strikes: Melee form attacks can deal Radiant or normal damage.")
            if level >= 6:
                notes.append(f"Improved Circle Forms: +{wis_mod} to Concentration CON saves.")
            if level >= 14:
                notes.append("Lunar Form: Once per turn on a hit, deal +2d10 Radiant damage.")
        elif (not is_2024) and is_moon and level >= 6:
            notes.append("Primal Strike: Beast attacks count as magical.")

        lines = [
            f"=== WILD SHAPE FORM: {m.get('name')} [{m.get('source')}] (CR {beast['cr_str']}) ===",
            f"AC: {eff_ac}{ac_note} | {hp_line}",
            f"Speed: {', '.join(spd_parts) or '30 ft.'}",
            f"Merged Stats (Beast Physical + Druid Mental): {stat_row}",
        ]
        if merged_skills:
            lines.append("Skills (Higher of Beast/Druid): " + ", ".join(merged_skills))
        if m.get("senses"):
            lines.append("Senses: " + ", ".join(m["senses"]))
        if notes:
            lines.append("Druid Form Bonuses: " + " ".join(notes))
        for sec_k, sec_lbl in [("trait", "Traits"), ("action", "Actions"), ("bonus", "Bonus Actions"), ("reaction", "Reactions")]:
            for item in (m.get(sec_k) or []):
                if isinstance(item, dict) and item.get("name"):
                    body = flatten_entries(item.get("entries", [])).strip()
                    lines.append(f"  * [{sec_lbl[:-1]}] {item['name']}: {body}")
        return "\n".join(lines) + "\n"

    def get_image_path(self, kind, name):
        import os, re
        if not name:
            return None
        clean = re.sub(r"\s*\[[^\]]+\]$", "", str(name)).strip()
        src_m = re.search(r"\[([^\]]+)\]$", str(name).strip())
        pref_src = src_m.group(1).strip().lower() if src_m else ""
        base_np = re.sub(r"\s*\([^)]+\)$", "", clean).strip()

        if not hasattr(self, "_img_index"):
            self._img_index = {}
            img_root = _engine_dir("reference_data", "img")
            for k_type, fn, top_k in [
                ("species", "fluff-races.json", "raceFluff"),
                ("background", "fluff-backgrounds.json", "backgroundFluff"),
                ("feat", "fluff-feats.json", "featFluff"),
                ("spell", "fluff-spells.json", "spellFluff"),
                ("item", "fluff-items.json", "itemFluff"),
            ]:
                for ent in _read_json(_engine_path("reference_data", "data", fn)).get(top_k, []):
                    if isinstance(ent, dict):
                        en, es = (ent.get("name") or "").strip().lower(), (ent.get("source") or "").strip().lower()
                        for im in (ent.get("images") or []):
                            href = im.get("href", {}) if isinstance(im, dict) else {}
                            if href.get("type") == "internal" and href.get("path"):
                                fp = os.path.join(img_root, *href["path"].lstrip("/").split("/"))
                                if os.path.isfile(fp):
                                    self._img_index.setdefault((k_type, en, es), fp)
                                    self._img_index.setdefault((k_type, en, ""), fp)
                                    break
            cls_dir = _engine_dir("reference_data", "data", "class")
            if os.path.isdir(cls_dir):
                for fn in os.listdir(cls_dir):
                    if fn.startswith("fluff-class-") and fn.endswith(".json"):
                        jd = _read_json(os.path.join(cls_dir, fn))
                        for top_k, k_type in [("classFluff", "class"), ("subclassFluff", "subclass")]:
                            for ent in jd.get(top_k, []):
                                if isinstance(ent, dict):
                                    en, es = (ent.get("name") or "").strip().lower(), (ent.get("source") or "").strip().lower()
                                    for im in (ent.get("images") or []):
                                        href = im.get("href", {}) if isinstance(im, dict) else {}
                                        if href.get("type") == "internal" and href.get("path"):
                                            fp = os.path.join(img_root, *href["path"].lstrip("/").split("/"))
                                            if os.path.isfile(fp):
                                                self._img_index.setdefault((k_type, en, es), fp)
                                                self._img_index.setdefault((k_type, en, ""), fp)
                                                break
            for sub, k_type in [("races","species"),("backgrounds","background"),("classes","class"),("feats","feat"),("items","item"),("spells","spell")]:
                sub_dir = os.path.join(img_root, sub)
                if os.path.isdir(sub_dir):
                    for r, _, files in os.walk(sub_dir):
                        rel_p = os.path.relpath(r, sub_dir).split(os.sep)
                        f_src = rel_p[0].lower() if rel_p and rel_p[0] != "." else ""
                        for fn in files:
                            if fn.lower().endswith((".webp", ".png", ".jpg", ".jpeg")):
                                stem = os.path.splitext(fn)[0].replace("-", " ").strip().lower()
                                fp = os.path.join(r, fn)
                                self._img_index.setdefault((k_type, stem, f_src), fp)
                                self._img_index.setdefault((k_type, stem, ""), fp)
                                if k_type == "class":
                                    self._img_index.setdefault(("subclass", stem, f_src), fp)
                                    self._img_index.setdefault(("subclass", stem, ""), fp)

        for cand in dict.fromkeys([clean.lower(), base_np.lower()]):
            if pref_src and (kind, cand, pref_src) in self._img_index:
                return self._img_index[(kind, cand, pref_src)]
            if (kind, cand, "") in self._img_index:
                return self._img_index[(kind, cand, "")]
        return None

    def get_fluff_text(self, kind, name):
        if not name: return ""
        clean = re.sub(r"\s*\[[^\]]+\]$", "", str(name)).strip()
        src_m = re.search(r"\[([^\]]+)\]$", str(name).strip())
        pref_src = src_m.group(1).strip().lower() if src_m else ""
        if not hasattr(self, "_fluff_cache"):
            self._fluff_cache = {}
            for kt, fn, tk in [("species", "fluff-races.json", "raceFluff"), ("background", "fluff-backgrounds.json", "backgroundFluff")]:
                for ent in _read_json(_engine_path("reference_data", "data", fn)).get(tk, []):
                    if isinstance(ent, dict):
                        en, es = (ent.get("name") or "").strip().lower(), (ent.get("source") or "").strip().lower()
                        tx = flatten_entries(ent.get("entries", [])).strip()
                        if tx and es.upper() in {s.upper() for s in self.srcs}:
                                        prio = {"xphb": 1, "frhof": 2, "efa": 3, "au": 9}
                                        self._fluff_cache[(kt, en, es)] = tx
                                        if (kt, en, "") not in self._fluff_cache or prio.get(es, 5) < self._fluff_cache.get((kt, en, "_p"), 9):
                                            self._fluff_cache[(kt, en, "")] = tx; self._fluff_cache[(kt, en, "_p")] = prio.get(es, 5)
            cdir = _engine_dir("reference_data", "data", "class")
            if os.path.isdir(cdir):
                for fn in os.listdir(cdir):
                    if fn.startswith("fluff-class-") and fn.endswith(".json"):
                        jd = _read_json(os.path.join(cdir, fn))
                        for tk, kt in [("classFluff", "class"), ("subclassFluff", "subclass")]:
                            for ent in jd.get(tk, []):
                                if isinstance(ent, dict):
                                    en, es = (ent.get("name") or "").strip().lower(), (ent.get("source") or "").strip().lower()
                                    tx = flatten_entries(ent.get("entries", [])).strip()
                                    if tx: self._fluff_cache[(kt, en, es)] = tx; self._fluff_cache.setdefault((kt, en, ""), tx)
        return self._fluff_cache.get((kind, clean.lower(), pref_src)) or self._fluff_cache.get((kind, clean.lower(), ""), "")

    def get_class_subchoices(self, choice_val):
        ck = (choice_val or "").strip().lower()
        if ck == "thaumaturge":
            c0 = [s for s in self.get_spells_for_class("Cleric", 0) if str(self.spell_lookup.get(s, {}).get("Level", "")) == "0"]
            return [{"key": "thaum_cantrip", "label": "Bonus Cantrip:", "kind": "spell", "options": c0}]
        if ck == "magician":
            c0 = [s for s in self.get_spells_for_class("Druid", 0) if str(self.spell_lookup.get(s, {}).get("Level", "")) == "0"]
            return [{"key": "mag_cantrip", "label": "Bonus Cantrip:", "kind": "spell", "options": c0}]
        if ck == "scholar":
            return [{"key": "scholar_exp", "label": "Scholar Expertise Skill:", "kind": "expertise", "options": ["Arcana", "History", "Investigation", "Medicine", "Nature", "Religion"]}]
        if ck == "elemental fury":
            return [{"key": "ef_type", "label": "Elemental Fury Type:", "kind": "text", "options": ["Potent Spellcasting", "Primal Strike"]}]
        if ck == "primal strike":
            return [{"key": "ps_dmg", "label": "Primal Strike Element:", "kind": "text", "options": ["Cold", "Fire", "Lightning", "Thunder"]}]
        if ck in ("weapon +1", "weapon, +2", "returning weapon", "repeating shot", "dazzling weapon", "weapon of warning"):
            weps = sorted(it["name"] for it in self.equipment_items if it["category"] == "Weapons" and not it["is_magic"])
            if ck == "returning weapon": weps = [w for w in weps if "thrown" in self.equipment_lookup.get(w, {}).get("original", "").lower()]
            elif ck == "repeating shot": weps = [w for w in weps if "ammunition" in self.equipment_lookup.get(w, {}).get("original", "").lower()]
            elif ck == "dazzling weapon": weps = [w for w in weps if any(k in self.equipment_lookup.get(w, {}).get("original", "").lower() for k in ("thrown", "versatile"))]
            return [{"key": "rep_variant", "label": "Base Weapon:", "kind": "text", "options": weps}]
        if ck in ("armor +1", "armor, +2", "armor of resistance"):
            arms = sorted(it["name"] for it in self.equipment_items if it["category"] == "Armor" and not it["is_magic"] and it["tag"] != "[Shield]")
            out_a = [{"key": "rep_variant", "label": "Base Armor:", "kind": "text", "options": arms}]
            if ck == "armor of resistance":
                out_a.append({"key": "rep_res", "label": "Resistance Type:", "kind": "text", "options": ["Acid", "Cold", "Fire", "Force", "Lightning", "Necrotic", "Poison", "Psychic", "Radiant", "Thunder"]})
            return out_a
        if ck in ("permanent common magic item", "uncommon wondrous item", "rare wondrous item"):
            trar = "Common" if "common" in ck else ("Uncommon" if "uncommon" in ck else "Rare")
            pool = sorted(it["name"] for it in self.equipment_items if it["is_magic"] and it.get("rarity") == trar and (trar != "Common" or not any(x in it["name"].lower() for x in ("potion", "scroll"))))
            return [{"key": "rep_variant", "label": f"{trar} Item:", "kind": "text", "options": pool}]
        if ck == "pact of the chain":
            return [{"key": "chain_familiar", "label": "Chain Familiar:", "kind": "text", "options": ["Imp", "Pseudodragon", "Quasit", "Skeleton", "Slaad Tadpole", "Sphinx of Wonder", "Sprite", "Venomous Snake"]}]
        if ck == "blessed strikes":
            return [{"key": "bs_type", "label": "Blessed Strikes Option:", "kind": "text", "options": ["Divine Strike", "Potent Spellcasting"]}]
        return []
    def get_feat_choices(self, feat_name, current_vals=None):
        ft = self.feat_json_by_name.get(feat_name)
        if not ft:
            return []
        cur, res = current_vals or {}, []
        for idx, ab in enumerate(ft.get("ability", [])):
            if isinstance(ab, dict):
                opts = [AB_SHORT_TO_FULL[k.lower()] for k in ab.get("choose", {}).get("from", []) if k.lower() in AB_SHORT_TO_FULL]
                opts += [AB_SHORT_TO_FULL[k.lower()] for k in ab if k.lower() in AB_SHORT_TO_FULL]
                opts = list(dict.fromkeys(opts))
                if opts:
                    res.append({"key": f"asi_{idx}", "label": "Ability Increase (+1):", "kind": "asi", "options": opts})
        if "magic initiate" in feat_name.lower():
            sl_key = "spell_list"
            slist = cur.get(sl_key) or "Wizard"
            res.append({"key": sl_key, "label": "Spell List:", "kind": "spell_list", "options": ["Cleric", "Druid", "Wizard"]})
            c0 = [s for s in self.get_spells_for_class(slist, 0) if str(self.spell_lookup.get(s, {}).get("Level", "")) == "0"]
            s1 = [s for s in self.get_spells_for_class(slist, 1) if str(self.spell_lookup.get(s, {}).get("Level", "")) == "1"]
            res.append({"key": "mi_c1", "label": f"{slist} Cantrip #1:", "kind": "spell", "options": c0})
            res.append({"key": "mi_c2", "label": f"{slist} Cantrip #2:", "kind": "spell", "options": c0})
            res.append({"key": "mi_s1", "label": f"{slist} Level 1 Spell:", "kind": "spell", "options": s1})
        elif "skilled" == feat_name.lower():
            all_sk = sorted(k.title() for k in SKILL_NAME_TO_CB)
            for i in range(1, 4):
                res.append({"key": f"sk_{i}", "label": f"Skill Proficiency #{i}:", "kind": "skill", "options": all_sk})
        elif "skill expert" == feat_name.lower():
            all_sk = sorted(k.title() for k in SKILL_NAME_TO_CB)
            res.append({"key": "sk_1", "label": "Skill Proficiency:", "kind": "skill", "options": all_sk})
            res.append({"key": "exp_1", "label": "Skill Expertise:", "kind": "expertise", "options": all_sk})
        elif "elemental adept" == feat_name.lower():
            res.append({"key": "elem", "label": "Damage Type:", "kind": "text", "options": ["Acid", "Cold", "Fire", "Lightning", "Thunder"]})
        elif "fey touched" == feat_name.lower():
            res.append({"key": "fixed_sp", "label": "Granted Spell:", "kind": "spell", "options": ["Misty Step"]})
            s1 = [s for s, r in sorted(self.spell_lookup.items()) if str(r.get("Level", "")) == "1" and any(x in str(r.get("School", "")).lower() for x in ("div", "enc"))]
            res.append({"key": "ft_s1", "label": "Level 1 Div/Enc Spell:", "kind": "spell", "options": s1})
        elif "shadow touched" == feat_name.lower():
            res.append({"key": "fixed_sp", "label": "Granted Spell:", "kind": "spell", "options": ["Invisibility"]})
            s1 = [s for s, r in sorted(self.spell_lookup.items()) if str(r.get("Level", "")) == "1" and any(x in str(r.get("School", "")).lower() for x in ("ill", "nec"))]
            res.append({"key": "st_s1", "label": "Level 1 Ill/Nec Spell:", "kind": "spell", "options": s1})
        elif "telekinetic" == feat_name.lower():
            res.append({"key": "fixed_sp", "label": "Granted Cantrip:", "kind": "spell", "options": ["Mage Hand"]})
        elif "telepathic" == feat_name.lower():
            res.append({"key": "fixed_sp", "label": "Granted Spell:", "kind": "spell", "options": ["Detect Thoughts"]})
        return res
    def _scan_text_prof_choices(self, feat_obj, lvl, results):
        fname = feat_obj.get("name", "").strip()
        if not fname or fname.lower() == "tool proficiency": return
        txt = flatten_entries(feat_obj.get("entries", []))
        tl = txt.lower()
        artisans = ["Alchemist's Supplies", "Brewer's Supplies", "Calligrapher's Supplies", "Carpenter's Tools", "Cartographer's Tools", "Cobbler's Tools", "Cook's Utensils", "Glassblower's Tools", "Jeweler's Tools", "Leatherworker's Tools", "Mason's Tools", "Painter's Supplies", "Potter's Tools", "Smith's Tools", "Tinker's Tools", "Weaver's Tools", "Woodcarver's Tools"]
        instruments = ["Bagpipes", "Drum", "Dulcimer", "Flute", "Horn", "Lute", "Lyre", "Pan Flute", "Shawm", "Viol"]
        gaming = ["Dice Set", "Dragonchess Set", "Playing Card Set", "Three-Dragon Ante Set"]
        all_tools = sorted(artisans + instruments + gaming + ["Disguise Kit", "Forgery Kit", "Herbalism Kit", "Navigator's Tools", "Poisoner's Kit", "Thieves' Tools"])
        all_skills = sorted(k.title() for k in SKILL_NAME_TO_CB)
        is_cond = "already have this proficiency" in tl or "already proficient" in tl
        sfx = ""
        if re.search(r"(?:one|a|another|other)\s+(?:type\s+of\s+)?artisan's\s+tools?(?:\s+of\s+your\s+choice)?", tl):
            results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}{sfx}", "options": artisans})
        elif re.search(r"(?:one|a|another|other)\s+(?:type\s+of\s+)?musical\s+instrument(?:\s+of\s+your\s+choice)?", tl):
            results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}{sfx}", "options": instruments})
        elif re.search(r"(?:one|a|another|other)\s+(?:type\s+of\s+)?gaming\s+set(?:\s+of\s+your\s+choice)?", tl):
            results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}{sfx}", "options": gaming})
        elif re.search(r"proficiency\s+with\s+(?:one|a|another|other)\s+(?:type\s+of\s+)?tool(?:s)?\s+of\s+your\s+choice", tl):
            results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}{sfx}", "options": all_tools})
        m_sk = re.search(r"proficiency\s+in\s+(?:one|a|another|other)\s+(?:of\s+the\s+following\s+)?skills?(?:\s+of\s+your\s+choice)?(?:[:\s]+([^.]+))?", tl)
        if m_sk and "choose" not in fname.lower():
            raw_pool = m_sk.group(1) or ""
            pool = [s.title() for s in SKILL_NAME_TO_CB if re.search(rf"\b{re.escape(s)}\b", raw_pool)] or all_skills
            results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}{sfx}", "options": sorted(pool)})

    def _extract_choice_nodes(self, feat_obj, lvl, results, ref_children=None):
        fname = feat_obj.get("name", "").strip()
        if not fname or fname.lower() in ("ability score improvement", "epic boon"):
            return
        def walk(entries):
            if not isinstance(entries, list):
                return
            refs = [e for e in entries if isinstance(e, dict) and e.get("type") in ("refSubclassFeature", "refClassFeature")]
            intro = " ".join(e for e in entries if isinstance(e, str)).lower()
            if len(refs) >= 2 and any(k in intro for k in ("choose", "following options", "one of the following", "gain one")):
                opts = []
                for opt in refs:
                    ref_str = opt.get("classFeature") or opt.get("subclassFeature") or ""
                    oname = (opt.get("name") or ref_str.split("|").pop(0)).strip()
                    if oname:
                        opts.append(oname)
                        if ref_children is not None: ref_children.add(oname.lower())
                if len(opts) >= 2:
                    results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}", "options": opts})
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                et = entry.get("type", "")
                if et == "options":
                    cnt, opts = int(entry.get("count", 1) or 1), []
                    if cnt == 1 and "three " in intro: cnt = 3
                    elif cnt == 1 and "two " in intro: cnt = 2
                    for opt in entry.get("entries", []):
                        if isinstance(opt, dict):
                            ref_str = opt.get("classFeature") or opt.get("subclassFeature") or opt.get("optionalfeature") or ""
                            oname = (opt.get("name") or ref_str.split("|").pop(0)).strip()
                            if ref_children is not None and (opt.get("classFeature") or opt.get("subclassFeature")) and oname:
                                ref_children.add(oname.lower())
                            if oname:
                                opts.append(oname)
                                if oname not in self.choice_desc_lookup:
                                    crow = self.feat_cond_by_name.get(oname.lower())
                                    orig = crow.get("Original") if crow and crow.get("Original") else flatten_entries(opt.get("entries", []))
                                    if orig:
                                        self.choice_desc_lookup[oname] = {"Name": oname, "Original": orig, "Condensed": crow.get("Condensed") if crow and crow.get("Condensed") else orig}
                    if len(opts) >= 2:
                        for i in range(cnt):
                            results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}" if cnt == 1 else f"[Lvl {lvl}] {fname} (#{i+1})", "options": opts})
                elif et == "list":
                    bopts = [it["name"].strip().rstrip(".") for it in entry.get("items", []) if isinstance(it, dict) and it.get("name")]
                    for it in entry.get("items", []):
                        if isinstance(it, dict) and it.get("name") and it["name"].strip().rstrip(".") not in self.choice_desc_lookup:
                            orig = flatten_entries(it.get("entries", it.get("entry", [])))
                            self.choice_desc_lookup[it["name"].strip().rstrip(".")] = {"Name": it["name"].strip().rstrip("."), "Original": orig, "Condensed": _condense_hb(orig)}
                    if len(bopts) >= 2 and any(k in fname.lower() for k in ("order", "versatility", "strike", "fury", "prey", "tactic", "scholar", "totem", "aspect", "terrain", "favored", "land", "circle")):
                        results.append({"level": lvl, "label": f"[Lvl {lvl}] {fname}", "options": bopts})
                if "entries" in entry:
                    walk(entry["entries"])
        walk(feat_obj.get("entries", []))

    def get_dynamic_class_choices(self, cls_name, sub_name, level, ref_children=None):
        if not cls_name:
            return []
        if ref_children is None: ref_children = set()
        data, results = self.class_json_data.get(cls_name, {}), []
        for grp, target in (("class", cls_name), ("subclass", sub_name)):
            for obj in data.get(grp, []):
                if obj.get("name", "").lower() == (target or "").lower():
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
            if cf.get("source") in self.srcs and int(cf.get("level", 99)) <= level:
                self._extract_choice_nodes(cf, int(cf.get("level", 1)), results, ref_children); self._scan_text_prof_choices(cf, int(cf.get("level", 1)), results)
        if sub_name:
            sc_clean = re.sub(r"\s*\[[^\]]+\]$", "", sub_name).strip()
            sc_short = next((sc.get("shortName", sc_clean) for sc in data.get("subclass", []) if sc.get("name") in (sub_name, sc_clean) and sc.get("source") in self.srcs), sc_clean)
            for scf in data.get("subclassFeature", []):
                if int(scf.get("level", 99)) <= level and scf.get("subclassShortName", "").lower() in {sc_short.lower(), sc_clean.lower(), sub_name.lower()}:
                    if scf.get("name", "").strip().lower() not in (ref_children or set()):
                        self._extract_choice_nodes(scf, int(scf.get("level", 3)), results, ref_children); self._scan_text_prof_choices(scf, int(scf.get("level", 3)), results)
        for cf in data.get("classFeature", []):
            if cf.get("source") in self.srcs and int(cf.get("level", 99)) <= level and "weapon mastery" in cf.get("name", "").lower():
                txt_wm = flatten_entries(cf.get("entries", []))
                m_wm = re.search(r"mastery properties of\s+(one|two|three|four|five|six|\d+)\s+kinds? of\s+([^.]+?)\s+of your choice", txt_wm, re.I)
                if m_wm and not any("Weapon Mastery" in r["label"] for r in results):
                    w_map = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
                    raw_n = m_wm.group(1).lower()
                    cnt = int(raw_n) if raw_n.isdigit() else w_map.get(raw_n, 2)
                    if cls_name == "Fighter":
                        cnt = 6 if level >= 16 else (5 if level >= 10 else (4 if level >= 4 else 3))
                    scope = m_wm.group(2).lower()
                    _, wep_ok = (None, None)
                    w_raw = " ".join(self.class_meta.get(cls_name, {}).get("weapon_profs", [])).lower()
                    w_pool = []
                    for it in self.equipment_items:
                        if it.get("category") != "Weapons" or it.get("is_magic"): continue
                        orig_l = it.get("original", "").lower()
                        m_mst = re.search(r"Weapon Mastery \(2024\):\s*([^\r\n]+)", it.get("original", ""))
                        if not m_mst: continue
                        if "martial" not in scope and "Martial" in it.get("tag", ""): continue
                        if "simple" not in w_raw and "martial" not in w_raw: pass
                        elif "martial" not in w_raw and "Martial" in it.get("tag", "") and not ("finesse" in w_raw and any(p in orig_l for p in ("finesse", "light"))): continue
                        w_pool.append(f"{it['name']} ({m_mst.group(1).strip()})")
                    w_pool = sorted(dict.fromkeys(w_pool))
                    if w_pool:
                        lv_wm = int(cf.get("level", 1))
                        for idx in range(1, cnt + 1):
                            results.append({"level": lv_wm, "label": f"[Lvl {lv_wm}] Weapon Mastery (#{idx})", "options": w_pool})
        if cls_name == "Artificer" and level >= 2 and not any("Replicate Magic Item" in r["label"] for r in results):
            p2 = ["Alchemy Jug", "Bag of Holding", "Cap of Water Breathing", "Permanent Common Magic Item", "Goggles of Night", "Manifold Tool", "Repeating Shot", "Returning Weapon", "Rope of Climbing", "Sending Stones", "Shield +1", "Wand of Magic Detection", "Wand of Secrets", "Wand of the War Mage +1", "Weapon +1", "Wraps of Unarmed Power, +1"]
            p6 = ["Armor +1", "Boots of Elvenkind", "Boots of the Winding Path", "Cloak of Elvenkind", "Cloak of the Manta Ray", "Dazzling Weapon", "Eyes of Charming", "Eyes of Minute Seeing", "Gloves of Thievery", "Helm of Awareness", "Lantern of Revealing", "Mind Sharpener", "Necklace of Adaptation", "Pipes of Haunting", "Repulsion Shield", "Ring of Swimming", "Ring of Water Walking", "Sentinel Shield", "Spell-Refueling Ring", "Wand of Magic Missiles", "Wand of Web", "Weapon of Warning"]
            p10 = ["Armor of Resistance", "Dagger of Venom", "Elven Chain", "Ring of Feather Falling", "Ring of Jumping", "Ring of Mind Shielding", "Shield, +2", "Uncommon Wondrous Item", "Wand of the War Mage, +2", "Weapon, +2", "Wraps of Unarmed Power, +2"]
            p14 = ["Armor, +2", "Arrow-Catching Shield", "Flame Tongue", "Rare Wondrous Item", "Ring of Free Action", "Ring of Protection", "Ring of the Ram"]
            unlocks = [(2, 4), (6, 1), (10, 1), (14, 1), (18, 1)]
            pool = sorted(p2 + (p6 if level >= 6 else []) + (p10 if level >= 10 else []) + (p14 if level >= 14 else []))
            for ulvl, cnt in unlocks:
                if level >= ulvl:
                    for idx in range(1, cnt + 1):
                        results.append({"level": ulvl, "label": f"[Lvl {ulvl}] Replicate Magic Item Plan (#{idx})", "options": pool})
        seen, seen_cat, ordered = set(), set(), []
        for item in sorted(results, key=lambda x: (x["level"], x["label"])):
            sfx_part = item["label"].partition(" — ")[-1]
            cat_k = (item["level"], sfx_part) if sfx_part else None
            if item["label"] not in seen and (cat_k is None or cat_k not in seen_cat):
                seen.add(item["label"])
                if cat_k: seen_cat.add(cat_k)
                ordered.append(item)
        return ordered
    def get_choice_row(self, name):
        return (
            self.choice_desc_lookup.get(name)
            or self.feat_lookup.get(name)
            or self.feat_cond_by_name.get(name.lower())
            or next((r for r in self.class_features if r.get("Name", "").strip().lower() == name.lower()), None)
        )
    def get_auto_class_spells(self, cls_name, sub_name, level):
        if not cls_name:
            return []
        data = self.class_json_data.get(cls_name, {})
        found = []
        def parse_add_spells(add_list):
            for blk in (add_list or []):
                if not isinstance(blk, dict):
                    continue
                for key in ("prepared", "known", "innate"):
                    lvl_map = blk.get(key)
                    if not isinstance(lvl_map, dict):
                        continue
                    for req_k, entries in lvl_map.items():
                        req_lvl = int(req_k) if str(req_k).isdigit() else 1
                        if level < req_lvl:
                            continue
                        items = entries if isinstance(entries, list) else (entries.get("_", []) if isinstance(entries, dict) else [])
                        for item in items:
                            if isinstance(item, str):
                                sname = item.split("|").pop(0).split("#").pop(0).strip().title()
                                for real in self.spell_lookup:
                                    if real.lower() == sname.lower() and real not in found:
                                        found.append(real)
        for c in data.get("class", []):
            if c.get("name") == cls_name and c.get("source") in self.srcs:
                parse_add_spells(c.get("additionalSpells"))
        for cf in data.get("classFeature", []):
            if cf.get("source") in self.srcs and int(cf.get("level", 99)) <= level:
                parse_add_spells(cf.get("additionalSpells"))
        if sub_name:
            sc_short = next((sc.get("shortName", sub_name) for sc in data.get("subclass", []) if sc.get("name") == sub_name and sc.get("source") in self.srcs), sub_name)
            for sc in data.get("subclass", []):
                if sc.get("name") == sub_name and sc.get("source") in self.srcs:
                    parse_add_spells(sc.get("additionalSpells"))
            for scf in data.get("subclassFeature", []):
                if scf.get("source") in self.srcs and int(scf.get("level", 99)) <= level and scf.get("subclassShortName") in (sc_short, sub_name):
                    parse_add_spells(scf.get("additionalSpells"))
        return found
    def get_spells_for_class(self, cls_name, max_spell_lvl=9):
        clean_cls = re.sub(r"\s*\[[^\]]+\]$", "", (cls_name or "")).strip()
        if not clean_cls:
            return sorted(self.spell_lookup.keys())
        out = []
        for sp_name, row in self.spell_lookup.items():
            slvl = int(row.get("Level", "0")) if str(row.get("Level", "0")).isdigit() else 0
            if slvl <= max_spell_lvl:
                src_k = row.get("Source", "XPHB").lower()
                c_by_src = self.spell_classes.get(src_k, {}).get(sp_name.lower(), {}).get("class", {})
                merged = {}
                for m in c_by_src.values():
                    if isinstance(m, dict):
                        merged.update(m)
                if not merged or clean_cls in merged:
                    out.append(sp_name)
        return sorted(out)
    def get_class_table_progression(self, cls_name, col_hint=""):
        clean_c = re.sub(r"\s*\[[^\]]+\]$", "", (cls_name or "")).strip()
        data = self.class_json_data.get(cls_name) or self.class_json_data.get(clean_c) or {}
        hint = re.sub(r"[^a-z0-9]+", " ", (col_hint or "").lower()).strip()
        best_vals = None
        best_score = -1
        for c in data.get("class", []):
            if c.get("source") not in self.srcs:
                continue
            for grp in c.get("classTableGroups", []):
                labels = [strip_5etools(str(lbl)) for lbl in grp.get("colLabels", [])]
                rows = grp.get("rows") or grp.get("rowsSpellProgression") or []
                if not labels or len(rows) < 20:
                    continue
                for ci, lbl in enumerate(labels):
                    norm_l = re.sub(r"[^a-z0-9]+", " ", lbl.lower()).strip()
                    score = 0
                    if hint and norm_l == hint:
                        score = 100
                    elif hint and (hint in norm_l or norm_l in hint):
                        score = 70
                    elif hint and any(w in norm_l for w in hint.split() if len(w) > 3):
                        score = 40
                    if score > best_score:
                        vals = []
                        for r in rows[:20]:
                            cell = r[ci] if isinstance(r, list) and ci < len(r) else ""
                            if isinstance(cell, dict):
                                if "value" in cell:
                                    cell = cell["value"]
                                elif "rolls" in cell:
                                    cell = "/".join(f"{x.get('number',1)}d{x.get('faces',6)}" for x in cell["rolls"] if isinstance(x, dict))
                                else:
                                    cell = flatten_entries(cell)
                            vals.append(strip_5etools(str(cell)).strip())
                        if any(v and v not in ("-", "—", "0") for v in vals):
                            best_score = score
                            best_vals = vals
        if not best_vals or best_score <= 0:
            return ""
        changes = []
        last_v = None
        for lvl_i, v in enumerate(best_vals, start=1):
            if v in ("", "-", "—", "0"):
                continue
            if v != last_v:
                changes.append(f"lvl{lvl_i}, {v}")
                last_v = v
        return "; ".join(changes)

    def get_auto_class_features(self, cls_name, sub_name, level):
        excluded = set()
        self.get_dynamic_class_choices(cls_name, sub_name, 20, ref_children=excluded)
        cl, sl = cls_name.strip().lower(), (sub_name or "").strip().lower()
        prio = {"XPHB": 1, "FRHoF": 2, "EFA": 3, "ABH": 4, "LFL": 5, "RHW": 6, "WoW": 7, "AU": 9}
        by_key = {}
        for r in self.class_features:
            src = (r.get("Source") or "").strip()
            if src and src not in self.srcs: continue
            if r.get("Class", "").strip().lower() != cl: continue
            lv = int(float(r.get("Level", "99") or 99))
            if lv > level: continue
            fn = r.get("Name", "").strip()
            fnl = fn.lower()
            if fnl in excluded: continue
            ok = (r.get("Type") == "classFeature")
            if not ok and sl:
                owner = r.get("Subclass", "").strip().lower() or self.sub_feat_owner.get((cl, fnl), "")
                ok = (owner == sl or sl in fnl)
            if ok:
                k = (lv, fnl)
                if k not in by_key or prio.get(src, 5) < prio.get((by_key[k].get("Source") or "").strip(), 5):
                    row_c = dict(r)
                    if "replicate magic item" in fnl:
                        keep_lns, skip_lvl = [], False
                        for ln in (row_c.get("Original") or "").splitlines():
                            m_lv = re.search(r"artificer level\s+(\d+)\+", ln, re.IGNORECASE)
                            if m_lv: skip_lvl = int(m_lv.group(1)) > level
                            if not skip_lvl: keep_lns.append(ln)
                        row_c["Original"] = "\n".join(keep_lns)
                    by_key[k] = row_c
        return [by_key[k] for k in sorted(by_key.keys(), key=lambda x: (x[0], x[1]))]
def _clean_cast_time(raw_ct):
    s = strip_5etools(str(raw_ct or "")).strip()
    m = re.search(r"(\d+)\s*(Bonus Action|Reaction|Action|Minutes?|Hours?|Days?)", s, re.I)
    if m:
        num, u = m.group(1), m.group(2).lower()
        if "bonus" in u: return "Bonus Action" if num == "1" else f"{num} Bonus Actions"
        if "react" in u: return "Reaction"
        if "act" in u: return "Action" if num == "1" else f"{num} Actions"
        if "min" in u: return f"{num} Minute" if num == "1" else f"{num} Minutes"
        if "hour" in u: return f"{num} Hour" if num == "1" else f"{num} Hours"
        if "day" in u: return f"{num} Day" if num == "1" else f"{num} Days"
    return s.split(",", 1)[0].strip()

def format_equipment_box(eq_items, max_chars=44):
    import textwrap
    lines = []
    for raw in (eq_items or []):
        if isinstance(raw, dict):
            nm = (raw.get("name") or "").strip()
            txt = (raw.get("one_line") or nm).strip()
            is_rep = bool(raw.get("is_replicated"))
            is_magic = bool(raw.get("is_magic"))
            cat = raw.get("category", "")
        else:
            txt = str(raw).strip()
            is_rep = txt.startswith("[ ] ")
            if is_rep: txt = txt[4:].strip()
            elif txt.startswith(("• ", "- ", "* ")): txt = txt[2:].strip()
            nm, is_magic, cat = txt.split(":", 1)[0].strip(), ("+" in txt), ""
        if not txt: continue
        if (cat == "Weapons" or re.search(r":\s*\d+d\d+\s*\(", txt)) and not is_magic and not is_rep:
            txt = nm or txt.split(":", 1)[0].strip()
        bullet = "[ ] " if is_rep else "• "
        indent = "    " if is_rep else "  "
        wrapped = textwrap.wrap(txt, width=max_chars - len(bullet), subsequent_indent="")
        if not wrapped: continue
        lines.append(bullet + wrapped[0])
        for cont in wrapped[1:]: lines.append(indent + cont)
    return "\n".join(lines)

def _cond_txt(row, cmode):
    if not row: return ""
    txt = format_reference_text(row, "Condensed") if cmode == "Condensed" else pick_condensed_text(row, cmode)
    if cmode in ("Condensed", "Max Shorthand"):
        for k, v in [("Strength", "STR"), ("Dexterity", "DEX"), ("Constitution", "CON"), ("Intelligence", "INT"), ("Wisdom", "WIS"), ("Charisma", "CHA"), ("Saving Throw", "Save"), ("saving throw", "save"), ("Armor Class", "AC"), ("Hit Points", "HP"), ("Long Rest", "LR"), ("Short Rest", "SR"), ("Bonus Action", "BA"), ("Proficiency Bonus", "PB"), ("feet", "ft.")]:
            txt = txt.replace(k, v)
    return txt

def _sort_prog_lines(blob):
    lines, cur, blocks = blob.splitlines(), [], []
    for ln in lines:
        if re.match(r"^(?:Level|Lvl)\s+\d+\s*:", ln.strip(), re.I) and cur:
            blocks.append("\n".join(cur)); cur = [ln]
        else: cur.append(ln)
    if cur: blocks.append("\n".join(cur))
    def _lk(b):
        m = re.match(r"^(?:Level|Lvl)\s+(\d+)\s*:", b.strip(), re.I)
        return (1, int(m.group(1))) if m else (0, 0)
    return "\n".join(sorted(blocks, key=_lk))

def compute_sheet_fields(state, db: PersonaDatabase):
    lvl = max(1, min(20, int(state.get("level", 1))))
    pb, cmode = (lvl - 1) // 4 + 2, state.get("condense_mode", "Condensed")
    scores = state.get("scores", {k: 10 for k in ABILITY_INDEX})
    mods = {k: (int(scores.get(k, 10)) - 10) // 2 for k in ABILITY_INDEX}
    cls_n = re.sub(r"\s*\[[^\]]+\]$", "", state.get("class", "")).strip()
    hd = int((db.class_meta.get(state.get("class", "")) or db.class_meta.get(cls_n, {})).get("hd", 8))
    sp_full = state.get("species", "")
    sp_base = re.sub(r"\s*\([^)]+\)$", "", re.sub(r"\s*\[[^\]]+\]$", "", sp_full)).strip()
    m_sz = re.search(r"\((?:[^,)]+,\s*)?(Tiny|Small|Medium|Large)\)", sp_full, re.I)
    size_val = m_sz.group(1).title() if m_sz else "Medium"
    feats_list = state.get("feats") or []
    ch_low = {c.lower() for c in state.get("class_choices", [])}
    ft_low = {f.lower() for f in feats_list}
    spd = (35 if (sp_base == "Goliath" or "wood elf" in sp_full.lower()) else 30) + (10 if "speedy" in ft_low else 0)
    if cls_n == "Barbarian" and lvl >= 5: spd += 10
    if cls_n == "Monk" and lvl >= 2: spd += 10 + 5 * ((lvl - 2) // 4)
    fields = {
        "LvL": str(lvl), "Demographics 1": state.get("name", ""),
        "Demographics 2": state.get("background", ""), "Demographics 3": state.get("class", ""),
        "Demographics 4": sp_full, "Demographics 5": state.get("subclass", ""),
        "Proficiency Bonus": f"+{pb}",
        "Initiative": f"{'+' if mods['Dexterity'] >= 0 else ''}{mods['Dexterity']}",
        "HP1": str(state.get("max_hp", 10)), "HP2": f"{lvl}d{hd}",
        "Speed": f"{spd} ft.", "Size": size_val,
        "AC1": str(state["ac1"]) if state.get("ac1") not in (None, "") else "",
        "AC2": str(state["ac2"]) if state.get("ac2") not in (None, "") else "",
        "Appearance": state.get("appearance", ""), "Backstory": state.get("backstory", ""),
        "Alignment": state.get("alignment", ""), "Languages": state.get("languages", ""),
    }
    for ab, idx in ABILITY_INDEX.items():
        fields[f"Ability{idx}"] = str(scores.get(ab, 10))
        fields[f"Modifier{idx}"] = f"{'+' if mods[ab] >= 0 else ''}{mods[ab]}"
    profs = set(state.get("proficiencies", []))
    wep_items, tool_items = [], []
    wep_names_low = {it["name"].lower() for it in db.equipment_items if it.get("category") in ("Weapons", "Magic Weapons")}
    for item in (state.get("wt_proficiencies") or []):
        il = item.strip().lower()
        if not il: continue
        if il.startswith("light armor") or il == "light": profs.add("Proficiency25")
        elif il.startswith("medium armor") or il == "medium": profs.add("Proficiency26")
        elif il.startswith("heavy armor") or il == "heavy": profs.add("Proficiency27")
        elif "shield" in il: profs.add("Proficiency28")
        elif "weapon" in il or il in wep_names_low or any(w in il for w in ("simple", "martial", "crossbow", "longbow", "shortbow", "rapier", "scimitar", "shortsword", "longsword", "greatsword", "dagger", "quarterstaff", "firearm")):
            wep_items.append(item.strip())
        else:
            tool_items.append(item.strip())
    if state.get("shield"): profs.add("Shield")
    fields["Weapon Proficiencies"] = ", ".join(dict.fromkeys(wep_items))
    fields["Tool Proficiencies"] = ", ".join(dict.fromkeys(tool_items))
    exp_cbs = set(state.get("expertise", []))
    for sk_key, (ab_name, cb_name) in SKILL_DEFS.items():
        tot = mods[ab_name] + (pb if cb_name in profs else 0) + (pb if cb_name in exp_cbs else 0)
        if "thaumaturge" in ch_low and sk_key in ("Skill9", "Skill13"): tot += max(1, mods["Wisdom"])
        if "magician" in ch_low and sk_key in ("Skill9", "Skill12"): tot += max(1, mods["Wisdom"])
        fields[sk_key] = f"{'+' if tot >= 0 else ''}{tot}"
    fields["Passive Perception"] = str(10 + int(fields["Skill18"]))
    feat_low = {re.sub(r"\s*\([^)]+\)$", "", f).strip().lower() for f in feats_list} | {f.lower() for f in feats_list}
    cls_ch = [c for c in (state.get("class_choices") or []) if c.lower() not in feat_low and not db.feat_lookup.get(c)]
    auto_cf = db.get_auto_class_features(state.get("class", ""), state.get("subclass", ""), lvl)
    custom_sh = (state.get("custom_sheet_features") or "").strip()
    if custom_sh and cmode == "Max Shorthand":
        cls_blob = custom_sh
    else:
        c_txt = _sort_prog_lines("\n\n".join(f"Lvl {r.get('Level',1)} {r.get('Name','')}: {_cond_txt(r, cmode)}" for r in auto_cf if r.get("Name")))
        cls_blob = "\n\n".join(filter(None, [c_txt, *[f"{ch}: {_cond_txt(db.get_choice_row(ch), cmode)}" for ch in cls_ch]]))
    mid = len(cls_blob) // 2
    split = cls_blob.rfind("\n\n", 0, mid + 250)
    if split == -1: split = mid
    fields["Class1"] = cls_blob[:split].strip()
    fields["Class2"] = cls_blob[split:].strip()

    sp_row = next((r for r in db.sb_cond if r.get("Name", "").strip().lower() in (sp_full.lower(), sp_base.lower())), None)
    fields["Species"] = _cond_txt(sp_row, cmode)

    feat_blocks = []
    for ft_nm in feats_list:
        clean_fn = re.sub(r"\s*\([^)]+\)$", "", ft_nm).strip()
        frow = db.feat_lookup.get(ft_nm) or db.feat_lookup.get(clean_fn) or db.get_choice_row(ft_nm) or db.get_choice_row(clean_fn)
        feat_blocks.append(f"{ft_nm}: {_cond_txt(frow, cmode)}" if frow else ft_nm)
    fields["Feats"] = "\n\n".join(feat_blocks)

    for i, atk in enumerate((state.get("attacks") or [])[:6]):
        base_idx = i * 4 + 1
        fields[f"Attack{base_idx}"] = atk.get("name", "")
        fields[f"Attack{base_idx + 1}"] = atk.get("bonus", "")
        fields[f"Attack{base_idx + 2}"] = atk.get("damage", "")
        fields[f"Attack{base_idx + 3}"] = atk.get("notes", "")

    fields["Equipment"] = format_equipment_box(state.get("equipment", []))
    for i, att in enumerate((state.get("attunements") or [])[:3], start=1):
        fields[f"Magic Item Attunement {i}"] = att
    sc_ab = state.get("spellcasting_ability", "")
    if sc_ab in mods:
        sc_mod = mods[sc_ab]
        fields["Spellcasting Ability"] = sc_ab[:3].upper()
        fields["Spellcasting Modifier"] = f"{'+' if sc_mod >= 0 else ''}{sc_mod}"
        fields["Spell Save DC"] = str(8 + pb + sc_mod)
        fields["Spell Attack Bonus"] = f"{'+' if sc_mod + pb >= 0 else ''}{sc_mod + pb}"
    for lvl_s, cnt in (state.get("spell_slots") or {}).items():
        if cnt: fields[f"Total Spell Slots{lvl_s}"] = str(cnt)

    for idx, sp_name in enumerate((state.get("spells") or [])[:30]):
        sp = db.spell_lookup.get(sp_name, {})
        base = idx * 5 + 1
        lvl_s = str(sp.get("Level", "0")).strip()
        fields[f"Spell Table {base}"] = "0" if lvl_s == "0" else lvl_s
        fields[f"Spell Table {base + 1}"] = sp_name
        fields[f"Spell Table {base + 2}"] = _clean_cast_time(sp.get("Cast_Time", ""))
        fields[f"Spell Table {base + 3}"] = strip_5etools(sp.get("Range", ""))
        dur_s = strip_5etools(sp.get("Duration", ""))
        comp_s = strip_5etools(sp.get("Components", ""))
        note_s = (sp.get("Spell_Notes_2Line") or _cond_txt(sp, cmode)).replace("\n", " ")[:75]
        fields[f"Spell Table {base + 4}"] = note_s or dur_s
        chk_base = 151 + idx * 3
        if "concentration" in dur_s.lower(): profs.add(f"Spell Table {chk_base}")
        if "ritual" in (sp.get("School", "") + " " + sp.get("Cast_Time", "")).lower(): profs.add(f"Spell Table {chk_base + 1}")
        if re.search(r"\bM\b", comp_s): profs.add(f"Spell Table {chk_base + 2}")
    return fields, profs

def apply_snap_to_doc(doc):
    try:
        import snap_to_line as stl
    except Exception:
        return
    scale = 4.0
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
            f_off, f_size = stl.get_formula_offset(fname), stl.get_formula_size(fname)
            if f_off is not None or f_size is not None:
                dx, dy = f_off if f_off is not None else (0.0, 0.0)
                if dx != 0.0 or dy != 0.0:
                    widget.rect = pymupdf.Rect(rect.x0 + dx, rect.y0 + dy, rect.x1 + dx, rect.y1 + dy)
                if f_size is not None:
                    widget.text_fontsize = float(f_size)
                stl.update_widget_preserve_q(doc, widget)
                continue
            if fname in stl.MULTILINE_FIELD_MAP:
                ml_min, ml_max = stl.MULTILINE_SIZE_RULES[stl.MULTILINE_FIELD_MAP[fname]]
                widget.text_fontsize = stl.fit_multiline_font(val, rect.width, rect.height, min_pt=ml_min, max_pt=ml_max)
                stl.update_widget_preserve_q(doc, widget)
                continue
            size_key = offset_key = None
            is_notes_col = False
            if fname == "Demographics 1":
                size_key = offset_key = "Demographics 1"
            elif fname in ("Demographics 2", "Demographics 3", "Demographics 4", "Demographics 5"):
                size_key = offset_key = "Demographics 2-5"
            elif fname in ("HP1", "HP2", "HP"):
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
                    is_notes_col, size_key, offset_key = True, "Attack Notes", "Attack Notes 1Line"
            elif fname.startswith("Spell Table "):
                num = int("".join(c for c in fname if c.isdigit()) or 0)
                if 1 <= num <= 150:
                    if num % 5 in (1, 2, 3, 4):
                        widget.field_flags &= ~pymupdf.PDF_TX_FIELD_IS_MULTILINE
                        is_multiline = False
                        size_key = offset_key = "Spell Table"
                    elif num % 5 == 0:
                        is_notes_col, size_key, offset_key = True, "Spell Table Notes", "Spell Table Notes 1Line"
            if size_key is None:
                continue
            min_pt, max_pt = stl.FIELD_SIZE_RULES[size_key]
            if is_notes_col:
                fits_one_line = ("\n" not in val) and ("\r" not in val) and (pymupdf.get_text_length(val, fontname="helv", fontsize=min_pt) <= avail_w)
                if fits_one_line:
                    widget.field_flags &= ~pymupdf.PDF_TX_FIELD_IS_MULTILINE
                    size = stl.fit_single_line_font(val, avail_w, min_pt, max_pt)
                    line_y = stl.find_printed_line_y(pix, scale, rect)
                    offset, height_pad = stl.FIELD_OFFSETS[offset_key]
                    new_y1 = line_y + offset
                    widget.rect = pymupdf.Rect(rect.x0, new_y1 - (size + height_pad), rect.x1, new_y1)
                    widget.text_fontsize = size
                else:
                    widget.field_flags |= pymupdf.PDF_TX_FIELD_IS_MULTILINE
                    ml_min, ml_max = stl.FIELD_SIZE_RULES["Notes 2Line"]
                    ml_offset, ml_pad = stl.FIELD_OFFSETS["Notes 2Line"]
                    new_rect = pymupdf.Rect(rect.x0, rect.y0 + ml_offset, rect.x1, rect.y0 + ml_offset + rect.height + ml_pad)
                    widget.rect = new_rect
                    widget.text_fontsize = stl.fit_multiline_font(val, new_rect.width, new_rect.height, min_pt=ml_min, max_pt=ml_max)
                stl.update_widget_preserve_q(doc, widget)
            elif not is_multiline:
                size = stl.fit_single_line_font(val, avail_w, min_pt, max_pt)
                line_y = stl.find_printed_line_y(pix, scale, rect)
                offset, height_pad = stl.FIELD_OFFSETS[offset_key]
                new_y1 = line_y + offset
                widget.rect = pymupdf.Rect(rect.x0, new_y1 - (size + height_pad), rect.x1, new_y1)
                widget.text_fontsize = size
                stl.update_widget_preserve_q(doc, widget)
        if "Class1" in class_widgets and "Class2" in class_widgets:
            cf_min, cf_max = stl.MULTILINE_SIZE_RULES["Class Features"]
            stl.flow_class_columns(doc, class_widgets["Class1"], class_widgets["Class2"], cf_min, cf_max)
def render_persona_pdf(state, db: PersonaDatabase, out_pdf=None):
    import json as _json
    tpl = find_latest_template()
    doc = pymupdf.open(tpl)
    fields, checked_boxes = compute_sheet_fields(state, db)
    for page in doc:
        for w in page.widgets():
            fname = (w.field_name or "").split(".", 1)[-1].strip()
            if w.field_type == pymupdf.PDF_WIDGET_TYPE_TEXT and fname in fields:
                w.field_value = str(fields[fname])
                w.update()
            elif w.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX:
                w.field_value = (fname in checked_boxes)
                w.update()
    apply_snap_to_doc(doc)
    try:
        meta = dict(doc.metadata or {})
        meta["keywords"] = "PERSONA_STATE:" + _json.dumps(state, separators=(",", ":"))
        doc.set_metadata(meta)
    except Exception:
        pass
    if out_pdf:
        os.makedirs(os.path.dirname(os.path.abspath(out_pdf)), exist_ok=True)
        try: doc.bake()
        except Exception: pass
        doc.save(out_pdf)
    return doc
