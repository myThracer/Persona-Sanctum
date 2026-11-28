import argparse
import csv
import json
import math
import os
import re
from pathlib import Path
from typing import Any

# ==============================================================================
# RELATIVE PATHS & CONFIGURATION
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent

DEFAULT_DATA_DIR = BASE_DIR / "reference_data" / "data"
DEFAULT_CSV_PATH = BASE_DIR / "registry" / "shorthand_registry.csv"
DEFAULT_OUTPUT_DIR = BASE_DIR / "output"

MODERN_2024_SOURCES = {"XPHB", "XDMG", "XMM", "FRAiF", "FRHoF", "EFA", "ABH", "LFL"}

# Character capacities at 7.5 pt Helvetica derived from sheet geometry
CHARS_PER_LINE = {
    "class_column": 48,   # Class1 / Class2 (188.4 pt wide)
    "card_box": 45,       # Species / Feats (177.8 pt wide)
    "equipment_line": 47, # Equipment (184.1 pt wide, 1-line target)
    "spell_notes": 22,    # Spell Table Notes (87.1 pt wide x 2 lines = 44 chars)
    "attack_notes": 32,   # Attack Notes (125.2 pt wide x 2 lines = 64 chars)
}

SCHOOL_MAP = {
    "A": "Abjuration",
    "C": "Conjuration",
    "D": "Divination",
    "E": "Enchantment",
    "V": "Evocation",
    "I": "Illusion",
    "N": "Necromancy",
    "T": "Transmutation",
}

ORDINAL_MAP = {
    0: "Cantrip",
    1: "1st",
    2: "2nd",
    3: "3rd",
    4: "4th",
    5: "5th",
    6: "6th",
    7: "7th",
    8: "8th",
    9: "9th",
}

WEAPON_PROP_MAP = {
    "A": "Ammunition",
    "F": "Finesse",
    "H": "Heavy",
    "L": "Light",
    "LD": "Loading",
    "R": "Reach",
    "T": "Thrown",
    "2H": "Two-Handed",
    "V": "Versatile",
}

DMG_TYPE_WORD = {
    "B": "bludgeoning",
    "P": "piercing",
    "S": "slashing",
    "A": "acid",
    "C": "cold",
    "F": "fire",
    "O": "force",
    "L": "lightning",
    "N": "necrotic",
    "I": "poison",
    "Y": "psychic",
    "R": "radiant",
    "T": "thunder",
}

WINANSI_FALLBACKS = {
    "\u2014": "-",    # em dash
    "\u2013": "-",    # en dash
    "\u2018": "'",    # left single quote
    "\u2019": "'",    # right single quote
    "\u201c": '"',    # left double quote
    "\u201d": '"',    # right double quote
    "\u2026": "...",  # ellipsis
    "\u2264": "<=",   # less than or equal
    "\u2265": ">=",   # greater than or equal
    "\u2220": "Con",  # angle symbol
    "\u2153": "1/3",  # one-third
    "\u2154": "2/3",  # two-thirds
}
# ==============================================================================
# 5ETOOLS TAG CLEANER & ENTRY FLATTENER
# ==============================================================================
def clean_5etools_tags(text: str) -> str:
    """Strips 5etools {@tag ...} syntax into readable rules text."""
    if not text:
        return ""

    text = re.sub(r"\{@[a-zA-Z]+\s+([^|}]+)\|[^|}]+\|([^}]+)\}", r"\2", text)
    text = re.sub(r"\{@[a-zA-Z]+\s+([^|}]+)\|[^}]*\}", r"\1", text)

    def _simple_tag(match: re.Match) -> str:
        tag = match.group(1).lower()
        val = match.group(2).strip()
        if tag == "dc":
            return f"DC {val}"
        if tag == "hit":
            return f"+{val}" if not val.startswith(("+", "-")) else val
        if tag == "h":
            return "Hit: "
        if tag == "m":
            return "Miss: "
        if tag in ("atk", "atkr"):
            return "Melee/Ranged Attack:"
        if tag == "actsave":
            stat_names = {
                "str": "Strength",
                "dex": "Dexterity",
                "con": "Constitution",
                "int": "Intelligence",
                "wis": "Wisdom",
                "cha": "Charisma",
            }
            return f"{stat_names.get(val.lower(), val.title())} saving throw"
        if tag == "actsavefail":
            return "Failure:"
        if tag == "actsavesuccess":
            return "Success:"
        if tag == "actsavesuccessorhalf":
            return "Success: half damage"
        return val

    text = re.sub(r"\{@([a-zA-Z]+)\s*([^}]*)\}", _simple_tag, text)
    return text


def flatten_entries(entries: Any) -> str:
    """Recursively converts 5etools nested entry arrays/dicts into clean text."""
    if entries is None:
        return ""
    if isinstance(entries, str):
        return clean_5etools_tags(entries)
    if isinstance(entries, list):
        parts = [flatten_entries(item) for item in entries]
        return "\n".join(p for p in parts if p)
    if isinstance(entries, dict):
        etype = entries.get("type", "")
        name = clean_5etools_tags(entries.get("name", ""))
        if etype == "entries":
            body = flatten_entries(entries.get("entries", []))
            return f"{name}: {body}" if name else body
        if etype == "list":
            items = [f"- {flatten_entries(i)}" for i in entries.get("items", [])]
            return "\n".join(items)
        if etype == "item":
            body = flatten_entries(entries.get("entry") or entries.get("entries", []))
            return f"{name}: {body}" if name else body
        if etype == "table":
            caption = clean_5etools_tags(entries.get("caption", "Table"))
            rows = []
            for row in entries.get("rows", []):
                if isinstance(row, list):
                    rows.append(" | ".join(flatten_entries(c) for c in row))
            return f"[{caption}]\n" + "\n".join(rows)
        if "entries" in entries:
            return flatten_entries(entries["entries"])
        if "entry" in entries:
            return flatten_entries(entries["entry"])
    return ""


def estimate_lines(text: str, chars_per_line: int) -> int:
    if not text:
        return 0
    total = 0
    for line in text.splitlines():
        total += max(1, math.ceil(len(line) / chars_per_line))
    return total
# ==============================================================================
# REGISTRY LOADER & CONDENSATION ENGINE
# ==============================================================================
class ShorthandEngine:
    def __init__(self, registry_path: Path):
        self.rules: list[tuple[re.Pattern, str]] = []
        self.damage_codes: dict[str, str] = {}
        self.attune_code: str = "ATT"
        self._load_registry(registry_path)

    def _load_registry(self, registry_path: Path) -> None:
        if not registry_path.exists():
            raise FileNotFoundError(f"Shorthand registry not found at: {registry_path}")

        raw_pairs: list[tuple[str, str]] = []
        with open(registry_path, mode="r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                category = (row.get("Category") or "").strip()
                full_term = (row.get("Full Term") or "").strip()
                preferred = (row.get("Preferred") or "").strip()

                if preferred.startswith("'") and len(preferred) > 1:
                    preferred = preferred[1:]

                if not full_term or not preferred:
                    continue

                if "attun" in full_term.lower():
                    self.attune_code = preferred

                variants = [v.strip() for v in full_term.split("/") if v.strip()]
                for variant in variants:
                    raw_pairs.append((variant, preferred))
                    if "damage" in category.lower():
                        self.damage_codes[variant.lower()] = preferred

        raw_pairs.sort(key=lambda pair: len(pair[0]), reverse=True)

        for term, repl in raw_pairs:
            escaped = re.escape(term)
            escaped = escaped.replace(r"\ ", r"[\s-]+")
            pattern = re.compile(rf"(?<!\w){escaped}(?!\w)", re.IGNORECASE)
            self.rules.append((pattern, repl))

    def condense(self, text: str) -> str:
        if not text:
            return ""

        out = text

        out = re.sub(r"\bboth\s+([^,.;:]+?)\s+and\s+", r"\1 & ", out, flags=re.IGNORECASE)
        out = re.sub(r"\b(\d+)[- ]foot[- ]radius\b", r"\1'", out, flags=re.IGNORECASE)
        out = re.sub(r"\b(\d+)[- ](?:feet|foot)\b", r"\1'", out, flags=re.IGNORECASE)
        out = re.sub(r"(\d+')\s+by\s+(\d+')", r"\1 × \2", out, flags=re.IGNORECASE)
        out = re.sub(r"\btwice\b", "2×", out, flags=re.IGNORECASE)
        out = re.sub(r"\bthree times\b", "3×", out, flags=re.IGNORECASE)
        out = re.sub(r"\b(\d+)\s+percent\b", r"\1%", out, flags=re.IGNORECASE)

        for dmg_word, code in sorted(self.damage_codes.items(), key=lambda x: len(x[0]), reverse=True):
            out = re.sub(
                rf"\b{re.escape(dmg_word)}\s+damage\b",
                f"({code})",
                out,
                flags=re.IGNORECASE,
            )

        for pattern, repl in self.rules:
            out = pattern.sub(repl, out)

        out = re.sub(r"\bno\s*>\s*", "<= ", out, flags=re.IGNORECASE)
        out = re.sub(r"\bno\s*<\s*", ">= ", out, flags=re.IGNORECASE)
        out = re.sub(r"\b(\d+)\s+1([A-Za-z]+)\b", r"\1\2", out)
        out = re.sub(r"\b1\s+A\b", "1A", out)
        out = re.sub(r"\byour\s+1\s+turn\b", "your turn", out, flags=re.IGNORECASE)
        out = re.sub(r"(/Dawn|/Dusk|/Midnight|/Noon)\s+at\s+(?:dawn|dusk|midnight|noon)\b", r"\1", out, flags=re.IGNORECASE)
        out = re.sub(
            r"\(([A-Z]{2,5})\)\s*(?:Fail:|on a failed save[,.]?)\s*(?:or\s+)?(÷D|÷\s*dmg)\s*(?:Success:|on a successful (?:one|save))([.,]?)",
            r"(\1) \2 Success\3",
            out,
            flags=re.IGNORECASE,
        )
        out = re.sub(r"Using a Higher-(?:Level|lvl) (?:Spell )?Slot[.:]?", "Upcast:", out, flags=re.IGNORECASE)
        out = re.sub(
            r"(Upcast:)\s*(?:The\s+)?(?:base\s+)?(?:DMG|damage|healing)\s+increases\s+by\s+([^\s.,]+)\s+for\s+each\s+(?:Spell\s+)?(?:Slot\s+)?(?:lvl|level)\s+above\s+\d+(?:st|nd|rd|th)?\.?",
            r"\1 +\2 /lvl.",
            out,
            flags=re.IGNORECASE,
        )
        out = re.sub(r"(/lvl)\s*>\s*\d+(?:st|nd|rd|th)", r"\1", out, flags=re.IGNORECASE)
        out = re.sub(r"\b(\d+')\s+°\b", r"\1°", out)

        out = re.sub(r"[ \t]{2,}", " ", out)
        out = re.sub(r"\s+([,.;:)])", r"\1", out)
        for bad_char, safe_char in WINANSI_FALLBACKS.items():
            out = out.replace(bad_char, safe_char)

        return out.strip()

    def max_condense(self, text: str, keep_bullets: bool = False) -> str:
        """Aggressive mechanical compression for tight PDF columns & 2-line rows."""
        out = self.condense(text)
        if not out:
            return ""

        filler_patterns = [
            r"\b(?:a|an|the)\b",
            r"\byou can\b",
            r"\bin order to\b",
            r"\bwhen you do so,?\b",
            r"\bthat you can see\b",
            r"\bcentered on that point\b",
            r"\bto a point you choose w/in range\b",
            r"\bflashes from you\b",
            r"\bwith a low roar\b",
            r"\binto a fiery explosion\b",
            r"\ba bright streak\b",
            r"\byou gain the following benefits[.:]?",
            r"\bwhile you are\b",
        ]
        for pat in filler_patterns:   
            out = re.sub(pat, " ", out, flags=re.IGNORECASE)

        out = re.sub(r"\bwhen you hit (?:a )?@C with\b", "On hit w/", out, flags=re.IGNORECASE)
        out = re.sub(r"\bwhen you hit\b", "On hit:", out, flags=re.IGNORECASE)
        out = re.sub(r"\bat the start of (?:each of )?(?:its|your) turn(?:s)?\b", "SoT:", out, flags=re.IGNORECASE)
        out = re.sub(r"\bat the end of (?:each of )?(?:its|your) turn(?:s)?\b", "EoT:", out, flags=re.IGNORECASE)
        out = re.sub(r"\buntil the start of your next turn\b", "till SoYNT", out, flags=re.IGNORECASE)
        out = re.sub(r"\buntil the end of your next turn\b", "till EoYNT", out, flags=re.IGNORECASE)
        out = re.sub(r"\bwhenever you finish a\b", "On", out, flags=re.IGNORECASE)
        out = re.sub(r"\bwhen you finish a\b", "On", out, flags=re.IGNORECASE)
        out = re.sub(r"\byou regain all expended uses\b", "regain all", out, flags=re.IGNORECASE)
        out = re.sub(r"\bregains all expended uses\b", "regain all", out, flags=re.IGNORECASE)
        out = re.sub(r"\bequal to\b", "=", out, flags=re.IGNORECASE)
        out = re.sub(r"\bplus\b", "+", out, flags=re.IGNORECASE)
        out = re.sub(r"\bminus\b", "-", out, flags=re.IGNORECASE)

        if keep_bullets:
            lines = [re.sub(r"\s+", " ", ln).strip() for ln in out.splitlines() if ln.strip()]
            out = "\n".join(lines)
        else:
           lines = [re.sub(r"\s+", " ", ln.lstrip("-• ")).strip() for ln in out.splitlines() if ln.strip()]
           out = "; ".join(lines)

        out = re.sub(r"\s+([,.;:)])", r"\1", out)
        out = re.sub(r";\s*;", ";", out)
        out = re.sub(r"\.\s*;", ";", out)
        out = re.sub(r"[ \t]{2,}", " ", out)
        return out.strip()


def is_2024_entry(entry: dict, allowed_sources: set[str] | None, all_editions: bool) -> bool:
    source = (entry.get("source") or "").upper()
    if allowed_sources is not None:
        return source in allowed_sources
    if all_editions:
        return True
    edition = (entry.get("edition") or "").lower()
    return edition == "modern" or source in MODERN_2024_SOURCES


def build_spell_2line(spell: dict, body_raw: str, engine: ShorthandEngine, dur_str: str) -> str:
    """Builds a strict <=44-char telegraphic formula for 2-line Spell Table Notes @ 7.5pt."""
    parts: list[str] = []

    # 1. Area / Target prefix (e.g., 20'°, 15'Con, 3@)
    area_match = re.search(r"\b(\d+)[- ]foot[- ](sphere|cone|cube|line|cylinder|emanation|radius)\b", body_raw, re.I)
    if area_match:
        sz = area_match.group(1)
        shape = area_match.group(2).lower()
        shape_tok = {"sphere": "°", "radius": "°", "cone": "Con", "cube": "Cub", "line": "Ln", "cylinder": "Cyl", "emanation": "~"}.get(shape, "")
        parts.append(f"{sz}'{shape_tok}")
    else:
        tgt_match = re.search(r"\b(?:up to\s+)?(three|two|four|five|\d+)\s+creatures?\b", body_raw, re.I)
        if tgt_match:
            num_map = {"two": "2", "three": "3", "four": "4", "five": "5"}
            n = num_map.get(tgt_match.group(1).lower(), tgt_match.group(1))
            parts.append(f"{n}@")

    # 2. Save or Spell Attack
    saves = spell.get("savingThrow", [])
    atks = spell.get("spellAttack", [])
    if saves:
        parts.append("/".join(s[:3].upper() for s in saves))

    prefix = " ".join(parts)

    # 3. Core mechanical payload (HP/Temp HP, Damage, AC/Bonus, Conditions)
    payload_bits: list[str] = []

    hp_inc = re.search(r"hit point maximum(?: and current hit points)? increase(?:s)? by (\d+|\d+d\d+)", body_raw, re.I)
    temp_hp = re.search(r"(\d+d\d+(?:\s*\+\s*\w+)?|\d+)\s+temporary hit points", body_raw, re.I)
    heal_hp = re.search(r"regains?\s+(\d+d\d+(?:\s*\+\s*your spellcasting ability modifier)?|\d+)\s+hit points", body_raw, re.I)

    if hp_inc:
        payload_bits.append(f"+{hp_inc.group(1)} Max&Cur HP")
    elif temp_hp:
        val = re.sub(r"your spellcasting ability modifier", "MOD", temp_hp.group(1), flags=re.I)
        payload_bits.append(f"+{val} TempHP")
    elif heal_hp:
        val = re.sub(r"your spellcasting ability modifier", "MOD", heal_hp.group(1), flags=re.I)
        payload_bits.append(f"+{val} HP")

    dmg_match = re.search(r"\b(\d+d\d+(?:\s*\+\s*\d+)?)\s+([a-z]+)\s+damage\b", body_raw, re.I)
    if dmg_match:
        dice = dmg_match.group(1).replace(" ", "")
        dcode = engine.damage_codes.get(dmg_match.group(2).lower(), dmg_match.group(2)[:4].upper())
        half = " ÷D" if re.search(r"half as much damage|half damage", body_raw, re.I) else ""
        payload_bits.append(f"{dice}({dcode}){half}")

    conds = spell.get("conditionInflict", [])
    if conds and not payload_bits:
        payload_bits.append("/".join(c.title() for c in conds))

    if not payload_bits:
        fallback = engine.max_condense(body_raw, keep_bullets=False)
        fallback = re.sub(r"Upcast:.*$", "", fallback).strip("; ")
        payload_bits.append(fallback)

    # 4. Compact Upcast tag (e.g., "+5/lvl" or "+1d6/lvl")
    upcast_str = ""
    if spell.get("entriesHigherLevel"):
        hl_text = flatten_entries(spell["entriesHigherLevel"])
        up_m = re.search(r"increase(?:s)? by (\d+d\d+|\d+)", hl_text, re.I)
        if up_m:
            unit_tag = "/tier" if spell.get("level", 0) == 0 else "/lvl"
            upcast_str = f"; +{up_m.group(1)}{unit_tag}"

    core = f"{prefix}: {' '.join(payload_bits)}" if prefix else " ".join(payload_bits)
    if dur_str and dur_str not in ("Inst", "Instantaneous") and len(core) + len(dur_str) + 3 <= 44:
        core = f"{core} ({dur_str.replace('Conc, ', 'C:')})"
    if upcast_str and len(core) + len(upcast_str) <= 44:
        core = f"{core}{upcast_str}"

    if len(core) > 44:
        core = core[:41].rstrip(" ,;:") + "..."
    return core


def parse_spell_row(spell: dict, engine: ShorthandEngine) -> dict[str, str]:
    lvl = spell.get("level", 0)
    lvl_str = ORDINAL_MAP.get(lvl, f"{lvl}th")
    school = SCHOOL_MAP.get(spell.get("school", ""), spell.get("school", ""))

    times = spell.get("time", [])
    time_parts = []
    for t in times:
        num = t.get("number", 1)
        unit = t.get("unit", "")
        cond = clean_5etools_tags(t.get("condition", ""))
        part = f"{num} {unit}" + (f" ({cond})" if cond else "")
        time_parts.append(part)
    time_str = engine.condense(", ".join(time_parts))

    rng = spell.get("range", {})
    dist = rng.get("distance", {})
    rtype = dist.get("type", rng.get("type", ""))
    amt = dist.get("amount", "")
    rng_str = engine.condense(f"{amt} {rtype}".strip())

    comp = spell.get("components", {})
    durs = spell.get("duration", [])
    is_conc = "Yes" if any(d.get("concentration") for d in durs) else ""
    is_ritual = "Yes" if spell.get("meta", {}).get("ritual") else ""
    has_mat = "Yes" if comp.get("m") else ""

    dur_parts = []
    for d in durs:
        dtype = d.get("type", "")
        conc = "Conc, " if d.get("concentration") else ""
        if dtype == "instant":
            dur_parts.append("Instantaneous")
        elif dtype == "timed":
            dur_obj = d.get("duration", {})
            dur_parts.append(f"{conc}{dur_obj.get('amount', '')} {dur_obj.get('type', '')}".strip())
        else:
            dur_parts.append(f"{conc}{dtype}".strip())
    dur_str = engine.condense(", ".join(dur_parts))

    c_list = [k.upper() for k in ("v", "s", "m") if comp.get(k)]
    header = f"{lvl_str} {school} | {time_str} | {rng_str} | {','.join(c_list)} | {dur_str}"

    body_raw = flatten_entries(spell.get("entries", []))
    if spell.get("entriesHigherLevel"):
        body_raw += "\n" + flatten_entries(spell["entriesHigherLevel"])

    condensed = engine.condense(body_raw)
    note_2line = build_spell_2line(spell, body_raw, engine, dur_str)
    dmg_col = ""
    if lvl == 0 and spell.get("damageInflict"):
        dmg_types = [engine.damage_codes.get(d.lower(), d.upper()) for d in spell["damageInflict"]]
        dmg_match = re.search(r"\b\d+d\d+\b", body_raw)
        dmg_col = f"{dmg_match.group(0)} ({'/'.join(dmg_types)})" if dmg_match else f"({'/'.join(dmg_types)})"

    return {
        "Level": str(lvl),
        "Name": spell.get("name", ""),
        "Source": spell.get("source", ""),
        "Cast_Time": time_str,
        "Range": rng_str,
        "C": is_conc,
        "R": is_ritual,
        "M": has_mat,
        "Damage_Type": dmg_col,
        "Spell_Notes_2Line": note_2line,
        "Chars_44Max": str(len(note_2line)),
        "Header": header,
        "Condensed": condensed,
        "Original": body_raw,
    }

def synthesize_item_stats(item: dict, engine: ShorthandEngine) -> tuple[str, str, bool]:
    """Builds compact weapon/armor specs from structured JSON fields."""
    is_weapon = bool(item.get("weapon") or item.get("dmg1"))
    is_armor = bool(item.get("armor") or item.get("ac"))
    parts: list[str] = []
    dmg_col = ""

    if is_weapon:
        dmg1 = item.get("dmg1", "")
        dtype_raw = DMG_TYPE_WORD.get((item.get("dmgType") or "").upper(), "")
        if dmg1:
            dmg_col = engine.condense(f"{dmg1} {dtype_raw} damage".strip())
            parts.append(dmg_col)

        props = []
        for p in item.get("property", []):
            p_code = p.split("|")[0].upper() if isinstance(p, str) else ""
            p_label = WEAPON_PROP_MAP.get(p_code, p_code)
            if p_code == "V" and item.get("dmg2"):
                p_label = f"Versatile ({item['dmg2']})"
            elif p_code in ("A", "T") and item.get("range"):
                p_label = f"{p_label} ({item['range']})"
            if p_label:
                props.append(p_label)
        if props:
            parts.append(", ".join(props))

        mastery = item.get("mastery", [])
        if mastery:
            m_names = [m.split("|")[0].title() for m in mastery if isinstance(m, str)]
            parts.append(f"Mastery: {', '.join(m_names)}")

    if is_armor:
        ac = item.get("ac")
        if ac:
            parts.append(f"AC {ac}")
        if item.get("strength"):
            parts.append(f"STR {item['strength']}")
        if item.get("stealth"):
            parts.append("Stealth Disadv")

    return dmg_col, engine.condense("; ".join(parts)), is_weapon
SPELL_FOCUS_BONUS_RE = re.compile(
    r"bonus to (?:your )?spell attack rolls(?: and (?:to )?(?:the )?saving throw DCs)?",
    re.IGNORECASE,
)


def extract_magic_bonuses(item: dict) -> dict[str, str]:
    """Extracts 5etools structured magic bonuses for AC, saves, weapons, spells, and abilities."""
    bonus_ac = str(item.get("bonusAc") or "")
    bonus_save = str(item.get("bonusSavingThrow") or "")
    bonus_wpn = str(item.get("bonusWeapon") or "")
    bonus_spell = str(item.get("bonusSpellAttack") or item.get("bonusSpellSaveDc") or "")

    if not bonus_spell:
        body = flatten_entries(item.get("entries", []))
        m = re.search(r"\+(\d)\s+" + SPELL_FOCUS_BONUS_RE.pattern, body)
        if m:
            bonus_spell = f"+{m.group(1)}"

    ab_mods: list[str] = []
    ab_data = item.get("ability")
    if isinstance(ab_data, dict):
        static_map = ab_data.get("static", {})
        if isinstance(static_map, dict):
            for k, v in static_map.items():
                ab_mods.append(f"{k.upper()}={v}")
        for k, v in ab_data.items():
            if k != "static" and isinstance(v, int):
                ab_mods.append(f"{k.upper()}{'+' if v >= 0 else ''}{v}")

    return {
        "Magic_AC_Bonus": bonus_ac,
        "Magic_Save_Bonus": bonus_save,
        "Magic_Wpn_Bonus": bonus_wpn,
        "Magic_Spell_Bonus": bonus_spell,
        "Ability_Override": "; ".join(ab_mods),
    }

ARMOR_TYPE_CODES = {"LA": "LIGHT", "MA": "MEDIUM", "HA": "HEAVY", "S": "SHIELD"}


def extract_ac_formula(item: dict, kind: str) -> str:
    """Returns a machine-readable AC_Formula token for armor, shields, features, and Mage Armor."""
    name_low = (item.get("name") or "").lower()

    if kind == "item":
        itype = (item.get("type") or "").split("|")[0].upper()
        ac_val = item.get("ac")
        if itype == "S" or "shield" in name_low and ac_val:
            return f"SHIELD+{ac_val or 2}"
        if ac_val:
            if itype == "LA":
                return f"{ac_val}+DEX"
            if itype == "MA":
                return f"{ac_val}+DEX(max2)"
            if itype == "HA":
                return f"{ac_val}"
            return f"{ac_val}+DEX"
        return ""

    body = flatten_entries(item.get("entries", []))
    if kind == "spell":
        if "mage armor" in name_low or re.search(r"base AC becomes 13 \+ (?:its|your) Dexterity modifier", body, re.I):
            return "SPELL_AC:13+DEX"
        return ""

    # Class / Subclass / Species / Feat AC formulas (e.g., Unarmored Defense, Draconic Resilience, Natural Armor)
    m = re.search(
        r"(?:armor class|base AC)\s+(?:equals|becomes|is)\s+(\d+)\s*\+\s*(?:your\s+)?(Dexterity|Constitution|Wisdom|Charisma|Strength|Intelligence)\s+modifier"
        r"(?:\s*\+\s*(?:your\s+)?(Dexterity|Constitution|Wisdom|Charisma|Strength|Intelligence)\s+modifier)?",
        body,
        re.I,
    )
    if m:
        base = m.group(1)
        ab1 = m.group(2)[:3].upper()
        ab2 = f"+{m.group(3)[:3].upper()}" if m.group(3) else ""
        shield_ok = "+SHIELD" if "use a shield" in body.lower() or "wielding a shield" not in body.lower() else ""
        if "not wearing any armor" in body.lower() or "aren't wearing armor" in body.lower() or "unarmored" in name_low:
            return f"UNARMORED:{base}+{ab1}{ab2}{shield_ok}"
        return f"NATURAL:{base}+{ab1}{ab2}"
    return ""

DAMAGE_BOOST_PATTERN = re.compile(
    r"\b(?:extra|additional|bonus)\s+(?:\d+d\d+|damage)|"
    r"\badd your (?:strength|dexterity|constitution|intelligence|wisdom|charisma|proficiency|rage) (?:modifier|bonus) to (?:the )?damage|"
    r"\bmartial arts die\b|\bsneak attack\b|\brage damage\b|\bbattle ready\b|\bimproved divine smite\b|\bradiant strikes\b",
    re.IGNORECASE,
)


def extract_damage_rider(name: str, body_raw: str, engine: ShorthandEngine) -> str:
    """Returns a compact <=32-char attack-note rider tag if a feature boosts damage."""
    if not DAMAGE_BOOST_PATTERN.search(f"{name} {body_raw}"):
        return ""
    dice_m = re.search(r"\b(\d+d\d+)\b", body_raw)
    dtype_m = re.search(r"\b(bludgeoning|piercing|slashing|acid|cold|fire|force|lightning|necrotic|poison|psychic|radiant|thunder)\s+damage\b", body_raw, re.I)
    d_str = f"+{dice_m.group(1)}" if dice_m else "+DMG"
    t_str = f" ({engine.damage_codes.get(dtype_m.group(1).lower(), dtype_m.group(1)[:4].upper())})" if dtype_m else ""
    tag = f"{name}: {d_str}{t_str}"
    return tag[:32].rstrip(" ,;:")


def scan_and_export(
    data_dir: Path,
    registry_path: Path,
    output_dir: Path,
    allowed_sources: set[str] | None = None,
    all_editions: bool = False,
    query: str | None = None,
) -> None:
    engine = ShorthandEngine(registry_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    buckets: dict[str, list[dict[str, str]]] = {
        "spells": [],
        "attacks": [],
        "class_features": [],
        "species_and_feats": [],
        "equipment_1line": [],
        "other": [],
    }

    for root, _, files in os.walk(data_dir):
        for fname in sorted(files):
            if not fname.endswith(".json") or fname.startswith(("foundry-", "fluff-", "index")):
                continue
            fpath = Path(root) / fname
            try:
                with open(fpath, mode="r", encoding="utf-8") as jf:
                    payload = json.load(jf)
            except Exception:
                continue

            if not isinstance(payload, dict):
                continue

            for key, items in payload.items():
                if not isinstance(items, list):
                    continue
                for item in items:
                    if not isinstance(item, dict) or "name" not in item:
                        continue
                    if not is_2024_entry(item, allowed_sources, all_editions):
                        continue

                    name = item.get("name", "")
                    if query and query.lower() not in name.lower():
                        continue

                    source = item.get("source", "")

                    # 1. SPELLS (+ damaging cantrips mirrored to Attacks)
                    if key == "spell":
                        spell_rec = parse_spell_row(item, engine)
                        if not spell_rec["Original"].strip():
                            continue
                        spell_rec["AC_Formula"] = extract_ac_formula(item, "spell")
                        buckets["spells"].append(spell_rec)

                        if item.get("level") == 0 and item.get("damageInflict"):
                            saves = item.get("savingThrow", [])
                            res_code = f"{saves[0][:3].upper()} DC" if saves else "ATK"
                            dmg_types = [engine.damage_codes.get(d.lower(), d.upper()) for d in item["damageInflict"]]
                            dmg_match = re.search(r"\b\d+d\d+\b", spell_rec["Original"])
                            dmg_dice = dmg_match.group(0) if dmg_match else ""
                            dmg_code = f"({'/'.join(dmg_types)})"
                            atk_note = re.sub(r"\b\d+d\d+\s*\([A-Z/]+\)\s*", "", spell_rec["Spell_Notes_2Line"]).strip(": ;,")
                            if len(atk_note) > 64:
                                atk_note = atk_note[:61].rstrip(" ,;:") + "..."
                            buckets["attacks"].append({
                                "Name": name,
                                "Source": source,
                                "Kind": "Cantrip",
                                "Resolution": res_code,
                                "Damage_Dice": dmg_dice,
                                "Damage_Mod": "NONE",
                                "Damage_Type_Code": dmg_code,
                                "Damage_Type": f"{dmg_dice} {dmg_code}".strip(),
                                "Attack_Notes_2Line": atk_note,
                                "Notes_Est_Lines": str(estimate_lines(atk_note, CHARS_PER_LINE["attack_notes"])),
                            })
                        continue

                    # 2. ITEMS & BASE ITEMS (Weapons -> Attacks; All Items -> 1-Line Equipment)
                    if key in ("item", "baseitem"):
                        dmg_col, synth_specs, is_weapon = synthesize_item_stats(item, engine)
                        body_raw = flatten_entries(item.get("entries", []))
                        combined_raw = "; ".join(p for p in (synth_specs, body_raw) if p)
                        if not combined_raw.strip():
                            continue

                        max_effect = engine.max_condense(combined_raw, keep_bullets=False)
                        attune_tag = f" ({engine.attune_code})" if item.get("reqAttune") else ""
                        line_1 = f"{name}{attune_tag}: {max_effect}"

                        if is_weapon:
                            props_raw = [p.split("|")[0].upper() for p in item.get("property", []) if isinstance(p, str)]
                            res_code = "FIN" if "F" in props_raw else ("RNG" if item.get("range") and "T" not in props_raw else "STR")
                            dmg_dice = item.get("dmg1", "")
                            dtype_word = DMG_TYPE_WORD.get((item.get("dmgType") or "").upper(), "")
                            dmg_code = f"({engine.damage_codes.get(dtype_word, dtype_word[:4].upper())})" if dtype_word else ""
                            note_text = re.sub(rf"^{re.escape(dmg_col)}[;,\s]*", "", max_effect).strip()
                            buckets["attacks"].append({
                                "Name": name,
                                "Source": source,
                                "Kind": "Weapon",
                                "Resolution": res_code,
                                "Damage_Dice": dmg_dice,
                                "Damage_Mod": "STAT",
                                "Damage_Type_Code": dmg_code,
                                "Damage_Type": dmg_col,
                                "Attack_Notes_2Line": note_text,
                                "Notes_Est_Lines": str(estimate_lines(note_text, CHARS_PER_LINE["attack_notes"])),
                            })

                        buckets["equipment_1line"].append({
                            "Name": name,
                            "Source": source,
                            "Equipment_1Line": line_1,
                            "Chars_47Max": str(len(line_1)),
                            **extract_magic_bonuses(item),
                            "Condensed": engine.condense(combined_raw),
                            "Original": combined_raw,
                            "AC_Formula": extract_ac_formula(item, "item"),
                        })

                        continue

                    body_raw = flatten_entries(item.get("entries", []))
                    if not body_raw.strip():
                        continue
                    condensed = engine.condense(body_raw)

                    # 3. CLASS & SUBCLASS FEATURES (Max_Column for Class1 + Class2)
                    if key in ("class", "subclass", "classFeature", "subclassFeature"):
                        lvl = item.get("level", "")
                        cls_name = item.get("className") or item.get("subclassShortName") or ""
                        prefix = f"L{lvl} {name}:" if lvl != "" else f"{name}:"
                        max_col = f"{prefix} {engine.max_condense(body_raw, keep_bullets=False)}"
                        buckets["class_features"].append({
                            "Class": cls_name,
                            "Level": str(lvl),
                            "Name": name,
                            "Source": source,
                            "Type": key,
                            "Max_Column": max_col,
                            "Est_Lines_7_5pt": str(estimate_lines(max_col, CHARS_PER_LINE["class_column"])),
                            "Condensed": condensed,
                            "Original": body_raw,
                            "Attack_Note_Rider": extract_damage_rider(name, body_raw, engine),
                            "AC_Formula": extract_ac_formula(item, "feature"),
                        })

                    # 4. SPECIES, BACKGROUNDS, & FEATS (Max_Card for 19-line boxes)
                    elif key in ("feat", "race", "subrace", "background"):
                        max_card = f"{name}: {engine.max_condense(body_raw, keep_bullets=True)}"
                        buckets["species_and_feats"].append({
                            "Name": name,
                            "Source": source,
                            "Type": key,
                            "Max_Card": max_card,
                            "Est_Lines_7_5pt": str(estimate_lines(max_card, CHARS_PER_LINE["card_box"])),
                            "Condensed": condensed,
                            "Original": body_raw,
                            "Attack_Note_Rider": extract_damage_rider(name, body_raw, engine),
                            "AC_Formula": extract_ac_formula(item, "feature"),
                        })

                    # 5. OTHER (Backgrounds, Vehicles, Deities, etc.)
                    body_raw = flatten_entries(item.get("entries", []))
                    if not body_raw.strip():
                        continue
                    buckets["other"].append({
                        "Name": name,
                        "Source": source,
                        "Category": key,
                        "Max_Condensed": engine.max_condense(body_raw, keep_bullets=False),
                        "Condensed": engine.condense(body_raw),
                        "Original": body_raw,
                    })


    if query:
        total_hits = sum(len(v) for v in buckets.values())
        print(f"\nFound {total_hits} matching 2024/5.5e entries for '{query}':\n" + "=" * 60)
        for bname, rows in buckets.items():
            for r in rows[:8]:
                print(f"[{r.get('Source', '')}] {r.get('Name', '')} -> {bname}")
                for k, v in r.items():
                    if k not in ("Name", "Source", "Original") and v:
                        print(f"  {k}: {v}")
                print()
        return

    for bname, rows in buckets.items():
        if not rows:
            continue
        out_file = output_dir / f"2024_{bname}.csv"
        with open(out_file, mode="w", encoding="utf-8-sig", newline="") as out_f:
            writer = csv.DictWriter(out_f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Saved {len(rows):>4} entries -> {out_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Condense 2024/5.5e D&D rules JSON data for character sheet layout groups"
    )
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_DIR, help="Path to reference data folder")
    parser.add_argument("--registry", type=Path, default=DEFAULT_CSV_PATH, help="Path to shorthand registry CSV")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUTPUT_DIR, help="Output folder for condensed CSVs")
    parser.add_argument("--sources", type=str, default=None, help="Comma-separated source codes (e.g., XPHB,XDMG)")
    parser.add_argument("--all-editions", action="store_true", help="Include 2014/classic entries as well")
    parser.add_argument("--query", type=str, default=None, help="Preview a specific spell, weapon, feat, or feature")

    args = parser.parse_args()
    source_filter = (
        {s.strip().upper() for s in args.sources.split(",") if s.strip()}
        if args.sources
        else None
    )

    scan_and_export(
        data_dir=args.data,
        registry_path=args.registry,
        output_dir=args.out,
        allowed_sources=source_filter,
        all_editions=args.all_editions,
        query=args.query,
    )
