import csv
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SCRIPT_DIR)

def find_latest_csv(prefix="2024_Template_v", subfolders=("", "layout_csv", "Template Versions")):
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)\.csv$", re.IGNORECASE)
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
        raise FileNotFoundError(f"Could not find any {prefix}*.csv files.")
    best_ver, best_path = max(matches)
    return best_path

csv_path = find_latest_csv("2024_Template_v")

with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

spell_text = []
for r in rows:
    fn = (r.get("field_name") or "").strip()
    m = re.match(r"^Spell Table (\d+)$", fn)
    if m and 1 <= int(m.group(1)) <= 150:
        spell_text.append(r)

def row_key(r):
    y = float(r["y"])
    if (r.get("multiline") or "").strip().lower() == "yes":
        y += 4.0
    return (round(y / 8.0), float(r["x"]))

spell_text.sort(key=row_key)

for idx, r in enumerate(spell_text, start=1):
    r["field_name"] = f"Spell Table {idx}"

insert_pos = next(
    (i for i, r in enumerate(rows) if re.match(r"^Spell Table (\d+)$", (r.get("field_name") or "").strip()) and 1 <= int(re.match(r"^Spell Table (\d+)$", r["field_name"].strip()).group(1)) <= 150),
    len(rows),
)

before = [r for r in rows[:insert_pos] if r not in spell_text]
after = [r for r in rows[insert_pos:] if r not in spell_text]
final_rows = before + spell_text + after

for idx, r in enumerate(final_rows, start=1):
    r["tab_order"] = str(idx)

with open(csv_path, mode="w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(final_rows)

print(f"Fixed Spell Table 1-150 names & renumbered all {len(final_rows)} tab_order rows in: {csv_path}")
