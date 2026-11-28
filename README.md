# Persona Sanctum

A desktop character sheet builder for the **2024 Dungeons & Dragons ruleset**, built with Python, Tkinter, and PyMuPDF. Persona Sanctum guides you through building a character across seven structured tabs, condenses verbose rules text to fit cleanly onto a fillable PDF character sheet, and keeps its reference dataset synchronized automatically.

---

## Features

* **7-Tab Guided Builder:**
  1. **Identity, Species, Background & Class:** Select Level (1-20), Species & Lineages, 2024 Backgrounds (or 2024 DMG Custom Backgrounds with `+2/+1` or `+1/+1/+1` ability increases), Class, Subclass, and level-ordered dynamic class choices.
  2. **Stats & Skills:** Supports **Direct Entry**, **Point Buy (27)**, **Standard Array**, and **4d6 Drop Lowest** rolling with automatic final score + modifier calculation, Hit Dice HP rolling/averaging, and class-locked saving throws.
  3. **Feats:** Categorized by **Origin**, **General**, **Fighting Style**, and **Epic Boon** tiers with interactive sub-choices (Ability Score Increases, *Magic Initiate* spell lists, *Skilled*, *Resilient*, *Fey/Shadow Touched*, etc.).
  4. **Equipment & Attunement:** Starting equipment toggles, automatic GP wallet tracking, proficiency-aware Armor & Weapon filtering, magical item toggles, and 3-slot attunement tracking.
  5. **Spells:** Auto-populates species, feat, class, and subclass spells alongside a class- and spell-level-filtered spellbook.
  6. **Bio & Persona:** Character appearance, backstory, alignment, and 2024 language selectors.
  7. **Live Sheet Preview & PDF Export:** Renders a high-DPI preview directly inside the app (or in a pop-out window) and exports a crisp, line-snapped fillable PDF into `Personas/`.
* **Three Text Condensation Modes:** Switch on the fly between **Full Text**, **Condensed**, and **Max Shorthand** so high-level class features fit cleanly on the sheet without overflow.
* **Automatic Reference Data Sync:** Quietly checks the configured upstream GitHub repository on startup, downloads and condenses new JSON data into a persistent `user_data/` folder only when a new commit is detected, and includes a manual **Update Reference Data** button for custom URLs, `.zip` archives, or local folders.

---

## Installation & Setup

### Option A: Windows Portable Release (Recommended for Users)
1. Download the latest **`Persona_Sanctum.zip`** from the Releases page and extract it anywhere on your PC.
2. Double-click **`Launch Persona Sanctum.bat`** (or run `App\Persona_Sanctum.exe`).
3. *(Optional)* Run **`Create Desktop Shortcut.bat`** to add desktop shortcuts for **Persona Sanctum** and **Import Character**.

### Option B: Run from Source (Python 3.10+)
1. Clone this repository:
   ```bash
   git clone https://github.com/myThracer/Persona_Sanctum.git
   cd Persona_Sanctum
   ```
2. Install the required dependency:
   ```bash
   pip install pymupdf
   ```
3. Launch the application:
   ```bash
   python sheet_builder_gui.py
   ```

---

## Reference Data & Auto-Update

Persona Sanctum does not bundle copyrighted rulebook datasets in this repository. Instead, it builds its local database from standard JSON reference files:

* **Automatic Startup Sync:** On launch, Persona Sanctum checks the configured GitHub repository (`data_source.json`) in the background. When an update is available, it downloads the archive, runs `shorthand_engine/condensor.py` to generate condensed CSV tables, saves them persistently in `user_data/`, and displays **`Data: Up to date`** in the top bar.
* **Manual Update:** Click **Update Reference Data** in the top bar at any time to enter a custom GitHub URL, point to a local `.zip` archive, or select a local reference data folder (`class/`, `spells/`, `feats.json`).
* **Disable Auto-Update:** To disable startup checks, open `data_source.json` in the application directory and set `"auto_update": false`.

---

## License & Legal Notice

* **Source Code:** Licensed under the [MIT License](LICENSE). You are free to use, modify, and distribute the Persona Sanctum code in accordance with the license terms.
* **D&D / Wizards of the Coast Content:** Persona Sanctum is unofficial Fan Content permitted under the [Wizards of the Coast Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy). Not approved or endorsed by Wizards. Portions of the materials used are property of Wizards of the Coast. (c) Wizards of the Coast LLC.
* **Third-Party Reference Data:** Persona Sanctum does not claim ownership over external JSON datasets imported via the Reference Data updater; users are responsible for ensuring they have rights to any external data sources they connect.
