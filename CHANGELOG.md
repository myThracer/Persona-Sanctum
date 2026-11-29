# Changelog

## [Release 2026-11-29] - 2026-11-29

### Added
- **Druid Wild Shape Builder & Live Stat Blocks:** Added CR-, level-, and subclass-filtered Wild Shape form selectors (`Cat (CR 0)` format without book tags, excluding Ranger Primal Companions) that render full Druid-adjusted stat blocks in the Reference Pane.
- **2024 Moon Druid & Wild Shape Rules:** Automatically computes Circle of the Moon AC (`max(Beast AC, 13 + WIS mod)`), 2024 Wild Shape HP (`Druid HP + Temp HP`, `1x` or `3x` Druid Level), merged mental stats (`INT`, `WIS`, `CHA`), higher-of-Druid/Beast skill bonuses, and Radiant Strikes / Improved Circle Forms / Lunar Form notes.
- **Full 2024 DMG (*XDMG*) Custom Background Builder:** Added Skill Proficiency #1, Skill Proficiency #2 (auto-deduplicated and synced to Tab 3), and Tool Proficiency selectors alongside Origin Feat, `+2 / +1` or `+1 / +1 / +1` Ability Score Increases, and 50 GP budget.
- **Narrative Background Lore Descriptions:** Loaded `fluff-backgrounds.json` so background descriptions display both narrative lore and mechanical traits in the Reference Pane.
- **Aasimar & Tiefling 2024 Rules Support:** Confirmed permanent Tiefling Fiendish Legacy subchoices and per-use 2024 Aasimar Celestial Revelation behavior.

### Changed & Improved
- **Tab 2 Layout & Alignment:** Moved *Class & Subclass Feature Choices* directly below *Class & Subclass* in Column 2, tightened horizontal padding, aligned Species *Ancestry* / *Lineage* dropdowns flush with Column 1 inputs, and nested generated feature subchoices (such as *Bonus Cantrip*) directly underneath the parent feature that created them.
- **Smart Dropdown Filtering:** Automatically removes already-assigned ability scores in *Standard Array* / *4d6 Drop Low* pools and hides non-repeatable already-selected feats across all feat slots while keeping repeatable feats selectable.
- **Performance Optimization:** Added module-level bestiary caching, in-memory thumbnail caching for artwork previews, and 40ms debouncing on Reference Pane refreshes for instant UI responsiveness.

### Fixed
- **Reliable App & Reference Auto-Updater:** Added `ProxyHandler({})` bypass for stale Windows system proxies and switched remote commit checks to direct `github.com` `git-upload-pack` refs.
- **Roll Hit Dice HP & Avg HP Buttons:** Fixed type/lookup errors so both buttons accurately compute HP using Constitution modifier, background/feat ASIs, *Tough* (`+2/lvl`), *Dwarven Toughness* (`+1/lvl`), and *Draconic Resilience* (`+1/lvl`).
- **5etools Tag Formatting:** Expanded `@actSave`, `@actSaveFail`, `@actSaveSuccess`, `@atkr`, `@h`, `@dc`, and `@hit` tags into readable English (`Strength Saving Throw`, `Melee Weapon Attack Roll:`, `Hit:`, etc.).
- **Official 2024 Background ASIs:** Stored `abilities` metadata for official 2024 backgrounds and scoped their `+2 / +1` and `+1 / +1 / +1` dropdowns to their 3 allowed abilities.
- **Scrollbar Clipping:** Adjusted choice combobox widths and removed source tags from Wild Shape form names to prevent horizontal clipping.

### Commit History (Last 18–22 Hours)
- Fix feats[0] and startingEquipment[0] indexing in bg_meta (81485e1)
- Include narrative background fluff descriptions in Reference Pane (3084c10)
- Remove non-repeatable already-selected feats from remaining feat dropdowns (b50df56)
- Remove already-assigned ability scores from remaining pool dropdown options (ac60bd8)
- Cache bestiary & artwork thumbnails and debounce reference pane refreshes (984f210)
- Live-trace ability score changes to update Wild Shape AC immediately (649c735)
- Return matches[0] in format_wildshape_statblock fallback (7299e2d)
- Clean up rebuild_class_subchoices method body (ce383d2)
- Remove stray closing parenthesis in rebuild_class_subchoices (48ddf13)
- Align species subchoice comboboxes and nest generated feature subchoices directly under parent feature (1237d29)
- Remove book designations from Wild Shape form dropdown options (ed85ff0)
- Reduce class choice combobox width to prevent scrollbar clipping (c4112fb)
- Strip source tag when matching species subchoices and label them Lineage / Ancestry (78a4132)
- Tighten Tab 2 horizontal padding and remove redundant species prefix from ancestry label (8ed3781)
- Move Class & Subclass Feature Choices into col2 below Subclass (9e4d2c8)
- Add 2024 DMG Custom Background skill and tool proficiency selectors (f6363ca)
- Store 2024 background abilities and scope ASI dropdowns to background choices (766b9b1)
- Expand 5etools action/save tags and restore Background Ability Score Increases (c15a87c)
- Simplify Wild Shape stat block AC and HP header (63ae63f)
- Update Wild Shape AC, Druid HP + Temp HP, and live-refresh on ability/skill changes (930a9a7)
- Add druid_hp parameter to format_wildshape_statblock and call refresh_reference_pane (68c931a)
- Show Druid HP + Temp HP and live-refresh Moon Druid AC & stats on ability/HP changes (cf5543e)
- Read live ability scores and background ASIs in get_wildshape_statblocks (4fa2779)
- Handle nested mtype dicts in _load_wildshape_beasts (aebbe25)
- Fix Roll/Avg HP with CON & Toughness bonuses and populate single Wild Shape dropdowns (0508db4)
- Fix Roll/Avg HP with CON & Toughness bonuses and populate single Wild Shape dropdowns (35be964)
- Fix newline literal in format_wildshape_statblock (dd5300a)
- Add Druid Wild Shape form selectors and Druid-adjusted stat blocks (1275ec1)
- Enlarge Tab 2 artwork preview strip for better visibility (8a29dfe)
- Handle null images fields in fluff JSON entries (efa9947)
- Strip UTF-8 BOM from sheet_builder_gui.py and sheet_engine.py (1a03001)
- Add live artwork preview panes across Tabs 2, 5, and 6 (e9a32d1)
- Add live artwork preview panes across Tabs 2, 5, and 6 (484cc27)
- Resolve _copy templates and fluff fallback for all species descriptions (9b8f4c9)
- Add missing import re in sheet_builder_gui.py (3faafbf)
- Include WoW in 2024 sources (unchecked by default) and tag all WoW species with [WoW] (1f92e73)
- Load all official/homebrew species from races.json and label duplicate species with [SOURCE] (f3f0bf5)
- Filter get_available_books() to curated 2024 (8) and 2014 (22) player-option sources (622f5dc)
- Remove TTP (Tortle Package) from 2014 allowlist since MPMM includes Tortle (46bca3b)
- Ingest all classFeature and subclassFeature entries from class JSONs across every active source (2f64147)
- Map all subclassFeature names across all classes so every level 3-20 subclass feature displays (2f191b9)
- Format homebrew paragraphs, bullets, tables, and condensed shorthand cleanly (2159e22)
- Expand refSubclassFeature blocks and match Subclass column for homebrew subclasses (fac1bd4)
- Extract first time dict safely via next(iter(...)) in homebrew spell ingestion (6ef531d)
- Load and sync homebrew bundles inside SCRIPT_DIR/user_data/homebrew (1ce3cb6)
- Remove duplicated file tails, fix self.srcs, and load D&D Beyond Drops (d24155e)
- Use self.srcs across PersonaDatabase methods and download D&D Beyond Drops bundle (0a51160)
- Remove extraneous .pop(0) on item type string split (d83afac)
- Restore condensed descriptions and fix D&D Beyond Drops URL download & Tab 1 checkbox (5a84491)
- Return early in on_core_change before Tab 2 widgets exist (6abc8f9)
- Fix self.tabs[0] frame reference in Tab 1 and ALLOWED_SOURCES fallback in PersonaDatabase (5c3c732)
- Initialize all 8 Notebook tabs including Tab 1 Sources & Edition (84cb713)
- Import DEFAULT_2024_SOURCES and get_available_books in sheet_builder_gui.py (4db2643)
- Add Tab 1 Sources & Edition filter, D&D Beyond Drops loader, and unified Update Reference Data sync (a6991a3)
- Use per-file user_data overlay with bundled fallback so Species and Backgrounds never go missing (a357fe5)
- Enable auto-snap on character import and bundle Snap Text to Lines into release (98d9d0f)
- Fix spell_cell tuple key in import_character.py (3c26ca7)
- Fix Spell Table row/column mapping for WotC 2024 PDFs missing Row 7 Level cell (9a3c77d)
- Improve flattened PDF text extraction using word-center matching (9f6d52d)
- Skip coordinate fallback for flattened-page items without cx/cy (5213dda)
- Fix pymupdf.Rect shrink calculation in import_character.py (bd7a29a)
- Search templates and _internal folders in import_character.py (ecdbe95)
- Remove duplicate class block and place Update App on sync bar (9bd3eac)
- Add self-updating App Updater from GitHub (03db877)
- Merge branch 'main' of https://github.com/myThracer/Persona-Sanctum (856bb8b)
- Delete README.md (12301d4)
- Delete LICENSE.md (b832f3f)
- Delete .gitignore (ce5fc45)
- Initial commit: Persona Sanctum 2024 D&D Persona Builder (882e48c)
