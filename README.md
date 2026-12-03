# Persona Sanctum — D&D 2024 Character Sheet Builder

## Recent Updates
- **Tab 3 (Class & Background):** Auto-grants **Smith's Tools** at Artificer Level 3+ when not already known.
- **Tab 4 (Abilities, HP & Skills):**
  - Tightened save/skill column spacing to prevent right-edge clipping.
  - Moved **Mage Armor** toggle and HP status onto a dedicated row below vitals.
  - Formatted replicated magic weapons with leading bonuses (e.g., `+1 War Pick`).
- **Tab 5 (Feats):**
  - Anchored **Add Feats** at top-left and moved **Feats List** to bottom-left with inline sub-choice summaries.
  - Added **Confirm Feat Options** button and auto-selected the first active feat on load.
- **Tab 6 (Equipment & Magic Items):**
  - Embedded equipment artwork preview directly inside **Item Description**.
  - Added live search match counter, **Base Item** stat preview merging, and **Evolving Magic Item** tier filtering (`Dormant`/`Awakened`/`Exalted` and `Slumbering`/`Stirring`/`Wakened`/`Ascendant`).
- **Project Rules:** Added Windows PowerShell 5.1 syntax rules (`; if ($?)`) and target-line inspection guidelines.

## Quick Start
```powershell
python sheet_builder_gui.py
```
