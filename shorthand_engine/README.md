# dnd-shorthand-engine

A zero-dependency Python condensation engine that converts 2024 D&D (`XPHB`, `XDMG`, `XMM`, etc.) rules JSON into layout-calibrated, WinAnsi-safe shorthand tables tailored for form-fillable PDF character sheets.

## Folder Structure
- `condensor.py` — Main rules scanner, tag flattener, and layout-aware shorthand engine.
- `registry/shorthand_registry.csv` — Master dictionary of mechanical shorthand tokens and damage codes.
- `output/` — Generated 2024 CSV tables (`2024_spells.csv`, `2024_attacks.csv`, `2024_class_features.csv`, `2024_species_and_feats.csv`, `2024_equipment_1line.csv`, `2024_other.csv`).
- `reference_data/` — *(Ignored by git)* Local mirror of 5etools `data/` JSON files.

## Quick Usage
```bash
# Export all 2024/5.5e layout tables to ./output/
python condensor.py

# Filter to specific sourcebooks
python condensor.py --sources XPHB,XDMG

# Preview condensed output for a specific spell, weapon, feat, or feature
python condensor.py --query "Fireball"
```
