import csv
import os
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(SCRIPT_DIR)
SNAP_PATH = os.path.join(SCRIPT_DIR, "snap_to_line.py")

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
        raise FileNotFoundError(f"Could not find any {prefix}*.csv files in Tools or Sheet builder folders.")
    matches.sort(key=lambda item: item[0], reverse=True)
    return matches[0][1]

CSV_PATH = find_latest_csv("2024_Template_v")
print(f"Using latest layout CSV: {CSV_PATH}")

if not os.path.isfile(SNAP_PATH):
    print(f"Error: Could not find {SNAP_PATH}")
    raise SystemExit

with open(CSV_PATH, mode="r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    rows = [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k is not None} for r in reader]

centered_badges = set()
autosize_names = []

for row in rows:
    if row.get("type", "").lower() != "text":
        continue
    fname = row.get("field_name", "")
    align = row.get("align", "").lower()
    try:
        fs = float(row.get("font_size") or 0.0)
    except ValueError:
        fs = 0.0

    # Keep HP1/HP2 under single-line rules rather than static centered badges
    if fname in ("HP1", "HP2"):
        if fname not in autosize_names:
            autosize_names.append(fname)
    elif fs >= 14.0 and align == "center":
        centered_badges.add(fname)
    elif fs == 0.0:
        if fname.startswith("Magic Item Attunement "):
            if "Magic Item Attunement " not in autosize_names:
                autosize_names.append("Magic Item Attunement ")
        elif fname.startswith("Attack"):
            if "Attack" not in autosize_names:
                autosize_names.append("Attack")
        elif fname.startswith("Spell Table "):
            if "Spell Table " not in autosize_names:
                autosize_names.append("Spell Table ")
        elif fname not in autosize_names:
            autosize_names.append(fname)

with open(SNAP_PATH, mode="r", encoding="utf-8") as f:
    snap_code = f.read()

badge_lines = ["CENTERED_BADGE_FIELDS = {"]
sorted_badges = sorted(centered_badges)
for i in range(0, len(sorted_badges), 5):
    chunk = ", ".join(f'"{b}"' for b in sorted_badges[i:i+5])
    badge_lines.append(f"    {chunk},")
badge_lines.append("}")
new_badge_block = "\n".join(badge_lines)

prefix_lines = ["ALWAYS_AUTOSIZE_PREFIXES = ("]
for name in autosize_names:
    prefix_lines.append(f'    "{name}",')
prefix_lines.append(")")
new_prefix_block = "\n".join(prefix_lines)

snap_code, c1 = re.subn(
    r"CENTERED_BADGE_FIELDS\s*=\s*\{.*?\}",
    new_badge_block,
    snap_code,
    flags=re.DOTALL,
)
snap_code, c2 = re.subn(
    r"ALWAYS_AUTOSIZE_PREFIXES\s*=\s*\(.*?\)",
    new_prefix_block,
    snap_code,
    flags=re.DOTALL,
)

if c1 == 0 or c2 == 0:
    print("Error: Could not locate CENTERED_BADGE_FIELDS or ALWAYS_AUTOSIZE_PREFIXES in snap_to_line.py.")
    raise SystemExit

with open(SNAP_PATH, mode="w", encoding="utf-8") as f:
    f.write(snap_code)

print(f"Synced {len(centered_badges)} centered badges and {len(autosize_names)} autosize rules from {os.path.basename(CSV_PATH)} into snap_to_line.py!")
