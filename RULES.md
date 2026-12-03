# Persona Sanctum — Engineering Rules & Error-Prevention Log

## Mandatory Rules Before Writing Any Patch
1. **Inspect Before Patching (Never Guess Helper Return Shapes):**
   - Never assume what an internal helper (`_get_equipment_proficiencies()`, `get_auto_class_features()`, `find_latest_template()`, etc.) returns.
   - Read its exact definition and `return` statement first (via `inspect.getsource(...)` or the latest source file) before writing code that consumes it.
2. **Verify Exact File Paths & Active Targets:**
   - Confirm the exact file path being loaded at runtime (e.g., `find_latest_template()`, `SCRIPT_DIR` vs `PARENT_DIR`, `templates\`) before modifying assets or code.
3. **End-to-End Runtime `assert` Verification in Every Patch:**
   - Every patch script must include a non-GUI runtime smoke test (`assert`) that calls the modified logic on real inputs (e.g., `Fighter`, `Cleric -> War Domain`, `Artificer`) and verifies the exact expected output **before** launching the GUI.
4. **Keep Clipboard Payloads Compact (STRICT <= 2,200 chars per paste block):**
   - Split multi-file patches into small, self-contained chunks so PowerShell paste buffers never truncate mid-line.
5. **Post-Mortem Self-Check After Every Fix:**
   - Before finalizing any fix, explicitly ask: *"What assumption caused this bug, and what concrete guard/assertion prevents this exact class of error from recurring in future fixes?"*

---

## Lessons Learned Log
- **2026-12-01 — Armor Tags (`[L]`, `[M]`, `[H]`) vs. Full Words (`"Light Armor"`):**
  - *Root Cause:* Assumed `_get_equipment_proficiencies()` returned `"Light, Medium, Heavy, Shields"` when it actually returns `{"[L]", "[M]", "[H]", "[Shield]"}`. `"shield"` matched `"[Shield]"` by accident while `"light"`, `"medium"`, and `"heavy"` silently failed.
  - *Prevention:* Always inspect helper return values and add a runtime `assert` testing all four armor/shield outputs (`Light Armor`, `Medium Armor`, `Heavy Armor`, `Shields`).
- **2026-12-01 — Duplicate Template Folders (`D:\Dev\templates` vs. `D:\Dev\Persona_Sanctum\templates`):**
  - *Root Cause:* `find_latest_template()` scanned `PARENT_DIR` (`D:\Dev`) in addition to `SCRIPT_DIR` (`D:\Dev\Persona_Sanctum`), loading an older copy of `2024_Template_v24.pdf`.
  - *Prevention:* Always log/verify `find_latest_template()`'s resolved path before editing or testing PDF templates.
- **2026-12-01 — PyMuPDF `w.update()` Overwriting Custom Vector `/AP` Checkmarks & `Page` Weakrefs:**
  - *Root Cause:* Calling `w.update()` replaces custom vector `/AP` streams with a standard `ZaDb` font glyph, and `Widget` holds a weak reference to its `Page` unless `pages = list(doc)` is kept alive.
  - *Prevention:* Keep `pages = list(doc)` in scope and set `/V` + `/AS` directly when preserving custom vector `/AP` streams.

6. **GUI Launch Gate (Only Launch on Passing Smoke Test):**
   - Never chain `; python .\sheet_builder_gui.py` unconditionally after a patch script; always gate GUI launch on a zero exit code (`&& python .\sheet_builder_gui.py`) after all runtime `assert` smoke tests pass.

7. **PowerShell Here-String Isolation:**
   - Keep `'@ | Set-Content ...` on its own line and execute `python ...` on the following line so PowerShell never misparses multi-line pastes.
8. **Tuple `max()` / `min()` Key Verification:**
   - When comparing `(label, value)` tuples (such as `("STR", 0)` vs `("INT", 4)`), always specify `key=lambda x: x[1]` so Python compares the numeric modifier rather than sorting strings alphabetically.
9. **Safe Indexing in Inline Patch Scripts:**
   - Prefer `next(iter(seq), default)` over `[0]` inside generated patch strings so index expressions are always preserved verbatim.
10. **Never Use Numeric Bracket Indices (`[0]`, `[1]`, `[2]`) in Inline Patches:**
   - Numeric bracket tokens (`[0]`, `[1]`, `[2]`) can be stripped in transit. Always unpack tuples directly or use `next(iter(...))` / `itertools.islice(...)`, and patch minimal line deltas rather than re-emitting whole methods.

11. **Full UI & Action Smoke Test:**
   - Every patch must verify all Confirm/Add/Remove buttons are mapped inside window bounds and test Listbox Remove & Replicate subchoices end-to-end before launching the GUI.
12. **Verify On-Screen Geometry Bounds (`winfo_rooty() + winfo_height()`):**
   - When modifying frame heights or dynamic panels, verify that action buttons are not only mapped (`winfo_ismapped()`) but also inside the visible window bottom edge (`w.winfo_rooty() + w.winfo_height() <= root.winfo_rooty() + root.winfo_height()`) even when dynamic sub-panels expand.
13. **File-Wide `curselection()` & Sequence Unpacking Check:**
   - Whenever fixing a `curselection()` tuple or list-indexing bug in one handler, grep the entire file for all `.curselection()` and list-to-dict lookups so sibling tabs (Equipment, Proficiencies, Attacks, Spells, Feats) are fixed together.
14. **Apply `Rule #10` Inside Smoke Tests Too:**
   - Never write bracketed numeric indices inside inline verification scripts; always use `next(it for idx, it in enumerate(seq) if idx == N)`.
15. **PyMuPDF Widget Lifecycle & Appearance Preservation:**
   - Always bind page objects to a named variable before iterating `.widgets()` so pages are not garbage-collected mid-loop (`Annot is not bound to a page`). Re-apply `/Q` alignment and custom `/AP` checkbox streams *after* `widget.update()`, or edit keys directly via `doc.xref_set_key(...)`.
16. **Confirmed State Precedence (`committed_*` Over Live Preview):**
   - Whenever a panel separates live-preview selectors (`var_*`) from an explicit Confirm button (`committed_*`), `gather_state()` and export routines must prioritize `getattr(self, "committed_...", "") or self.var_....get()`.
17. **Cross-Tab Reactive Cascades:**
   - Any mutation on one tab (spells, equipment, feats, or subchoices) must trigger refresh hooks for dependent panes on other tabs (`refresh_combat_pane()`, `refresh_wt_prof_list()`, `refresh_reference_pane()`).
18. **Graceful End-User File & Input Guards:**
   - Wrap user-edited configs (`json.load`), PDF saves (`PermissionError` when open in a viewer), and flattened PDF imports (`copied_count == 0`) with clear, actionable messages instead of raw tracebacks.
- **2026-12-02 — Windows PowerShell 5.1 Operator Compatibility (`&&` vs. `; if ($?)`):**
  - *Root Cause:* Used Bash/PowerShell 7 `&&` operator in a Windows PowerShell 5.1 one-liner, causing a parser error.
  - *Prevention:* Always use PowerShell 5.1-compatible chaining (`; if ($?) { ... }`) and never use `&&` or `||`.

19. **Windows PowerShell 5.1 Syntax Only:**
   - Never use `&&` or `||` in PowerShell commands; always use `; if ($?) { ... }` so commands execute cleanly on Windows PowerShell 5.1.
20. **Cross-Layer Root-Cause Synthesis:**
   - When diagnosing multi-tab GUI + PDF issues, trace widget grid rows, state resets across `on_core_change()`, and backend text/PDF filters together before patching.

21. **Inspect Exact Target Lines Before Writing `str.replace()` Anchors:**
   - Never guess helper method names or multi-line anchor strings when writing a patch; print the exact target line numbers and surrounding context from the file first so every `assert old in src` succeeds on the first try.
