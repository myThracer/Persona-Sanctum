# Changelog

## [v2026.11.29-0516] - 2026-11-29

### Added
- **Druid Wild Shape Builder & Live Stat Blocks:** Added level-, CR-, and subclass-filtered Wild Shape form selectors (`Cat (CR 0)` format without book tags, excluding Ranger Primal Companions) that render full Druid-adjusted stat blocks in the Reference Pane.
- **2024 Circle of the Moon & Wild Shape Rules:** Automatically computes Circle of the Moon AC (`max(Beast AC, 13 + WIS mod)`), 2024 Wild Shape HP (`Druid HP + Temp HP`), merged mental ability scores (`INT`, `WIS`, `CHA`), higher-of-Druid/Beast skill bonuses, and Radiant Strikes / Improved Circle Forms / Lunar Form notes.
- **Full 2024 DMG (*XDMG*) Custom Background Builder:** Added Skill Proficiency #1, Skill Proficiency #2 (auto-deduplicated and synced to Tab 3), and Tool Proficiency selectors alongside Origin Feat, `+2 / +1` or `+1 / +1 / +1` Ability Score Increases, and 50 GP starting budget.
- **Narrative Background Lore Descriptions:** Added full narrative lore descriptions from `fluff-backgrounds.json` above mechanical traits in the Reference Pane for all active backgrounds.
- **2024 Species Subchoices:** Confirmed permanent Tiefling *Fiendish Legacy* subchoices and per-use 2024 Aasimar *Celestial Revelation* behavior.

### Changed & Improved
- **Tab 2 Layout & Alignment:** Moved *Class & Subclass Feature Choices* directly below *Class & Subclass*, aligned Species *Ancestry* and *Lineage* dropdowns flush with Column 1 inputs, and nested generated feature subchoices (such as *Bonus Cantrip*) directly underneath the parent feature that created them.
- **Smart Dropdown Filtering:** Automatically removes already-assigned ability scores in *Standard Array* and *4d6 Drop Low* pools, and hides non-repeatable already-selected feats across all feat slots while keeping repeatable feats selectable.
- **Faster UI Performance:** Added module-level bestiary caching, in-memory thumbnail caching for artwork previews, and 40ms debouncing on Reference Pane refreshes for instant responsiveness.

### Fixed
- **Hit Dice & Average HP Calculation:** Fixed errors in *Roll Hit Dice HP* and *Avg HP* so both accurately factor in Constitution modifiers, background/feat ASIs, *Tough* (`+2/lvl`), *Dwarven Toughness* (`+1/lvl`), and *Draconic Resilience* (`+1/lvl`).
- **Official 2024 Background Ability Increases:** Scoped `+2 / +1` and `+1 / +1 / +1` ability dropdowns to each official 2024 background's allowed abilities.
- **5etools Action & Save Formatting:** Expanded `@actSave`, `@actSaveFail`, `@actSaveSuccess`, `@atkr`, `@h`, `@dc`, and `@hit` tags into readable rules text.
- **App & Reference Auto-Updater:** Bypassed stale Windows system proxies (`ProxyHandler({})`) and switched commit checks to direct `github.com` refs so startup checks and one-click updates work reliably.
