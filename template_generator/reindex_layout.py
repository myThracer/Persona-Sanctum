import argparse
import csv
import os
import re
import shutil

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SCRIPT_DIR)


def resolve_project_path(*rel_candidates: str) -> str:
    for base in (SCRIPT_DIR, PARENT_DIR):
        for rel in rel_candidates:
            candidate = os.path.join(base, rel)
            if os.path.exists(candidate):
                return candidate
    return os.path.join(SCRIPT_DIR, rel_candidates)[0]


LAYOUT_DIR = resolve_project_path("layout_csv", os.path.join("template_generator", "layout_csv"), os.path.join("Tools", "layout_csv"))
ADD_FORMULAS_PY = resolve_project_path("add_formulas.py", os.path.join("template_generator", "add_formulas.py"), os.path.join("Tools", "add_formulas.py"))
IMPORT_CHAR_PY = resolve_project_path("import_character.py", os.path.join("template_generator", "import_character.py"), os.path.join("Tools", "import_character.py"))

def find_latest_csv(prefix="2024_Template_v") -> str:
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)\.csv$", re.IGNORECASE)
    matches = []
    for name in os.listdir(LAYOUT_DIR):
        m = pattern.match(name)
        if m:
            matches.append((int(m.group(1)), os.path.join(LAYOUT_DIR, name)))
    if not matches:
        raise FileNotFoundError(f"No {prefix}*.csv found in {LAYOUT_DIR}")
    return max(matches)[1]


def next_csv_version(csv_path: str) -> str:
    folder = os.path.dirname(csv_path)
    stem = os.path.basename(csv_path)[:-4]
    m = re.match(r"^(.*_v)(\d+)$", stem, re.IGNORECASE)
    if not m:
        return os.path.join(folder, f"{stem}_reindexed.csv")
    prefix, ver = m.group(1), int(m.group(2)) + 1
    candidate = os.path.join(folder, f"{prefix}{ver}.csv")
    while os.path.exists(candidate):
        ver += 1
        candidate = os.path.join(folder, f"{prefix}{ver}.csv")
    return candidate


def reindex_all(csv_in: str, inplace: bool = False) -> None:
    with open(csv_in, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    # 1. Spatially pair Skill1..N with closest Proficiency checkbox & owning Modifier
    skill_rows = [r for r in rows if re.fullmatch(r"Skill\d+", r["field_name"])]
    skill_rows.sort(key=lambda r: int(r["field_name"][5:]))

    mod_rows = [r for r in rows if re.fullmatch(r"Modifier\d+", r["field_name"])]
    prof_rows = [r for r in rows if re.fullmatch(r"Proficiency\d+", r["field_name"])]

    unused_profs = list(prof_rows)
    paired_profs = []
    skill_specs = []

    for idx, sk in enumerate(skill_rows, start=1):
        sk_x, sk_y = float(sk["x"]), float(sk["y"])
        sk["field_name"] = f"Skill{idx}"

        col_mods = [
            m for m in mod_rows
            if abs(float(m["x"]) - sk_x) < 40.0 and float(m["y"]) <= sk_y + 5.0
        ]
        if col_mods:
            owner_mod = max(col_mods, key=lambda m: float(m["y"]))["field_name"]
        else:
            owner_mod = min(mod_rows, key=lambda m: abs(float(m["x"]) - sk_x) + abs(float(m["y"]) - sk_y))["field_name"]

        best_p = min(
            unused_profs,
            key=lambda p: abs(float(p["x"]) - sk_x) + abs(float(p["y"]) - sk_y) * 2.0,
        )
        unused_profs.remove(best_p)
        best_p["field_name"] = f"Proficiency{idx}"
        paired_profs.append(best_p)
        skill_specs.append((f"Skill{idx}", owner_mod, f"Proficiency{idx}"))

    for extra_idx, extra_p in enumerate(unused_profs, start=len(skill_rows) + 1):
        extra_p["field_name"] = f"Proficiency{extra_idx}"
        paired_profs.append(extra_p)

    prof_slot_indices = [i for i, r in enumerate(rows) if re.fullmatch(r"Proficiency\d+", r["field_name"])]
    for slot_pos, row_idx in enumerate(prof_slot_indices):
        rows[row_idx] = paired_profs[slot_pos]

    # 2. Sort Spell Table checkboxes (type == "checkbox" & field_name == "Spell Table ###")
    #    row-by-row (top-to-bottom Y, then left-to-right X: C, R, M) and renumber 151..N
    spell_cb_indices = [
        i for i, r in enumerate(rows)
        if r["type"].strip().lower() == "checkbox" and re.fullmatch(r"Spell Table \d+", r["field_name"])
    ]
    if spell_cb_indices:
        spell_cbs = [rows[i] for i in spell_cb_indices]
        # Group rows within a 4pt Y tolerance so slight sub-pixel Y jitter stays on the same row
        spell_cbs.sort(key=lambda r: (round(float(r["y"]) / 4.0), float(r["x"])))
        start_num = min(int(r["field_name"].split()[-1]) for r in spell_cbs)
        for offset, cb_row in enumerate(spell_cbs):
            cb_row["field_name"] = f"Spell Table {start_num + offset}"
        for slot_pos, row_idx in enumerate(spell_cb_indices):
            rows[row_idx] = spell_cbs[slot_pos]

    # 3. Normalize global tab_order 1..N across the entire CSV
    for tab_idx, row in enumerate(rows, start=1):
        row["tab_order"] = str(tab_idx)

    csv_out = csv_in if inplace else next_csv_version(csv_in)
    if inplace:
        shutil.copyfile(csv_in, csv_in + ".bak")

    with open(csv_out, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(
        f"Reindexed {len(rows)} fields ({len(skill_specs)} skill/proficiency pairs, "
        f"{len(spell_cb_indices)} spell checkboxes) -> {os.path.basename(csv_out)}"
    )

    # 4. Sync SKILL_MAP in add_formulas.py and SKILL_DEFS in import_character.py
    for py_path, var_name in ((ADD_FORMULAS_PY, "SKILL_MAP"), (IMPORT_CHAR_PY, "SKILL_DEFS")):
        if not os.path.isfile(py_path):
            continue
        shutil.copyfile(py_path, py_path + ".bak")
        with open(py_path, mode="r", encoding="utf-8") as f:
            src = f.read()
        lines = [f"{var_name} = {{"]
        for sk_name, mod_name, prof_name in skill_specs:
            lines.append(f'    "{sk_name}": ("{mod_name}", "{prof_name}"),')
        lines.append("}")
        new_block = "\n".join(lines)
        pattern = re.compile(rf"^{re.escape(var_name)}\s*=\s*\{{.*?\n\}}", re.MULTILINE | re.DOTALL)
        updated, count = pattern.subn(new_block, src, count=1)
        if count == 1:
            with open(py_path, mode="w", encoding="utf-8") as f:
                f.write(updated)
            print(f"Synced {var_name} -> {os.path.basename(py_path)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Universal layout CSV tab, proficiency & spell checkbox reindexer")
    parser.add_argument("csv_file", nargs="?", default=None, help="Optional specific CSV path (defaults to latest v*.csv)")
    parser.add_argument("--inplace", action="store_true", help="Overwrite input CSV instead of creating v+1")
    args = parser.parse_args()

    target_csv = args.csv_file or find_latest_csv("2024_Template_v")
    reindex_all(target_csv, inplace=args.inplace)
