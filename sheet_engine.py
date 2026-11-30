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











DEFAULT_2024_SOURCES = {"XPHB","XDMG","XMM","EFA","FRHoF","FRAiF","NF","BGG","PSX","ABH","LFL","RHW","AU","PL","WoW","HBTD","UtHftLH","ScoEE","DrDe","BQGT","HotB","AUD","XMtS"}
ALLOWED_SOURCES = set(DEFAULT_2024_SOURCES)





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
    text = re.sub(r"\{@filter\s*([^|}]*)\|([^|}]+)(?:\|([^}]*))?\}", _fmt_filter, text)
    text = re.sub(r"\{@book\s+(\d+)\|([^|}]+)(?:\|[^}]*)?\}", r"Chapter \1: \2", text)
    text = re.sub(r"\{@[a-zA-Z]+\s*([^|}]+)(?:\|[^}]*)?\}", r"\1", text)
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
            tlines = []
            if entries.get("caption"):
                tlines.append(f"[{strip_5etools(entries['caption'])}]")
            if entries.get("colLabels"):
                tlines.append(" | ".join(strip_5etools(str(c)) for c in entries["colLabels"]))
            for row in entries.get("rows", []):
                tlines.append(" | ".join(strip_5etools(str(c)) for c in row))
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
    ALLOW_2014 = {
        "PHB", "XGE", "TCE", "MPMM", "FTD", "BGG", "BMT",
        "SCAG", "ERLW", "EGW", "GGR", "MOT", "VRGR", "SCC",
        "AAG", "SatO", "DSotDQ", "AI", "WBtW", "LR", "OGA", "AWM"
    }
    ALLOW_2024 = {
        "XPHB", "FRHoF", "EFA", "AU", "DnDBeyondDrops", "ABH", "LFL", "RHW", "WoW"
    }
    b14 = [b for b in b14 if b["id"] in ALLOW_2014]
    b24 = [b for b in b24 if b["id"] in ALLOW_2024]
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
                tname = strip_5etools(k).title()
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





                            "armor_profs": [str(a).lower() for a in (c.get("startingProficiencies") or {}).get("armor", [])],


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
                self.species_meta[(rname.lower(), rsrc.lower())] = {"skills": f_sk, "skill_choices": ch_sk, "tools": f_tl, "tool_choices": ch_tl}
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
            self.species_meta[(disp_base.lower(), ssrc.lower())] = {"skills": f_sk, "skill_choices": ch_sk, "tools": f_tl, "tool_choices": ch_tl}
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


        DMG_NAMES = {"B": "Bludgeoning", "P": "Piercing", "S": "Slashing", "F": "Fire", "C": "Cold", "L": "Lightning", "A": "Acid", "T": "Thunder", "P": "Piercing", "N": "Necrotic", "R": "Radiant", "O": "Force", "Y": "Psychic"}


        self.equipment_items = []


        for fn in ("items-base.json", "items.json"):


            for it in _read_json(_engine_path("reference_data", "data", fn)).get("baseitem" if "base" in fn else "item", []):


                if it.get("source") not in srcs or it.get("name", "").strip().lower() == "psychic blade":


                    continue


                t = str(it.get("type", "")).split("|")[0]


                is_magic = bool(it.get("rarity") and it.get("rarity") not in ("none", "unknown")) or bool(it.get("wondrous"))


                cost_gp = round(float(it.get("value", 0)) / 100.0, 2)


                wt_str = f"{it['weight']} lb." if it.get("weight") else "-"


                stat_lines = []


                if t in ("LA", "MA", "HA", "S"):


                    ac_val = it.get("ac", 10)


                    if t == "LA":


                        ac_str, tag = f"AC {ac_val} + Dex", "[L]"


                    elif t == "MA":


                        ac_str, tag = f"AC {ac_val} + Dex (max 2)", "[M]"


                    elif t == "HA":


                        ac_str, tag = f"AC {ac_val}", "[H]"


                    else:


                        ac_str, tag = f"+{ac_val} AC", "[Shield]"


                    cat = "Armor"


                    stat_lines.append(f"Armor Class: {ac_str} | Cost: {cost_gp:g} gp | Weight: {wt_str}")


                    if it.get("strength"):


                        stat_lines.append(f"Strength Requirement: Str {it['strength']}")


                    if it.get("stealth"):


                        stat_lines.append("Stealth: Disadvantage")


                elif t in ("M", "R") or it.get("weapon"):


                    cat = "Weapons"


                    wc = str(it.get("weaponCategory", "simple")).title()


                    tag = f"[{wc}, Ranged]" if t == "R" else f"[{wc}]"


                    dmg1 = it.get("dmg1", "")


                    dtype = DMG_NAMES.get(str(it.get("dmgType", "")), str(it.get("dmgType", "")))


                    dmg_str = f"{dmg1} {dtype}".strip() or "-"


                    props = []


                    for p in it.get("property", []):


                        pk = str(p).split("|").pop(0)


                        pname = PROP_NAMES.get(pk, pk)


                        if pk == "V" and it.get("dmg2"):


                            pname += f" ({it['dmg2']})"


                        if pk in ("T", "A") and it.get("range"):


                            pname += f" (range {it['range']})"


                        props.append(pname)


                    if it.get("range") and not any("range " in x for x in props):


                        props.append(f"Range {it['range']}")


                    mast = ", ".join(str(m).split("|").pop(0).title() for m in it.get("mastery", []))


                    stat_lines.append(f"Category: {wc} {'Ranged' if t == 'R' else 'Melee'} Weapon | Cost: {cost_gp:g} gp | Weight: {wt_str}")


                    stat_lines.append(f"Damage: {dmg_str}")


                    stat_lines.append(f"Properties: {', '.join(props) if props else 'None'}")


                    if mast:


                        stat_lines.append(f"Weapon Mastery (2024): {mast}")


                elif t == "A":


                    cat, tag = "Ammunition", "[Ammo]"


                    stat_lines.append(f"Ammunition | Cost: {cost_gp:g} gp | Weight: {wt_str}")


                elif it.get("wondrous") or is_magic:


                    cat, tag = "Wondrous Items", f"[{str(it.get('rarity', 'Common')).title()}]"


                else:


                    cat, tag = "Adventuring Gear", "[Gear]"


                    stat_lines.append(f"Adventuring Gear | Cost: {cost_gp:g} gp | Weight: {wt_str}")


                crow, one = self.items_cond.get(it["name"], {}), self.equip_1line.get(it["name"], {})


                body_orig = crow.get("Original") or flatten_entries(it.get("entries", []))


                body_cond = crow.get("Condensed") or body_orig


                head = chr(10).join(stat_lines)


                full_orig = f"{head}{chr(10)*2}{body_orig}".strip() if head and body_orig else (head or body_orig)


                full_cond = f"{head}{chr(10)*2}{body_cond}".strip() if head and body_cond else (head or body_cond)


                self.equipment_items.append({"name": it["name"], "category": cat, "tag": tag, "is_magic": is_magic, "rarity_rank": RARITY_ORDER.get(str(it.get("rarity", "none")).lower(), 1), "cost_gp": cost_gp, "attune": bool(it.get("reqAttune")), "original": full_orig, "condensed": full_cond, "one_line": one.get("Equipment_1Line", it["name"])})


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
                    self._raw_races.append((rn, rc["source"], orig))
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
                if sp.get("source") in srcs:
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

        # Disambiguate duplicate species names across books with [SOURCE]
        from collections import Counter
        _sp_counts = Counter(n.lower() for n, _, _ in self._raw_races)
        _existing_sb = {(r.get("Name","").strip().lower(), r.get("Type","")) for r in self.sb_cond}
        _final_sp = []
        for rn, rs, orig in self._raw_races:
            label = f"{rn} [{rs}]" if (_sp_counts[rn.lower()] > 1 or rs == "WoW") else rn
            if label not in _final_sp:
                _final_sp.append(label)
            if (label.lower(), "race") not in _existing_sb:
                self.sb_cond.append({"Name": label, "Type": "race", "Source": rs, "Original": orig, "Condensed": _condense_hb(orig)})
                _existing_sb.add((label.lower(), "race"))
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





    def _extract_choice_nodes(self, feat_obj, lvl, results, ref_children=None):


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


        data, results = self.class_json_data.get(cls_name, {}), []


        for grp, target in (("class", cls_name), ("subclass", sub_name)):


            for obj in data.get(grp, []):


                if obj.get("name") == target and obj.get("source") in self.srcs:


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


                self._extract_choice_nodes(cf, int(cf.get("level", 1)), results, ref_children)


        if sub_name:


            sc_short = next((sc.get("shortName", sub_name) for sc in data.get("subclass", []) if sc.get("name") == sub_name and sc.get("source") in self.srcs), sub_name)


            for scf in data.get("subclassFeature", []):


                if scf.get("source") in self.srcs and int(scf.get("level", 99)) <= level and scf.get("subclassShortName") in (sc_short, sub_name):


                    self._extract_choice_nodes(scf, int(scf.get("level", 3)), results, ref_children)


        if cls_name == "Artificer" and level >= 2 and not any("Replicate Magic Item" in r["label"] for r in results):
            p2 = ["Alchemy Jug", "Bag of Holding", "Cap of Water Breathing", "Common Magic Item (excl. Potion, Scroll)", "Goggles of Night", "Manifold Tool", "Repeating Shot", "Returning Weapon", "Rope of Climbing", "Sending Stones", "Shield +1", "Wand of Magic Detection", "Wand of Secrets", "Wand of the War Mage +1", "Weapon +1", "Wraps of Unarmed Power, +1"]
            p6 = ["Armor +1", "Boots of Elvenkind", "Boots of the Winding Path", "Cloak of Elvenkind", "Cloak of the Manta Ray", "Dazzling Weapon", "Eyes of Charming", "Eyes of Minute Seeing", "Gloves of Thievery", "Helm of Awareness", "Lantern of Revealing", "Mind Sharpener", "Necklace of Adaptation", "Pipes of Haunting", "Repulsion Shield", "Ring of Swimming", "Ring of Water Walking", "Sentinel Shield", "Spell-Refueling Ring", "Wand of Magic Missiles", "Wand of Web", "Weapon of Warning"]
            p10 = ["Armor of Resistance", "Dagger of Venom", "Elven Chain", "Ring of Feather Falling", "Ring of Jumping", "Ring of Mind Shielding", "Shield, +2", "Uncommon Wondrous Item", "Wand of the War Mage, +2", "Weapon, +2", "Wraps of Unarmed Power, +2"]
            p14 = ["Armor, +2", "Arrow-Catching Shield", "Flame Tongue", "Rare Wondrous Item", "Ring of Free Action", "Ring of Protection", "Ring of the Ram"]
            unlocks = [(2, 4), (6, 1), (10, 1), (14, 1), (18, 1)]
            pool = sorted(p2 + (p6 if level >= 6 else []) + (p10 if level >= 10 else []) + (p14 if level >= 14 else []))
            for ulvl, cnt in unlocks:
                if level >= ulvl:
                    for idx in range(1, cnt + 1):
                        results.append({"level": ulvl, "label": f"[Lvl {ulvl}] Replicate Magic Item Plan (#{idx})", "options": pool})
        seen, ordered = set(), []


        for item in sorted(results, key=lambda x: (x["level"], x["label"])):


            if item["label"] not in seen:


                seen.add(item["label"])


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





    def get_auto_class_features(self, cls_name, sub_name, level):
        excluded = set()
        self.get_dynamic_class_choices(cls_name, sub_name, 20, ref_children=excluded)
        cl, sl = cls_name.strip().lower(), (sub_name or "").strip().lower()
        out = []
        for r in self.class_features:
            if r.get("Class", "").strip().lower() != cl:
                continue
            if int(float(r.get("Level", "99") or 99)) > level:
                continue
            fn = r.get("Name", "").strip()
            fnl = fn.lower()
            if fnl in excluded:
                continue
            if r.get("Type") == "classFeature":
                out.append(r)
            elif sl:
                owner = r.get("Subclass", "").strip().lower() or self.sub_feat_owner.get((cl, fnl), "")
                if owner == sl or sl in fnl:
                    out.append(r)
        return out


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





    ch_low = {c.lower() for c in state.get("class_choices", [])}


    exp_cbs = set(state.get("expertise", []))


    for sk_key, (ab_name, cb_name) in SKILL_DEFS.items():


        tot = mods[ab_name] + (pb if cb_name in profs else 0) + (pb if cb_name in exp_cbs else 0)


        if "thaumaturge" in ch_low and sk_key in ("Skill9", "Skill13"):


            tot += max(1, mods["Wisdom"])


        if "magician" in ch_low and sk_key in ("Skill9", "Skill12"):


            tot += max(1, mods["Wisdom"])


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





    if "soulknife" in cls_blob and lvl >= 3:


        atk_mod = max(mods["Strength"], mods["Dexterity"])


        atk_tot = pb + atk_mod


        dmg_mod = f"+{atk_mod}" if atk_mod >= 0 else str(atk_mod)


        fields["Attacks 1"] = "Psychic Blade"


        fields["Attack Bonus 1"] = f"{'+' if atk_tot >= 0 else ''}{atk_tot}"


        fields["Damage/Type 1"] = f"1d6{dmg_mod} Psychic (Vex)"





    for row_idx, sp_name in enumerate(state.get("spells", [])[:30]):





        sp, b = db.spell_lookup.get(sp_name, {}), row_idx * 5





        fields[f"Spell Table {b+1}"], fields[f"Spell Table {b+2}"], fields[f"Spell Table {b+3}"], fields[f"Spell Table {b+4}"], fields[f"Spell Table {b+5}"] = sp.get("Level", ""), sp_name, sp.get("Cast_Time", ""), sp.get("Range", ""), sp.get("Spell_Notes_2Line", "")





    return fields, profs, slot_vals

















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





    apply_snap_to_doc(doc)


    doc.save(output_path)





    doc.close()





    return output_path

