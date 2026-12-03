import json
from PIL import Image, ImageTk
import re
import os





import random





import tempfile





import tkinter as tk





from tkinter import filedialog, messagebox, scrolledtext, simpledialog, ttk





import pymupdf











from sheet_engine import (
    DEFAULT_2024_SOURCES,
    get_available_books,





    ABILITY_INDEX,





    CLASS_STARTING_GOLD,





    PERSONAS_DIR,





    SAVE_TO_CB,





    SKILL_DEFS,





    SKILL_NAME_TO_CB,





    PersonaDatabase,





    format_reference_text,
    pick_condensed_text,





    render_persona_pdf,
    strip_5etools,





)











SKILL_LABELS = {





    "Skill1": "Strength Save", "Skill2": "Athletics (Str)",





    "Skill3": "Dexterity Save", "Skill4": "Acrobatics (Dex)",





    "Skill5": "Sleight of Hand (Dex)", "Skill6": "Stealth (Dex)",





    "Skill7": "Constitution Save",





    "Skill8": "Intelligence Save", "Skill9": "Arcana (Int)",





    "Skill10": "History (Int)", "Skill11": "Investigation (Int)",





    "Skill12": "Nature (Int)", "Skill13": "Religion (Int)",





    "Skill14": "Wisdom Save", "Skill15": "Animal Handling (Wis)",





    "Skill16": "Insight (Wis)", "Skill17": "Medicine (Wis)",





    "Skill18": "Perception (Wis)", "Skill19": "Survival (Wis)",





    "Skill20": "Charisma Save", "Skill21": "Deception (Cha)",





    "Skill22": "Intimidation (Cha)", "Skill23": "Performance (Cha)",





    "Skill24": "Persuasion (Cha)",





}











ALIGNMENTS = [





    "Lawful Good", "Neutral Good", "Chaotic Good",





    "Lawful Neutral", "True Neutral", "Chaotic Neutral",





    "Lawful Evil", "Neutral Evil", "Chaotic Evil", "Unaligned",





]











LANGUAGES_2024 = [





    "Common", "Common Sign Language", "Draconic", "Dwarvish", "Elvish",





    "Giant", "Gnomish", "Goblin", "Halfling", "Orc",





    "Abyssal", "Celestial", "Deep Speech", "Infernal", "Primordial",





    "Sylvan", "Undercommon", "Druidic", "Thieves' Cant",





]











SPECIES_SUBCHOICES = {





    "Elf": ("Lineage", ["Drow", "High Elf", "Wood Elf"]),





    "Gnome": ("Lineage", ["Forest Gnome", "Rock Gnome"]),





    "Tiefling": ("Fiendish Legacy", ["Abyssal", "Chthonic", "Infernal"]),





    "Dragonborn": ("Ancestry", ["Black", "Blue", "Brass", "Bronze", "Copper", "Gold", "Green", "Red", "Silver", "White"]),





    "Goliath": ("Ancestry", ["Cloud's Jaunt", "Fire's Burn", "Frost's Chill", "Hill's Tumble", "Stone's Endurance", "Storm's Thunder"]),





    "Human": ("Versatile Origin Feat", []),





}











POINT_BUY_COSTS = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}





SAVE_CBS = set(SAVE_TO_CB.values())

















class PersonaSanctumApp(tk.Tk):





    def __init__(self):





        super().__init__()





        self.title("Persona Sanctum - 2024 D&D Persona Builder")





        self.geometry("1280x850")





        _raw_2014, _raw_2024 = get_available_books()
        def _is_ub(b):
            sid = (b.get("id") or "").upper()
            nm = (b.get("name") or "").lower()
            return bool(b.get("is_homebrew") or sid in {"LFL", "WOW", "GGR", "MOT", "SCC", "AAG", "BAM", "UA"} or sid.startswith("UA") or sid.startswith("PS-") or any(k in nm for k in ("unearthed arcana", "lorwyn", "warcraft", "universes beyond", "ravnica", "theros", "strixhaven", "spelljammer")))
        self.books_ub_2024 = [b for b in _raw_2024 if _is_ub(b)]
        self.books_ub_2014 = [b for b in _raw_2014 if _is_ub(b)]
        self.books_ub = self.books_ub_2024 + self.books_ub_2014
        self.books_2014 = [b for b in _raw_2014 if not _is_ub(b)]
        self.books_2024 = [b for b in _raw_2024 if not _is_ub(b)]
        self.source_vars = {b["id"]: tk.BooleanVar(value=False) for b in self.books_2014}
        for b in self.books_2024: self.source_vars[b["id"]] = tk.BooleanVar(value=(b["id"] in DEFAULT_2024_SOURCES))
        for b in self.books_ub: self.source_vars[b["id"]] = tk.BooleanVar(value=False)
        self.var_all_2014, self.var_all_2024 = tk.BooleanVar(value=False), tk.BooleanVar(value=True)
        self.var_all_ub_2024, self.var_all_ub_2014 = tk.BooleanVar(value=False), tk.BooleanVar(value=False)
        self.db = PersonaDatabase(self._active_sources())











        self.var_condense = tk.StringVar(value="Condensed")





        self.var_level = tk.IntVar(value=1)
        self.var_level.trace_add("write", lambda *a: self.preview_core_selection(class_changed=False) if hasattr(self, "cb_subclass") and str(self.var_level.get()).isdigit() else None)





        self.var_name = tk.StringVar()





        self.var_class = tk.StringVar()





        self.var_subclass = tk.StringVar()





        self.var_species = tk.StringVar()





        self.var_species_sub = tk.StringVar()
        self.var_species_size = tk.StringVar()





        self.var_bg = tk.StringVar()





        self.var_custom_feat = tk.StringVar()


        self.var_custom_asi_mode = tk.StringVar(value="+2 / +1")


        self.var_custom_asi1 = tk.StringVar(value="Strength")


        self.var_custom_asi2 = tk.StringVar(value="Constitution")


        self.var_custom_asi3 = tk.StringVar(value="Dexterity")
        self.var_custom_sk1 = tk.StringVar(value="Perception")
        self.var_custom_sk2 = tk.StringVar(value="Insight")
        self.var_custom_tool = tk.StringVar(value="Thieves' Tools")


        self.var_hp = tk.IntVar(value=10)
        self.var_hp.trace_add("write", lambda *a: (self.refresh_combat_pane() if hasattr(self, "refresh_combat_pane") else None, self.refresh_reference_pane() if hasattr(self, "refresh_reference_pane") else None))





        self.var_ac = tk.StringVar()





        self.var_shield = tk.BooleanVar(value=False)





        self.var_score_mode = tk.StringVar(value="Direct")











        self.dynamic_choice_vars, self.class_subchoice_vars = {}, {}
        self.species_prof_vars, self.bg_prof_vars, self.class_prof_vars, self._prev_dropdown_skills = {}, {}, {}, set()





        self.score_vars = {ab: tk.IntVar(value=10) for ab in ABILITY_INDEX}
        for _ab_v in self.score_vars.values():
            _ab_v.trace_add("write", lambda *a: (self._refresh_feat_dropdowns(), self.refresh_final_scores()) if hasattr(self, "refresh_final_scores") else None)





        self.prof_vars = {cb: tk.BooleanVar(value=False) for _, cb in SKILL_DEFS.values()}





        self.prof_checks = {}











        self.var_cls_start_eq = tk.BooleanVar(value=False)





        self.var_bg_start_eq = tk.BooleanVar(value=False)





        self.var_gold_override = tk.StringVar()





        self.magic_toggles = {k: tk.BooleanVar(value=(k == "Wondrous Items")) for k in ("Armor", "Weapons", "Ammunition", "Wondrous Items", "Adventuring Gear")}





        self.equip_cart = []





        self.attune_vars = [tk.StringVar(), tk.StringVar(), tk.StringVar()]





        self.selected_spells = []





        self.var_align_dd = tk.BooleanVar(value=True)





        self.var_align_choice = tk.StringVar(value="True Neutral")





        self.var_lang_dd = tk.BooleanVar(value=True)











        self._build_topbar()





        self.nb = ttk.Notebook(self)





        self.nb.pack(fill="both", expand=True, padx=8, pady=6)





        self.tabs = [ttk.Frame(self.nb) for _ in range(8)]
        titles = ["1. Sources & Edition", "2. Identity & Origins", "3. Class & Subclass", "4. Stats & Skills", "5. Feats", "6. Equipment & Attunement", "7. Spells", "8. Preview"]
        for t, title in zip(self.tabs, titles):
            self.nb.add(t, text=title)
        for fn in (self._build_tab0_sources, self._build_tab1, self._build_tab2, self._build_tab3, self._build_tab4, self._build_tab5, self._build_tab6, self._build_tab7):
            fn()


        self._enable_searchable_comboboxes()
        self._enable_clipboard_menus()
        self.after(600, self._start_auto_update_check)
        self.after(1200, self._start_app_update_check)






    def _enable_clipboard_menus(self):
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Cut", command=lambda: self.focus_get().event_generate("<<Cut>>") if self.focus_get() else None)
        menu.add_command(label="Copy", command=lambda: self.focus_get().event_generate("<<Copy>>") if self.focus_get() else None)
        menu.add_command(label="Paste", command=lambda: self.focus_get().event_generate("<<Paste>>") if self.focus_get() else None)
        menu.add_separator()
        menu.add_command(label="Select All", command=lambda: self._select_all_widget(self.focus_get()))

        def _popup(e):
            w = e.widget
            try:
                w.focus_set()
                menu.tk_popup(e.x_root, e.y_root)
            finally:
                menu.grab_release()

        for cls in ("Entry", "TEntry", "Text"):
            self.bind_class(cls, "<Button-3>", _popup, add="+")
            self.bind_class(cls, "<Control-a>", lambda e: (self._select_all_widget(e.widget), "break")[1], add="+")
            self.bind_class(cls, "<Control-A>", lambda e: (self._select_all_widget(e.widget), "break")[1], add="+")

    def _select_all_widget(self, w):
        if isinstance(w, tk.Text):
            w.tag_add("sel", "1.0", "end-1c")
        elif hasattr(w, "select_range"):
            w.select_range(0, "end")
            w.icursor("end")

    def _enable_searchable_comboboxes(self):


        self._ac_pop = tk.Toplevel(self)


        self._ac_pop.withdraw()


        self._ac_pop.overrideredirect(True)


        self._ac_pop.attributes("-topmost", True)


        self._ac_list = tk.Listbox(self._ac_pop, font=("Segoe UI", 9), activestyle="dotbox", exportselection=False)


        self._ac_list.pack(fill="both", expand=True)


        self._ac_target = None





        def _hide_pop():


            self._ac_pop.withdraw()


            self._ac_target = None





        def _commit_pick(val):


            cb = self._ac_target


            _hide_pop()


            if cb is not None:


                full = getattr(cb, "_full_values", None)


                if full is not None:


                    cb._is_filtering = True


                    cb.configure(values=full)


                    cb._is_filtering = False


                cb.set(val)


                cb.configure(state="readonly")


                cb.event_generate("<<ComboboxSelected>>")





        def _on_list_click(e):


            idx = self._ac_list.nearest(e.y)


            if 0 <= idx < self._ac_list.size():


                _commit_pick(self._ac_list.get(idx))





        self._ac_list.bind("<ButtonRelease-1>", _on_list_click)





        def _show_pop(cb, items):


            if not items:


                _hide_pop()


                return


            self._ac_target = cb


            self._ac_list.delete(0, "end")


            for it in items:


                self._ac_list.insert("end", it)


            self._ac_list.selection_clear(0, "end")


            self._ac_list.selection_set(0)


            self._ac_list.activate(0)


            x = cb.winfo_rootx()


            y = cb.winfo_rooty() + cb.winfo_height()


            w = max(cb.winfo_width(), 220)


            h = min(len(items), 10) * 20 + 4


            self._ac_pop.geometry(f"{w}x{h}+{x}+{y}")


            self._ac_pop.deiconify()


            cb.focus_set()





        def _sync_full(cb):


            cur = list(cb.cget("values"))


            full = getattr(cb, "_full_values", None)


            if not full or (cur and not getattr(cb, "_is_filtering", False) and cur != full):


                cb._full_values = cur


            return getattr(cb, "_full_values", cur)





        def _on_focus_in(e):


            cb = e.widget


            if not isinstance(cb, ttk.Combobox) or getattr(cb, "_no_search", False) or str(cb.cget("state")) == "disabled":


                return


            _sync_full(cb)


            cb.configure(state="normal")


            cb.selection_range(0, "end")





        def _on_key_release(e):


            cb = e.widget


            if not isinstance(cb, ttk.Combobox) or getattr(cb, "_no_search", False):


                return


            if e.keysym in ("Left", "Right", "Tab", "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"):


                return


            if e.keysym == "Escape":


                _hide_pop()


                return


            if e.keysym in ("Down", "Up") and self._ac_target == cb and self._ac_list.size() > 0:


                cur_sel = self._ac_list.curselection()


                idx = cur_sel[0] if cur_sel else 0


                idx = min(self._ac_list.size() - 1, idx + 1) if e.keysym == "Down" else max(0, idx - 1)


                self._ac_list.selection_clear(0, "end")


                self._ac_list.selection_set(idx)


                self._ac_list.activate(idx)


                self._ac_list.see(idx)


                return


            if e.keysym == "Return":


                if self._ac_target == cb and self._ac_list.size() > 0:


                    cur_sel = self._ac_list.curselection()


                    _commit_pick(self._ac_list.get(cur_sel[0] if cur_sel else 0))


                return


            full = _sync_full(cb)


            q = cb.get().strip().lower()


            filtered = [v for v in full if str(v).strip() and q in str(v).lower()] if q else [v for v in full if str(v).strip()]


            _show_pop(cb, filtered)





        def _on_focus_out(e):


            cb = e.widget


            if not isinstance(cb, ttk.Combobox) or getattr(cb, "_no_search", False):


                return


            def _cleanup():


                if not cb.winfo_exists(): _hide_pop(); return
                if self.focus_get() != self._ac_list:
                    _hide_pop()


                    full = getattr(cb, "_full_values", None)
                    if full is not None:
                        cb._is_filtering = True
                        cb.configure(values=full)
                        cb._is_filtering = False
                    if str(cb.cget("state")) != "disabled":
                        cb.configure(state="readonly")


            self.after(120, _cleanup)





        self.bind_class("TCombobox", "<FocusIn>", _on_focus_in, add="+")


        self.bind_class("TCombobox", "<KeyRelease>", _on_key_release, add="+")


        self.bind_class("TCombobox", "<FocusOut>", _on_focus_out, add="+")





    def _default_repo_url(self):
        from urllib.parse import urlunsplit
        return urlunsplit(("https", "github.com", "/".join(["", "myThracer", "5etools_data", "tree", "main", "upstream-data"]), "", ""))

    def _gh_owner_repo(self, url):
        from urllib.parse import urlsplit
        parts = [p for p in urlsplit(url.strip()).path.split("/") if p]
        if "github.com" in url.lower() and len(parts) >= 2:
            o, r = parts[:2]
            return o, r.removesuffix(".git")
        return None

    def _run_reference_sync(self, url=None, pick="", folder="", silent=False, save_sha=""):
        import importlib.util, json, shutil, ssl, threading, urllib.request, zipfile
        from pathlib import Path
        from urllib.parse import urlunsplit
        from sheet_engine import SCRIPT_DIR, PARENT_DIR
        s = chr(47)
        cfg_file = os.path.join(PARENT_DIR, "data_source.json")
        prog = None
        if not silent:
            prog = tk.Toplevel(self)
            prog.title("Updating Reference Data...")
            prog.geometry("390x95")
            prog.transient(self); prog.grab_set(); prog.resizable(False, False)
            ttk.Label(prog, text="Downloading and rebuilding reference data...\nPlease wait (15-45 seconds).", justify="center").pack(expand=True, padx=16, pady=12)
            pb = ttk.Progressbar(prog, mode="indeterminate", length=330); pb.pack(pady=(0, 12)); pb.start(12)
        elif hasattr(self, "lbl_data_sync"):
            self.lbl_data_sync.configure(text="Syncing reference data...")

        def _worker():
            tmp_extract, local_pick, resolved_sha = None, pick, save_sha
            try:
                if url and url.strip():
                    dl_url = url.strip()
                    m_gh = self._gh_owner_repo(dl_url)
                    if m_gh:
                        owner, repo = m_gh[0], m_gh[1]
                        dl_url = urlunsplit(("https", "github.com", f"/{owner}/{repo}/archive/refs/heads/main.zip", "", ""))
                        if not resolved_sha:
                            try:
                                ctx = ssl._create_unverified_context()
                                api_u = urlunsplit(("https", "api.github.com", f"/repos/{owner}/{repo}/commits/main", "", ""))
                                req = urllib.request.Request(api_u, headers={"User-Agent": "PersonaSanctum", "Accept": "application/vnd.github+json"})
                                with urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ctx)).open(req, timeout=8) as resp:
                                    resolved_sha = json.loads(resp.read().decode("utf-8")).get("sha", "")
                            except Exception:
                                pass
                    tmp_extract = tempfile.mkdtemp(prefix="ps_data_")
                    local_pick = os.path.join(tmp_extract, "remote_data.zip")
                    def _dl_stream(u, dst):
                        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
                        d_req = urllib.request.Request(u, headers={"User-Agent": "PersonaSanctum"})
                        with opener.open(d_req, timeout=30) as d_resp, open(dst, "wb") as d_out:
                            shutil.copyfileobj(d_resp, d_out)
                    try:
                        _dl_stream(dl_url, local_pick)
                    except Exception:
                        if m_gh:
                            fb_url = urlunsplit(("https", "github.com", f"/{owner}/{repo}/archive/refs/heads/master.zip", "", ""))
                            _dl_stream(fb_url, local_pick)
                        else:
                            raise
                src_dir = folder or None
                if local_pick:
                    tmp_extract = tmp_extract or tempfile.mkdtemp(prefix="ps_data_")
                    with zipfile.ZipFile(local_pick, "r") as zf:
                        zf.extractall(tmp_extract)
                    for root, dirs, files in os.walk(tmp_extract):
                        if "spells" in dirs and "class" in dirs and "feats.json" in files:
                            src_dir = root; break
                    if not src_dir:
                        raise RuntimeError("Could not find a valid reference data folder (missing class/, spells/, feats.json).")
                if not src_dir:
                    return
                bundled_se = Path(SCRIPT_DIR) / "shorthand_engine"
                se_dir = Path(PARENT_DIR) / "user_data"
                dst_data = se_dir / "reference_data" / "data"
                dst_data.mkdir(parents=True, exist_ok=True)
                for root, _, files in os.walk(src_dir):
                    rel = os.path.relpath(root, src_dir)
                    target_sub = dst_data if rel == "." else dst_data / rel
                    target_sub.mkdir(parents=True, exist_ok=True)
                    for fn in files:
                        if fn.endswith(".json"):
                            shutil.copy2(os.path.join(root, fn), target_sub / fn)
                spec = importlib.util.spec_from_file_location("condensor", str(bundled_se / "condensor.py"))
                cond_mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(cond_mod)
                cond_mod.scan_and_export(data_dir=dst_data, registry_path=bundled_se / "registry" / "shorthand_registry.csv", output_dir=se_dir / "output")
                if url and url.strip():
                    cfg = json.load(open(cfg_file, "r", encoding="utf-8")) if os.path.isfile(cfg_file) else {}
                    cfg["url"] = url.strip()
                    if resolved_sha: cfg["last_sha"] = resolved_sha
                    json.dump(cfg, open(cfg_file, "w", encoding="utf-8"), indent=2)
                self._download_homebrew_bundles(json.load(open(cfg_file, "r", encoding="utf-8")) if os.path.isfile(cfg_file) else {})
                def _done():
                    if prog and prog.winfo_exists(): prog.destroy()
                    self.books_2014, self.books_2024 = get_available_books()
                    for b in self.books_2024:
                        if b["id"] not in self.source_vars:
                            self.source_vars[b["id"]] = tk.BooleanVar(value=True)
                            if hasattr(self, "_inner_2024"):
                                yr = b["published"][:4] if b["published"] else ""
                                ttk.Checkbutton(self._inner_2024, text=f"[{b.get('abbr') or b['id']}] {b['name']}" + (f" ({yr})" if yr and yr not in b["name"] else ""), variable=self.source_vars[b["id"]], command=self._on_sources_changed).pack(anchor="w", pady=2)
                    self._on_sources_changed()
                    if hasattr(self, "lbl_data_sync"): self.lbl_data_sync.configure(text="Data: Up to date")
                    if not silent: messagebox.showinfo("Data Updated", "Reference JSONs imported, condensed CSVs rebuilt, and database reloaded!", parent=self)
                self.after(0, _done)
            except Exception as wex:
                import traceback
                err_txt = f"{wex}\n\n{traceback.format_exc()}"
                def _fail():
                    if prog and prog.winfo_exists(): prog.destroy()
                    if silent:
                        if hasattr(self, "lbl_data_sync"): self.lbl_data_sync.configure(text=f"Sync failed: {wex}")
                        return
                    edlg = tk.Toplevel(self); edlg.title("Update Failed"); edlg.geometry("680x420"); edlg.transient(self); edlg.grab_set()
                    st = scrolledtext.ScrolledText(edlg, wrap="word", font=("Consolas", 9)); st.pack(fill="both", expand=True, padx=10, pady=(10, 6)); st.insert("1.0", err_txt)
                    brow = ttk.Frame(edlg); brow.pack(fill="x", padx=10, pady=(0, 10))
                    ttk.Button(brow, text="Copy Error to Clipboard", command=lambda: (self.clipboard_clear(), self.clipboard_append(err_txt))).pack(side="left")
                    ttk.Button(brow, text="Close", command=edlg.destroy).pack(side="right")
                self.after(0, _fail)
            finally:
                if tmp_extract: shutil.rmtree(tmp_extract, ignore_errors=True)
        threading.Thread(target=_worker, daemon=True).start()

    def _start_auto_update_check(self):
        import json, ssl, threading, urllib.request
        from urllib.parse import urlunsplit
        from sheet_engine import PARENT_DIR
        s = chr(47)
        cfg_file = os.path.join(PARENT_DIR, "data_source.json")
        cfg = json.load(open(cfg_file, "r", encoding="utf-8")) if os.path.isfile(cfg_file) else {}
        if cfg.get("auto_update") is False: return
        url = (cfg.get("url") or self._default_repo_url()).strip()
        if "github.com" in url and f"https:{s}{s}" not in url: url = self._default_repo_url()
        last_sha = cfg.get("last_sha", "")
        if hasattr(self, "lbl_data_sync"): self.lbl_data_sync.configure(text="Checking for data updates...")
        def _check():
            try:
                ctx = ssl._create_unverified_context()
                m_gh = self._gh_owner_repo(url)
                if m_gh:
                    owner, repo = m_gh
                    api_u = urlunsplit(("https", "api.github.com", f"/repos/{owner}/{repo}/commits/main", "", ""))
                    req = urllib.request.Request(api_u, headers={"User-Agent": "PersonaSanctum", "Accept": "application/vnd.github+json"})
                    with urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ctx)).open(req, timeout=10) as resp:
                        remote_sha = json.loads(resp.read().decode("utf-8")).get("sha", "")
                    if remote_sha and remote_sha == last_sha:
                        self.after(0, lambda: self.lbl_data_sync.configure(text="Data: Up to date") if hasattr(self, "lbl_data_sync") else None); return
                    self.after(0, lambda: self._run_reference_sync(url=url, silent=True, save_sha=remote_sha))
                elif not last_sha:
                    self.after(0, lambda: self._run_reference_sync(url=url, silent=True))
                else:
                    self.after(0, lambda: self.lbl_data_sync.configure(text="Data: Up to date") if hasattr(self, "lbl_data_sync") else None)
            except Exception as cex:
                msg = f"Sync check failed: {cex}"
                self.after(0, lambda m=msg: self.lbl_data_sync.configure(text=m) if hasattr(self, "lbl_data_sync") else None)
        threading.Thread(target=_check, daemon=True).start()

    def update_reference_data(self):
        import json
        from urllib.parse import urlunsplit
        from sheet_engine import PARENT_DIR
        cfg_file = os.path.join(PARENT_DIR, "data_source.json")
        saved_url = (json.load(open(cfg_file, "r", encoding="utf-8")).get("url") if os.path.isfile(cfg_file) else None) or self._default_repo_url()
        dlg = tk.Toplevel(self); dlg.title("Update Reference Data"); dlg.transient(self); dlg.grab_set(); dlg.resizable(False, False)
        ttk.Label(dlg, text="Enter a GitHub repo or .zip archive URL (or leave blank to browse locally):").pack(anchor="w", padx=12, pady=(12, 4))
        url_var = tk.StringVar(value=saved_url)
        ent = ttk.Entry(dlg, textvariable=url_var, width=68); ent.pack(padx=12, pady=4); ent.focus_set(); ent.select_range(0, "end")
        res = {"val": None}
        brow = ttk.Frame(dlg); brow.pack(fill="x", padx=12, pady=(6, 12))
        ttk.Button(brow, text="OK", width=10, command=lambda: (res.update(val=url_var.get()), dlg.destroy())).pack(side="right", padx=(6, 0))
        ttk.Button(brow, text="Cancel", width=10, command=dlg.destroy).pack(side="right")
        dlg.bind("<Return>", lambda e: (res.update(val=url_var.get()), dlg.destroy())); dlg.bind("<Escape>", lambda e: dlg.destroy())
        self.wait_window(dlg)
        if res["val"] is None: return
        if res["val"].strip(): self._run_reference_sync(url=res["val"].strip(), silent=False); return
        pick = filedialog.askopenfilename(title="Select Reference Data (.zip) or Cancel to Select a Folder", filetypes=[("ZIP Archives", "*.zip"), ("All Files", "*.*")], parent=self)
        if pick: self._run_reference_sync(pick=pick, silent=False); return
        folder = filedialog.askdirectory(title="Select Reference Data Folder (containing class/, spells/, feats.json)", parent=self)
        if folder: self._run_reference_sync(folder=folder, silent=False)

    def _build_topbar(self):





        bar = ttk.Frame(self)





        bar.pack(fill="x", padx=10, pady=6)





        ttk.Label(bar, text="Persona Sanctum", font=("Segoe UI", 12, "bold")).pack(side="left")





        ttk.Label(bar, text="Text Condensation:").pack(side="left", padx=(24, 4))





        for mode in ("Full Text", "Condensed", "Max Shorthand"):





            ttk.Radiobutton(bar, text=mode, variable=self.var_condense, value=mode, command=self.on_core_change).pack(side="left", padx=4)
        ttk.Button(bar, text="Export Persona PDF", command=self.export_pdf).pack(side="right", padx=4)
        ttk.Button(bar, text="Refresh Preview", command=self.refresh_preview).pack(side="right", padx=4)
        sync_bar = ttk.Frame(self)
        sync_bar.pack(fill="x", padx=10, pady=(0, 4))
        ttk.Button(sync_bar, text="Update Reference Data", command=self.update_reference_data).pack(side="left", padx=(0, 6))
        self.lbl_data_sync = ttk.Label(sync_bar, text="", font=("Segoe UI", 8, "italic"), foreground="#555555")
        self.lbl_data_sync.pack(side="left", padx=(0, 20))
        ttk.Button(sync_bar, text="Update App", command=self.update_app).pack(side="left", padx=(0, 6))
        self.lbl_app_sync = ttk.Label(sync_bar, text="", font=("Segoe UI", 8, "italic"), foreground="#555555")
        self.lbl_app_sync.pack(side="left")

    def _start_app_update_check(self):
        import json, threading, app_updater
        from sheet_engine import PARENT_DIR
        cfg_file = os.path.join(PARENT_DIR, "data_source.json")
        cfg = json.load(open(cfg_file, "r", encoding="utf-8")) if os.path.isfile(cfg_file) else {}
        if cfg.get("auto_update_app") is False:
            return
        last_sha = cfg.get("app_sha", "")
        self.lbl_app_sync.configure(text="Checking app...", foreground="#555555")
        def _chk():
            try:
                sha = app_updater.get_remote_sha()
                if sha and not last_sha:
                    cfg["app_sha"] = sha
                    json.dump(cfg, open(cfg_file, "w", encoding="utf-8"), indent=2)
                    last_known = sha
                else:
                    last_known = last_sha
                if not sha or sha == last_known:
                    self.after(0, lambda: self.lbl_app_sync.configure(text="App: Up to date", foreground="#555555"))
                else:
                    self.after(0, lambda: self.lbl_app_sync.configure(text="App Update Available!", foreground="#0b57d0"))
            except Exception as ex:
                fallback = "App: Up to date" if last_sha else f"App check failed: {ex}"
                self.after(0, lambda m=fallback: self.lbl_app_sync.configure(text=m, foreground="#555555"))
        threading.Thread(target=_chk, daemon=True).start()

    def update_app(self):
        import shutil, subprocess, sys, app_updater
        from sheet_engine import PARENT_DIR
        if not messagebox.askyesno("Update Persona Sanctum", "Download and install the latest Persona Sanctum from GitHub?\n\nYour Personas, characters, and user_data will be preserved.", parent=self):
            return
        prog = tk.Toplevel(self); prog.title("Updating Persona Sanctum..."); prog.geometry("380x90"); prog.transient(self); prog.grab_set()
        ttk.Label(prog, text="Downloading latest Persona Sanctum...").pack(expand=True, pady=10)
        pb = ttk.Progressbar(prog, mode="indeterminate", length=320); pb.pack(pady=(0, 10)); pb.start(12)
        def _done(is_frozen, src_root, tmp_dir):
            def _ui():
                if prog.winfo_exists(): prog.destroy()
                if is_frozen:
                    copy_src = os.path.join(src_root, "App") if os.path.isdir(os.path.join(src_root, "App")) else src_root
                    bat = os.path.join(tempfile.gettempdir(), "ps_apply_update.bat")
                    with open(bat, "w", encoding="ascii") as bf:
                        bf.write(f'@echo off\r\ntimeout /t 2 /nobreak >nul\r\nrobocopy "{copy_src}" "{PARENT_DIR}" /E /XD user_data Personas characters /XF data_source.json >nul\r\nstart "" "{sys.executable}"\r\nrmdir /s /q "{tmp_dir}" >nul 2>&1\r\ndel "%~f0"')
                    messagebox.showinfo("Restarting", "Update ready! Restarting Persona Sanctum...", parent=self)
                    subprocess.Popen(["cmd.exe", "/c", bat], creationflags=0x08000000); self.destroy()
                else:
                    for r, dirs, files in os.walk(src_root):
                        dirs[:] = [d for d in dirs if d not in {"user_data", "Personas", "characters", "dist", "build", "__pycache__", ".git"}]
                        dst = PARENT_DIR if os.path.relpath(r, src_root) == "." else os.path.join(PARENT_DIR, os.path.relpath(r, src_root))
                        os.makedirs(dst, exist_ok=True)
                        for fn in files:
                            if fn != "data_source.json": shutil.copy2(os.path.join(r, fn), os.path.join(dst, fn))
                    shutil.rmtree(tmp_dir, ignore_errors=True)
                    self.lbl_app_sync.configure(text="App: Up to date", foreground="#555555")
                    if messagebox.askyesno("App Updated", "Updated! Restart now?", parent=self):
                        subprocess.Popen([sys.executable, os.path.abspath(__file__)], cwd=PARENT_DIR); self.destroy()
            self.after(0, _ui)
        def _err(ex):
            self.after(0, lambda: (prog.destroy() if prog.winfo_exists() else None, messagebox.showerror("Update Failed", str(ex), parent=self)))
        app_updater.download_and_stage(PARENT_DIR, _done, _err)

















    def _active_sources(self): return {sid for sid, v in self.source_vars.items() if v.get()}
    def _on_toggle_all_edition(self, ed):
        mp = {"2014": (self.var_all_2014, self.books_2014), "2024": (self.var_all_2024, self.books_2024), "ub24": (self.var_all_ub_2024, self.books_ub_2024), "ub14": (self.var_all_ub_2014, self.books_ub_2014)}
        all_v, blist = mp[ed]
        for b in blist: self.source_vars[b["id"]].set(all_v.get())
        self._on_sources_changed()
    def _on_sources_changed(self):
        if self.books_2014: self.var_all_2014.set(all(self.source_vars[b["id"]].get() for b in self.books_2014))
        if self.books_2024: self.var_all_2024.set(all(self.source_vars[b["id"]].get() for b in self.books_2024))
        if self.books_ub_2024: self.var_all_ub_2024.set(all(self.source_vars[b["id"]].get() for b in self.books_ub_2024))
        if self.books_ub_2014: self.var_all_ub_2014.set(all(self.source_vars[b["id"]].get() for b in self.books_ub_2014))
        active = self._active_sources()
        if hasattr(self, "lbl_src_summary"): self.lbl_src_summary.configure(text=f"Active Sources: {len(active)} ({sum(1 for b in self.books_2014 if self.source_vars[b['id']].get())} 5.0e/2014, {sum(1 for b in self.books_2024 if self.source_vars[b['id']].get())} 5.5e/2024, {sum(1 for b in self.books_ub if self.source_vars[b['id']].get())} Universes Beyond/HB) — Newest printing supersedes older reprints.")
        self.db = PersonaDatabase(active)
        if hasattr(self, "cb_species"): self.cb_species.configure(values=self.db.species_list)
        if hasattr(self, "cb_bg"): self.cb_bg.configure(values=["Custom Background (2024 DMG)"] + self.db.backgrounds_list)
        if hasattr(self, "cb_class"): self.cb_class.configure(values=self.db.classes)
        if hasattr(self, "feat_combos"):
            for t, cb in self.feat_combos.items(): cb.configure(values=[""] + sorted(r["Name"] for r in self.db.feats_by_tier[t]))
        if hasattr(self, "eq_combos"):
            for c in self.eq_combos: self.refresh_eq_dropdown(c)
        self.on_core_change()
    def _build_tab0_sources(self):
        root = ttk.Frame(self.tabs[0], padding=10); root.pack(fill="both", expand=True)
        self.lbl_src_summary = ttk.Label(root, text="", font=("Segoe UI", 9, "bold")); self.lbl_src_summary.pack(anchor="w", pady=(0, 8))
        panes = ttk.Frame(root); panes.pack(fill="both", expand=True)
        ub_col = ttk.Frame(panes)
        specs = [(panes, "5.0e / 2014 Sources", self.var_all_2014, "2014", self.books_2014, {"side": "left", "fill": "both", "expand": True, "padx": 6}), (panes, "5.5e / 2024 Sources", self.var_all_2024, "2024", self.books_2024, {"side": "left", "fill": "both", "expand": True, "padx": 6}), (ub_col, "Partnered, UB & UA (5.5e / 2024)", self.var_all_ub_2024, "ub24", self.books_ub_2024, {"side": "top", "fill": "both", "expand": True, "pady": (0, 4)}), (ub_col, "Partnered, UB & UA (5.0e / 2014)", self.var_all_ub_2014, "ub14", self.books_ub_2014, {"side": "top", "fill": "both", "expand": True, "pady": (4, 0)})]
        for parent, title, all_v, ed_k, blist, pk in specs:
            if parent is ub_col and not ub_col.winfo_ismapped(): ub_col.pack(side="left", fill="both", expand=True, padx=6)
            box = ttk.LabelFrame(parent, text=title, padding=8); box.pack(**pk)
            ttk.Checkbutton(box, text=f"Select All {title} ({len(blist)})", variable=all_v, command=lambda e=ed_k: self._on_toggle_all_edition(e)).pack(anchor="w", pady=(0, 4))
            ttk.Separator(box, orient="horizontal").pack(fill="x", pady=4)
            cv = tk.Canvas(box, highlightthickness=0); sb = ttk.Scrollbar(box, orient="vertical", command=cv.yview)
            inner = ttk.Frame(cv); inner.bind("<Configure>", lambda e, c=cv: c.configure(scrollregion=c.bbox("all")))
            cv.create_window((0, 0), window=inner, anchor="nw"); cv.configure(yscrollcommand=sb.set)
            cv.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
            if ed_k == "2024": self._inner_2024 = inner
            if ed_k == "ub24": self._inner_ub = inner
            for b in blist:
                yr = b["published"][:4] if b["published"] else ""
                ttk.Checkbutton(inner, text=f"[{b.get('abbr') or b['id']}] {b['name']}" + (f" ({yr})" if yr and yr not in b["name"] else ""), variable=self.source_vars[b["id"]], command=self._on_sources_changed).pack(anchor="w", pady=2)
        self._on_sources_changed()
    def _download_homebrew_bundles(self, cfg):
        import shutil, ssl, urllib.parse, urllib.request
        from pathlib import Path
        from sheet_engine import PARENT_DIR
        hb_dir = Path(PARENT_DIR) / "user_data" / "homebrew"; hb_dir.mkdir(parents=True, exist_ok=True)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))
        for raw_u in (cfg.get("homebrew_urls") or ["https://githubusercontent.com"]):
            u = raw_u.strip().split("?")[0]
            try:
                fn = "".join(c if c.isalnum() or c in "._-" else "_" for c in urllib.parse.unquote(u.split("/")[-1])) or "homebrew.json"
                with opener.open(urllib.request.Request(u, headers={"User-Agent": "PersonaSanctum"}), timeout=20) as r, open(hb_dir / fn, "wb") as o: shutil.copyfileobj(r, o)
            except Exception: pass

    def _build_tab1(self):
        root = ttk.Frame(self.tabs[1], padding=6); root.pack(fill="both", expand=True)
        for c in range(3): root.columnconfigure(c, weight=1, uniform="t2col")
        root.rowconfigure(0, weight=2, uniform="t2row"); root.rowconfigure(1, weight=3, uniform="t2row")

        id_box = ttk.LabelFrame(root, text="Identity", padding=6); id_box.grid(row=0, column=0, sticky="nsew", padx=(0, 4), pady=(0, 4))
        id_box.columnconfigure(1, weight=1); id_box.rowconfigure(4, weight=1)
        ttk.Label(id_box, text="Persona Name:").grid(row=0, column=0, sticky="w", pady=2)
        ttk.Entry(id_box, textvariable=self.var_name, width=28).grid(row=0, column=1, sticky="ew", pady=2)
        ttk.Label(id_box, text="Species:").grid(row=1, column=0, sticky="w", pady=2)
        self.cb_species = ttk.Combobox(id_box, textvariable=self.var_species, values=self.db.species_list, state="readonly", width=26)
        self.cb_species.grid(row=1, column=1, sticky="ew", pady=2); self.cb_species.bind("<<ComboboxSelected>>", lambda e: self.preview_core_selection())
        self.frm_species_sub = ttk.Frame(id_box); self.frm_species_sub.grid(row=2, column=0, columnspan=2, sticky="ew", pady=1)
        self.frm_species_profs = ttk.Frame(id_box); self.frm_species_profs.grid(row=3, column=0, columnspan=2, sticky="ew", pady=1)
        self.lbl_id_status = ttk.Label(id_box, text="Active Species: None", font=("Segoe UI", 8, "italic"), foreground="#555555")
        self.lbl_id_status.grid(row=5, column=0, columnspan=2, sticky="sw", pady=(2, 1))
        ttk.Button(id_box, text="Confirm Identity", command=self.confirm_identity_only).grid(row=6, column=0, columnspan=2, sticky="ew")

        sp_desc = ttk.LabelFrame(root, text="Species Description", padding=6); sp_desc.grid(row=0, column=1, sticky="nsew", padx=4, pady=(0, 4))
        self.core_img_labels = {}
        lbl_sp_im = ttk.Label(sp_desc, text="", anchor="center"); lbl_sp_im.pack(pady=(0, 3)); self.core_img_labels["species"] = lbl_sp_im
        self.txt_ref_sp = scrolledtext.ScrolledText(sp_desc, wrap="word", font=("Segoe UI", 9)); self.txt_ref_sp.pack(fill="both", expand=True)

        app_box = ttk.LabelFrame(root, text="Appearance", padding=6); app_box.grid(row=0, column=2, sticky="nsew", padx=(4, 0), pady=(0, 4))
        al_frm = ttk.Frame(app_box); al_frm.pack(fill="x", pady=(0, 3))
        ttk.Checkbutton(al_frm, text="Alignment:", variable=self.var_align_dd, command=self.toggle_bio_inputs).pack(side="left")
        self.cb_align = ttk.Combobox(al_frm, textvariable=self.var_align_choice, values=[""] + ALIGNMENTS, state="readonly", width=20)
        self.ent_align = ttk.Entry(al_frm, width=22); self.cb_align.pack(side="left", padx=4); self.cb_align.bind("<<ComboboxSelected>>", lambda e: self.refresh_reference_pane())
        self.txt_appear = tk.Text(app_box, width=28, height=7, wrap="word", font=("Consolas", 9)); self.txt_appear.pack(fill="both", expand=True)

        bg_box = ttk.LabelFrame(root, text="Background", padding=6); bg_box.grid(row=1, column=0, sticky="nsew", padx=(0, 4), pady=(4, 0))
        bg_box.columnconfigure(1, weight=1); bg_box.rowconfigure(2, weight=1)
        ttk.Label(bg_box, text="Background:").grid(row=0, column=0, sticky="w", pady=2)
        self.cb_bg = ttk.Combobox(bg_box, textvariable=self.var_bg, values=["Custom Background (2024 DMG)"] + self.db.backgrounds_list, state="readonly", width=26)
        self.cb_bg.grid(row=0, column=1, sticky="ew", pady=2); self.cb_bg.bind("<<ComboboxSelected>>", lambda e: self.preview_core_selection())
        self.frm_custom_bg = ttk.LabelFrame(bg_box, text="Custom Background (2024 DMG)", padding=5)
        self.frm_custom_bg.grid(row=1, column=0, columnspan=2, sticky="ew", pady=3)
        self.frm_custom_bg.grid_remove()
        origin_names = sorted(r["Name"] for r in self.db.feats_by_tier["Origin Feat"])
        self.lbl_custom_feat = ttk.Label(self.frm_custom_bg, text="Origin Feat:")
        self.lbl_custom_feat.grid(row=0, column=0, sticky="w")
        self.cb_custom_feat = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_feat, values=origin_names, state="readonly", width=26)
        self.cb_custom_feat.grid(row=0, column=1, sticky="w", padx=4)
        self.cb_custom_feat.bind("<<ComboboxSelected>>", lambda e: self.sync_origin_feat())
        asi_mode_frm = ttk.Frame(self.frm_custom_bg)
        asi_mode_frm.grid(row=1, column=0, columnspan=2, sticky="w", pady=(3, 1))
        ttk.Label(asi_mode_frm, text="Ability Increases:").pack(side="left")
        for am in ("+2 / +1", "+1 / +1 / +1"):
            ttk.Radiobutton(asi_mode_frm, text=am, variable=self.var_custom_asi_mode, value=am, command=self.on_custom_asi_change).pack(side="left", padx=4)
        self.lbl_casi1 = ttk.Label(self.frm_custom_bg, text="+2 Ability:")
        self.lbl_casi1.grid(row=2, column=0, sticky="w")
        self.cb_casi1 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_asi1, values=list(ABILITY_INDEX), state="readonly", width=16)
        self.cb_casi1.grid(row=2, column=1, sticky="w", padx=4, pady=1)
        self.cb_casi1.bind("<<ComboboxSelected>>", lambda e: self.on_custom_asi_change())
        ttk.Label(self.frm_custom_bg, text="+1 Ability:").grid(row=3, column=0, sticky="w")
        self.cb_casi2 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_asi2, values=list(ABILITY_INDEX), state="readonly", width=16)
        self.cb_casi2.grid(row=3, column=1, sticky="w", padx=4, pady=1)
        self.cb_casi2.bind("<<ComboboxSelected>>", lambda e: self.on_custom_asi_change())
        self.lbl_casi3 = ttk.Label(self.frm_custom_bg, text="+1 Ability:")
        self.cb_casi3 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_asi3, values=list(ABILITY_INDEX), state="readonly", width=16)
        self.cb_casi3.bind("<<ComboboxSelected>>", lambda e: self.on_custom_asi_change())
        all_skills_sorted = sorted(k.title() for k in SKILL_NAME_TO_CB)
        tools_2024 = [
            "Alchemist's Supplies", "Brewer's Supplies", "Calligrapher's Supplies", "Carpenter's Tools",
            "Cartographer's Tools", "Cobbler's Tools", "Cook's Utensils", "Disguise Kit", "Forgery Kit",
            "Gaming Set (Dice)", "Gaming Set (Dragonchess)", "Gaming Set (Playing Cards)", "Gaming Set (Three-Dragon Ante)",
            "Glassblower's Tools", "Herbalism Kit", "Jeweler's Tools", "Leatherworker's Tools", "Mason's Tools",
            "Musical Instrument (Bagpipes)", "Musical Instrument (Drum)", "Musical Instrument (Dulcimer)",
            "Musical Instrument (Flute)", "Musical Instrument (Horn)", "Musical Instrument (Lute)",
            "Musical Instrument (Lyre)", "Musical Instrument (Pan Flute)", "Musical Instrument (Shawm)", "Musical Instrument (Viol)",
            "Navigator's Tools", "Painter's Supplies", "Poisoner's Kit", "Potter's Tools",
            "Smith's Tools", "Thieves' Tools", "Tinker's Tools", "Weaver's Tools", "Woodcarver's Tools",
        ]
        self.lbl_csk1 = ttk.Label(self.frm_custom_bg, text="Skill #1:"); self.lbl_csk1.grid(row=5, column=0, sticky="w")
        self.cb_csk1 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_sk1, values=all_skills_sorted, state="readonly", width=24)
        self.cb_csk1.grid(row=5, column=1, sticky="w", padx=4, pady=1); self.cb_csk1.bind("<<ComboboxSelected>>", lambda e: self.on_custom_bg_skills_change())
        self.lbl_csk2 = ttk.Label(self.frm_custom_bg, text="Skill #2:"); self.lbl_csk2.grid(row=6, column=0, sticky="w")
        self.cb_csk2 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_sk2, values=all_skills_sorted, state="readonly", width=24)
        self.cb_csk2.grid(row=6, column=1, sticky="w", padx=4, pady=1); self.cb_csk2.bind("<<ComboboxSelected>>", lambda e: self.on_custom_bg_skills_change())
        self.lbl_ctool = ttk.Label(self.frm_custom_bg, text="Tool Prof:"); self.lbl_ctool.grid(row=7, column=0, sticky="w")
        self._all_custom_tools = list(tools_2024)
        self.cb_ctool = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_tool, values=tools_2024, state="readonly", width=24)
        self.cb_ctool.grid(row=7, column=1, sticky="w", padx=4, pady=1); self.cb_ctool.bind("<<ComboboxSelected>>", lambda e: (self._refresh_skill_dropdown_exclusions(), self.refresh_reference_pane()))
        self.frm_bg_profs = ttk.Frame(self.frm_custom_bg); self.frm_bg_profs.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(2, 0))

        lang_box = ttk.LabelFrame(bg_box, text="Languages (1 / 3 Known — Auto: Common)", padding=5)
        lang_box.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=3); self.lang_box = lang_box
        l_top = ttk.Frame(lang_box); l_top.pack(fill="x", pady=(0, 2))
        self.cb_lang_tab2 = ttk.Combobox(l_top, values=LANGUAGES_2024, state="readonly", width=18); self.cb_lang_tab2.pack(side="left", fill="x", expand=True, padx=(0, 4))
        ttk.Button(l_top, text="+ Add", width=6, command=self.add_language_tab2).pack(side="left", padx=2)
        ttk.Button(l_top, text="Remove", width=7, command=self.remove_language_tab2).pack(side="left")
        l_cust = ttk.Frame(lang_box); l_cust.pack(fill="x", pady=(0, 3)); ttk.Label(l_cust, text="Custom:").pack(side="left")
        self.var_custom_lang = tk.StringVar(); ent_cl = ttk.Entry(l_cust, textvariable=self.var_custom_lang, width=20); ent_cl.pack(side="left", fill="x", expand=True, padx=4)
        ent_cl.bind("<Return>", lambda e: self.add_custom_language())
        ttk.Button(l_cust, text="+ Add Custom", width=14, command=self.add_custom_language).pack(side="left")
        self.lst_langs_tab2 = tk.Listbox(lang_box, height=5, font=("Segoe UI", 9)); self.lst_langs_tab2.pack(fill="both", expand=True); self.lst_langs_tab2.insert("end", "Common")

        self.lbl_sb_status = ttk.Label(bg_box, text="Active Background: None", font=("Segoe UI", 8, "italic"), foreground="#555555")
        self.lbl_sb_status.grid(row=3, column=0, columnspan=2, sticky="w", pady=(2, 1))
        ttk.Button(bg_box, text="Confirm Background", command=self.confirm_background_only).grid(row=4, column=0, columnspan=2, sticky="ew")

        bg_desc = ttk.LabelFrame(root, text="Background Description", padding=6); bg_desc.grid(row=1, column=1, sticky="nsew", padx=4, pady=(4, 0))
        lbl_bg_im = ttk.Label(bg_desc, text="", anchor="center"); lbl_bg_im.pack(pady=(0, 3)); self.core_img_labels["background"] = lbl_bg_im
        self.txt_ref_bg = scrolledtext.ScrolledText(bg_desc, wrap="word", font=("Segoe UI", 9)); self.txt_ref_bg.pack(fill="both", expand=True)
        self.txt_ref_sb = self.txt_ref_bg

        bs_box = ttk.LabelFrame(root, text="Backstory & Personality", padding=6); bs_box.grid(row=1, column=2, sticky="nsew", padx=(4, 0), pady=(4, 0))
        self.txt_backstory = tk.Text(bs_box, width=36, height=15, wrap="word", font=("Consolas", 9)); self.txt_backstory.pack(fill="both", expand=True)

    def _build_tab2(self):
        root = ttk.Frame(self.tabs[2], padding=6); root.pack(fill="both", expand=True)
        root.columnconfigure(0, weight=1, uniform="t3col"); root.columnconfigure(1, weight=1, uniform="t3col")
        root.rowconfigure(0, weight=1, uniform="t3row"); root.rowconfigure(1, weight=1, uniform="t3row")

        c_box = ttk.LabelFrame(root, text="Class", padding=6); c_box.grid(row=0, column=0, sticky="nsew", padx=(0, 4), pady=(0, 4))
        c_box.columnconfigure(1, weight=1); c_box.rowconfigure(2, weight=1)
        ttk.Label(c_box, text="Class:").grid(row=0, column=0, sticky="w", pady=2)
        self.cb_class = ttk.Combobox(c_box, textvariable=self.var_class, values=self.db.classes, state="readonly", width=28)
        self.cb_class.grid(row=0, column=1, sticky="ew", pady=2)
        self.cb_class.bind("<<ComboboxSelected>>", lambda e: (setattr(self, "committed_class", self.var_class.get()), setattr(self, "committed_subclass", ""), self.preview_core_selection(class_changed=True)))
        ttk.Label(c_box, text="Level (1-20):").grid(row=1, column=0, sticky="w", pady=2)
        ttk.Spinbox(c_box, from_=1, to=20, textvariable=self.var_level, width=8, command=lambda: self.preview_core_selection(class_changed=False)).grid(row=1, column=1, sticky="w", pady=2)
        c_opt = ttk.LabelFrame(c_box, text="Class Feature Options", padding=4); c_opt.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=3)
        c_in = ttk.Frame(c_opt); c_in.pack(fill="both", expand=True)
        c_cv = tk.Canvas(c_in, height=130, highlightthickness=0); c_sb = ttk.Scrollbar(c_in, orient="vertical", command=c_cv.yview)
        self.frm_dynamic_choices = ttk.Frame(c_cv)
        self.frm_class_profs = ttk.Frame(self.frm_dynamic_choices); self.frm_class_profs.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 4))
        self.frm_dynamic_choices.bind("<Configure>", lambda e: c_cv.configure(scrollregion=c_cv.bbox("all")))
        c_cv.create_window((0, 0), window=self.frm_dynamic_choices, anchor="nw"); c_cv.configure(yscrollcommand=c_sb.set)
        c_cv.pack(side="left", fill="both", expand=True); c_sb.pack(side="right", fill="y")
        self.lbl_cls_status = ttk.Label(c_box, text="Active Class: None", font=("Segoe UI", 8, "italic"), foreground="#555555")
        self.lbl_cls_status.grid(row=3, column=0, columnspan=2, sticky="w", pady=(1, 1))
        ttk.Button(c_box, text="Confirm Class", command=self.confirm_class_only).grid(row=4, column=0, columnspan=2, sticky="ew")

        sc_box = ttk.LabelFrame(root, text="Subclass", padding=6); sc_box.grid(row=1, column=0, sticky="nsew", padx=(0, 4), pady=(4, 0))
        sc_box.columnconfigure(1, weight=1); sc_box.rowconfigure(1, weight=1)
        ttk.Label(sc_box, text="Subclass:").grid(row=0, column=0, sticky="w", pady=2)
        self.cb_subclass = ttk.Combobox(sc_box, textvariable=self.var_subclass, state="readonly", width=28)
        self.cb_subclass.grid(row=0, column=1, sticky="ew", pady=2)
        self.cb_subclass.bind("<<ComboboxSelected>>", lambda e: (setattr(self, "committed_subclass", self.var_subclass.get()), self.preview_core_selection(), self.refresh_combat_pane() if hasattr(self, "refresh_combat_pane") else None))
        sc_opt = ttk.LabelFrame(sc_box, text="Subclass Feature Options", padding=4); sc_opt.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=3)
        sc_in = ttk.Frame(sc_opt); sc_in.pack(fill="both", expand=True)
        sc_cv = tk.Canvas(sc_in, height=130, highlightthickness=0); sc_sb = ttk.Scrollbar(sc_in, orient="vertical", command=sc_cv.yview)
        self.frm_subclass_choices = ttk.Frame(sc_cv)
        self.frm_subclass_choices.bind("<Configure>", lambda e: sc_cv.configure(scrollregion=sc_cv.bbox("all")))
        sc_cv.create_window((0, 0), window=self.frm_subclass_choices, anchor="nw"); sc_cv.configure(yscrollcommand=sc_sb.set)
        sc_cv.pack(side="left", fill="both", expand=True); sc_sb.pack(side="right", fill="y")
        self.lbl_sub_status = ttk.Label(sc_box, text="Active Subclass: None", font=("Segoe UI", 8, "italic"), foreground="#555555")
        self.lbl_sub_status.grid(row=2, column=0, columnspan=2, sticky="w", pady=(1, 1))
        ttk.Button(sc_box, text="Confirm Subclass", command=self.confirm_subclass_only).grid(row=3, column=0, columnspan=2, sticky="ew")

        c_ref = ttk.LabelFrame(root, text="Class Reference", padding=6); c_ref.grid(row=0, column=1, sticky="nsew", padx=(4, 0), pady=(0, 4))
        lbl_cim = ttk.Label(c_ref, text="", anchor="center"); lbl_cim.pack(pady=(0, 3)); self.core_img_labels["class"] = lbl_cim
        self.txt_ref = scrolledtext.ScrolledText(c_ref, wrap="word", font=("Segoe UI", 9))
        self.txt_ref.bind("<<Modified>>", lambda e: (setattr(self, "_ref_user_edited", True), self.txt_ref.edit_modified(False)) if not getattr(self, "_ref_updating", False) and self.txt_ref.edit_modified() else None)
        self.txt_ref.pack(fill="both", expand=True)

        sc_ref = ttk.LabelFrame(root, text="Subclass Reference", padding=6); sc_ref.grid(row=1, column=1, sticky="nsew", padx=(4, 0), pady=(4, 0))
        lbl_scim = ttk.Label(sc_ref, text="", anchor="center"); lbl_scim.pack(pady=(0, 3)); self.core_img_labels["subclass"] = lbl_scim
        self.txt_ref_sub = scrolledtext.ScrolledText(sc_ref, wrap="word", font=("Segoe UI", 9)); self.txt_ref_sub.pack(fill="both", expand=True)
        for txt_w in (self.txt_ref, self.txt_ref_sub, self.txt_ref_sp, self.txt_ref_bg):
            for tg, kw in [("hdr", dict(font=("Segoe UI", 9, "bold"), foreground="#1a3c6e", spacing1=6, spacing3=2)), ("fluff", dict(lmargin1=0, lmargin2=0, font=("Segoe UI", 9, "italic"), foreground="#444444", spacing3=3)), ("core", dict(lmargin1=0, lmargin2=10, spacing1=1, spacing3=1)), ("feat", dict(lmargin1=0, lmargin2=6, spacing1=2, spacing3=1)), ("para", dict(lmargin1=6, lmargin2=6, spacing1=0, spacing3=1)), ("sub", dict(lmargin1=10, lmargin2=15, spacing1=1, spacing3=1)), ("subsub", dict(lmargin1=20, lmargin2=27, spacing1=1, spacing3=1)), ("tbl", dict(font=("Consolas", 8), lmargin1=10, lmargin2=10, spacing1=0, spacing3=0))]:
                txt_w.tag_configure(tg, **kw)
    def _build_tab3(self):
        frm = ttk.Frame(self.tabs[3], padding=6); frm.pack(fill="both", expand=True)
        frm.columnconfigure(0, weight=1, uniform="t4col"); frm.columnconfigure(1, weight=1, uniform="t4col")
        frm.rowconfigure(0, weight=0); frm.rowconfigure(1, weight=0); frm.rowconfigure(2, weight=1)

        ab_box = ttk.LabelFrame(frm, text="Ability Scores & Vitals", padding=5); ab_box.grid(row=0, column=0, sticky="nsew", padx=(0, 4), pady=(0, 4))
        mode_row = ttk.Frame(ab_box); mode_row.pack(fill="x", pady=1)
        for m in ("Direct", "Point Buy (27)", "Standard Array", "4d6 Drop Low"):
            ttk.Radiobutton(mode_row, text=m, variable=self.var_score_mode, value=m, command=self.on_score_mode_change).pack(side="left", padx=3)
        self.btn_roll_pool = ttk.Button(mode_row, text="Roll 4d6 Drop Lowest", command=self.roll_4d6_pool)
        self.lbl_pb = ttk.Label(ab_box, text="Direct Entry: Enter base scores (3-20) directly.", font=("Segoe UI", 8)); self.lbl_pb.pack(anchor="w")
        self.rolled_pool, self.assign_vars = list((15, 14, 13, 12, 10, 8)), {ab: tk.StringVar(value="") for ab in ABILITY_INDEX}
        self.score_spins, self.assign_combos, self.final_score_lbls = {}, {}, {}
        grid_ab = ttk.Frame(ab_box); grid_ab.pack(fill="x", pady=2)
        for idx, ab in enumerate(ABILITY_INDEX):
            ttk.Label(grid_ab, text=ab[:3].upper(), font=("Segoe UI", 8, "bold")).grid(row=0, column=idx, padx=5)
            sp = ttk.Spinbox(grid_ab, from_=3, to=20, textvariable=self.score_vars[ab], width=4, command=self.on_direct_or_pb_spin); sp.grid(row=1, column=idx, padx=5)
            sp.bind("<FocusOut>", lambda e: self.on_direct_or_pb_spin()); sp.bind("<Return>", lambda e: self.on_direct_or_pb_spin()); self.score_spins[ab] = sp
            cb = ttk.Combobox(grid_ab, textvariable=self.assign_vars[ab], state="readonly", width=5); cb.grid(row=2, column=idx, padx=5, pady=1)
            cb.bind("<<ComboboxSelected>>", lambda e, a=ab: self.on_pool_assign(a)); cb.grid_remove(); cb._no_search = True; self.assign_combos[ab] = cb
            flbl = ttk.Label(grid_ab, text="10 (+0)", font=("Segoe UI", 8, "bold")); flbl.grid(row=3, column=idx, padx=5); self.final_score_lbls[ab] = flbl
        vit = ttk.Frame(ab_box); vit.pack(fill="x", pady=2)
        ttk.Label(vit, text="Max HP:").pack(side="left")
        ttk.Spinbox(vit, from_=1, to=999, textvariable=self.var_hp, width=5).pack(side="left", padx=2)
        ttk.Button(vit, text="Confirm HP", width=9, command=self.confirm_hp).pack(side="left", padx=1)
        ttk.Button(vit, text="Roll HP", width=7, command=self.roll_hit_die_hp).pack(side="left", padx=1)
        ttk.Button(vit, text="Lvl Up", width=6, command=self.level_up_hp).pack(side="left", padx=1)
        ttk.Button(vit, text="Avg HP", width=6, command=self.avg_hit_die_hp).pack(side="left", padx=1)
        vit2 = ttk.Frame(ab_box); vit2.pack(fill="x", pady=(0, 1))
        self.var_mage_armor_active = tk.BooleanVar(value=False); self._ma_slot_confirmed = False; self._ma_auto_applied = False
        self.chk_mage_armor = ttk.Checkbutton(vit2, text="Mage Armor (N/A)", variable=self.var_mage_armor_active, command=self.on_toggle_mage_armor, state="disabled"); self.chk_mage_armor.pack(side="left")
        self.lbl_hp_status = ttk.Label(vit2, text="", font=("Segoe UI", 8, "italic"), foreground="#0d652d"); self.lbl_hp_status.pack(side="left", padx=6)

        def_box = ttk.LabelFrame(frm, text="Combat Stats & Defenses", padding=5); def_box.grid(row=0, column=1, sticky="nsew", padx=(4, 0), pady=(0, 4))
        self.txt_defenses = tk.Text(def_box, height=6, wrap="word", font=("Consolas", 9), relief="flat", bg="#f8f9fa"); self.txt_defenses.pack(fill="both", expand=True)
        sk_frame = ttk.LabelFrame(frm, text="Saving Throws & Skills", padding=5); sk_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 4), pady=(0, 4))
        self.lbl_skill_rules = ttk.Label(sk_frame, text="Select Class & Background.", font=("Segoe UI", 8, "italic")); self.lbl_skill_rules.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 2))
        self.exp_vars, self.exp_checks = {cb: tk.BooleanVar(value=False) for _, (_, cb) in SKILL_DEFS.items() if cb not in SAVE_CBS}, {}
        saves_list = [(k, cb) for k, (_, cb) in SKILL_DEFS.items() if cb in SAVE_CBS]
        ab_ord = {a: i for i, a in enumerate(("Str", "Dex", "Con", "Int", "Wis", "Cha"))}
        skills_list = sorted([(k, cb) for k, (_, cb) in SKILL_DEFS.items() if cb not in SAVE_CBS], key=lambda it: (ab_ord.get(SKILL_LABELS[next(iter(it))].split("(")[-1].rstrip(")"), 9), SKILL_LABELS[next(iter(it))]))
        for r_i, (sk_key, cb_name) in enumerate(saves_list):
            chk = ttk.Checkbutton(sk_frame, text=SKILL_LABELS[sk_key].replace(" Save", ""), variable=self.prof_vars[cb_name], state="disabled"); chk.grid(row=r_i + 1, column=0, sticky="w", padx=(2, 4), pady=1); self.prof_checks[cb_name] = chk
        for idx, (sk_key, cb_name) in enumerate(skills_list):
            c_idx, r_i = divmod(idx, 6); cell = ttk.Frame(sk_frame); cell.grid(row=r_i + 1, column=c_idx + 1, sticky="w", padx=2, pady=1)
            chk = ttk.Checkbutton(cell, text=SKILL_LABELS[sk_key], variable=self.prof_vars[cb_name], command=self._rebuild_expertise_dropdowns); chk.pack(side="left")
            echk = ttk.Checkbutton(cell, text="Exp", variable=self.exp_vars[cb_name], state="disabled"); echk.pack(side="left", padx=(2, 0))
            self.prof_checks[cb_name], self.exp_checks[cb_name] = chk, echk
        prof_box = ttk.LabelFrame(frm, text="Proficiencies (Weapons, Armor & Tools)", padding=5); prof_box.grid(row=1, column=1, sticky="nsew", padx=(4, 0), pady=(0, 4))
        p_top = ttk.Frame(prof_box); p_top.pack(fill="x", pady=(0, 3))
        all_wt_opts = sorted(["Light Armor", "Medium Armor", "Heavy Armor", "Shields", "Simple Weapons", "Martial Weapons", "Alchemist's Supplies", "Brewer's Supplies", "Calligrapher's Supplies", "Carpenter's Tools", "Cartographer's Tools", "Cobbler's Tools", "Cook's Utensils", "Disguise Kit", "Forgery Kit", "Glassblower's Tools", "Herbalism Kit", "Jeweler's Tools", "Leatherworker's Tools", "Mason's Tools", "Navigator's Tools", "Painter's Supplies", "Poisoner's Kit", "Potter's Tools", "Smith's Tools", "Thieves' Tools", "Tinker's Tools", "Weaver's Tools", "Woodcarver's Tools", "Dice Set", "Dragonchess Set", "Playing Card Set", "Three-Dragon Ante Set", "Bagpipes", "Drum", "Dulcimer", "Flute", "Horn", "Lute", "Lyre", "Pan Flute", "Shawm", "Viol"])
        self.cb_wt_prof = ttk.Combobox(p_top, values=all_wt_opts, state="readonly", width=18); self.cb_wt_prof.pack(side="left", fill="x", expand=True, padx=(0, 4))
        ttk.Button(p_top, text="+ Add", width=6, command=self.add_wt_prof).pack(side="left", padx=2); ttk.Button(p_top, text="Remove", width=7, command=self.remove_wt_prof).pack(side="left")
        self.lst_wt_profs = tk.Listbox(prof_box, height=7, font=("Segoe UI", 9)); self.lst_wt_profs.pack(fill="both", expand=True)
        self.manual_wt_profs, self.removed_auto_wt_profs = [], set()
        cbt_row = ttk.Frame(frm); cbt_row.grid(row=2, column=0, columnspan=2, sticky="nsew")
        cbt_row.columnconfigure(0, weight=3, uniform="cbt"); cbt_row.columnconfigure(2, weight=2, uniform="cbt"); cbt_row.rowconfigure(0, weight=1)
        cbt_box = ttk.LabelFrame(cbt_row, text="Offensive Capabilities", padding=5); cbt_box.grid(row=0, column=0, sticky="nsew")
        cbt_top = ttk.Frame(cbt_box); cbt_top.pack(fill="x", pady=(0, 3))
        ttk.Label(cbt_top, text="Weapon Attack Ability:").pack(side="left")
        self.var_atk_stat = tk.StringVar(value="Auto (Class/Spell Rules)")
        cb_astat = ttk.Combobox(cbt_top, textvariable=self.var_atk_stat, values=["Auto (Class/Spell Rules)", "STR", "DEX", "INT", "WIS", "CHA"], state="readonly", width=23); cb_astat.pack(side="left", padx=6); cb_astat._no_search = True
        cb_astat.bind("<<ComboboxSelected>>", lambda e: self.refresh_combat_pane())
        self.lst_combat = tk.Listbox(cbt_box, height=13, width=54, font=("Consolas", 9), exportselection=False); self.lst_combat.pack(fill="both", expand=True)
        cbt_mid = ttk.Frame(cbt_row, padding=(6, 40)); cbt_mid.grid(row=0, column=1, sticky="ns")
        ttk.Button(cbt_mid, text="Add ->", width=10, command=self.add_selected_attack).pack(pady=4); ttk.Button(cbt_mid, text="<- Remove", width=10, command=self.remove_selected_attack).pack(pady=4)
        atk_box = ttk.LabelFrame(cbt_row, text="Sheet Attacks (Max 6)", padding=5); atk_box.grid(row=0, column=2, sticky="nsew")
        self.lst_selected_attacks = tk.Listbox(atk_box, height=13, width=36, font=("Consolas", 9), exportselection=False); self.lst_selected_attacks.pack(fill="both", expand=True)
        self.selected_attacks = []
    def _build_tab4(self):
        t4 = self.tabs[4]
        left, right = ttk.Frame(t4, padding=8), ttk.Frame(t4, padding=8)
        left.pack(side="left", fill="both", expand=True)
        right.pack(side="right", fill="both", expand=True)

        self.ft_frame = ttk.LabelFrame(left, text="Add Feats", padding=6)
        self.ft_frame.pack(fill="x", pady=(0, 6))
        self.ft_nb = ttk.Notebook(self.ft_frame)
        self.ft_nb.pack(fill="x")
        self.feat_vars, self.feat_combos, self.feat_btns, self.feat_tier_lbls = {}, {}, {}, {}
        self.selected_feats, self.feat_choice_vars, self._feat_skill_combos = [], {}, []
        for tier in ("Origin Feat", "General Feat", "Fighting Style Feat", "Epic Boon Feat"):
            sub_f = ttk.Frame(self.ft_nb, padding=6)
            self.ft_nb.add(sub_f, text=tier.replace(" Feat", ""))
            lbl = ttk.Label(sub_f, text=f"{tier}:"); lbl.pack(anchor="w", pady=(0, 3))
            row = ttk.Frame(sub_f); row.pack(fill="x")
            v = tk.StringVar(); self.feat_tier_lbls[tier], self.feat_vars[tier] = lbl, v
            cb = ttk.Combobox(row, textvariable=v, values=[""], state="readonly", width=34)
            cb.pack(side="left", fill="x", expand=True, padx=(0, 6))
            cb.bind("<<ComboboxSelected>>", lambda e, t=tier: self.show_feat_desc(self.feat_vars[t].get()))
            btn = ttk.Button(row, text="+ Add", width=8, command=lambda t=tier: self.add_feat(t)); btn.pack(side="left")
            self.feat_combos[tier], self.feat_btns[tier] = cb, btn

        sel_box = ttk.LabelFrame(left, text="Feats List", padding=6)
        sel_box.pack(fill="both", expand=True, pady=(4, 0))
        self.lst_feats = tk.Listbox(sel_box, height=8); self.lst_feats.pack(fill="both", expand=True)
        self.lst_feats.bind("<<ListboxSelect>>", lambda e: self.on_feat_list_select())
        ttk.Button(sel_box, text="Remove Selected Feat", command=self.remove_feat).pack(anchor="e", pady=(4, 0))
        self.frm_feat_choices = ttk.LabelFrame(right, text="Feat Options", padding=6)
        self.frm_feat_choices.pack(fill="x", pady=(0, 4))
        desc_box = ttk.LabelFrame(right, text="Feat Description", padding=6)
        desc_box.pack(fill="both", expand=True, pady=4)
        self.txt_feat_desc = scrolledtext.ScrolledText(desc_box, height=8, wrap="word", font=("Segoe UI", 9))
        self.txt_feat_desc.pack(fill="both", expand=True)

    def _build_tab5(self):
        left, right = ttk.Frame(self.tabs[5], padding=8), ttk.Frame(self.tabs[5], padding=8)





        left.pack(side="left", fill="both", expand=True)





        right.pack(side="right", fill="both", expand=True)





        top_eq = ttk.LabelFrame(left, text="Starting Equipment & Gold Wallet", padding=6)





        top_eq.pack(fill="x", pady=4)





        ttk.Checkbutton(top_eq, text="Populate Class Starting Equipment", variable=self.var_cls_start_eq, command=self.apply_starting_gear).pack(anchor="w")





        ttk.Checkbutton(top_eq, text="Populate Background Starting Equipment", variable=self.var_bg_start_eq, command=self.apply_starting_gear).pack(anchor="w")





        g_row = ttk.Frame(top_eq)





        g_row.pack(fill="x", pady=3)





        self.lbl_gold = ttk.Label(g_row, text="Gold Wallet: 100.00 GP", font=("Segoe UI", 9, "bold"))





        self.lbl_gold.pack(side="left")





        ttk.Label(g_row, text="Custom GP:").pack(side="left", padx=(12, 2))





        ttk.Entry(g_row, textvariable=self.var_gold_override, width=7).pack(side="left")





        ttk.Button(g_row, text="Set", command=self.recalc_gold).pack(side="left", padx=4)





        self.eq_combos, self.eq_var_rows, self.eq_var_combos, self.eq_add_btns = {}, {}, {}, {}
        mun_box = ttk.LabelFrame(left, text="Add Mundane Equipment", padding=5)
        mun_box.pack(fill="x", pady=3)
        for r_idx, cat in enumerate(["Armor", "Weapons", "Combat & Ammo", "Adventuring Gear", "Daily Life & Mounts"]):
            ttk.Label(mun_box, text=f"{cat}:", width=18).grid(row=r_idx, column=0, sticky="w", pady=2)
            cb = ttk.Combobox(mun_box, state="readonly", width=48)
            cb.grid(row=r_idx, column=1, padx=4, pady=2, sticky="ew")
            cb.bind("<<ComboboxSelected>>", lambda e, c=cat: self.on_eq_select(c))
            self.eq_combos[cat] = cb
            ttk.Button(mun_box, text="Add", width=6, command=lambda c=cat: self.add_equipment(c)).grid(row=r_idx, column=2, padx=2)
            self.refresh_eq_dropdown(cat)
        mag_box = ttk.LabelFrame(left, text="Add Magic Items", padding=5)
        mag_box.pack(fill="x", pady=3)
        flt = ttk.Frame(mag_box)
        flt.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 4))
        ttk.Label(flt, text="Search:").pack(side="left")
        self.var_magic_search = tk.StringVar()
        ent_ms = ttk.Entry(flt, textvariable=self.var_magic_search, width=18)
        ent_ms.pack(side="left", padx=(2, 8))
        ent_ms.bind("<KeyRelease>", lambda e: self._refresh_all_magic_dropdowns())
        ttk.Label(flt, text="Rarity:").pack(side="left")
        self.var_magic_rarity = tk.StringVar(value="All")
        cb_rar = ttk.Combobox(flt, textvariable=self.var_magic_rarity, values=["All", "Common", "Uncommon", "Rare", "Very Rare", "Legendary", "Artifact"], state="readonly", width=11)
        cb_rar.pack(side="left", padx=(2, 8))
        cb_rar.bind("<<ComboboxSelected>>", lambda e: self._refresh_all_magic_dropdowns())
        self.var_core_magic_only = tk.BooleanVar(value=False)
        ttk.Checkbutton(flt, text="Core Rules Only (PHB/DMG)", variable=self.var_core_magic_only, command=self._refresh_all_magic_dropdowns).pack(side="left")
        self.lbl_magic_hits = ttk.Label(mag_box, text="", font=("Segoe UI", 8, "italic"), foreground="#1a3c6e")
        self.lbl_magic_hits.grid(row=9, column=0, columnspan=3, sticky="w", pady=(2, 0))
        self.frm_evo_row = ttk.Frame(mag_box)
        ttk.Label(self.frm_evo_row, text="Evolving State:", width=18, foreground="#7b1fa2").pack(side="left")
        self.var_evo_state = tk.StringVar(value="Dormant")
        self.cb_evo_state = ttk.Combobox(self.frm_evo_row, textvariable=self.var_evo_state, values=["Dormant", "Awakened", "Exalted"], state="readonly", width=24)
        self.cb_evo_state.pack(side="left", padx=4)
        self.cb_evo_state.bind("<<ComboboxSelected>>", lambda e: self.on_eq_select(getattr(self, "_last_magic_cat", "Wondrous Items")))
        for idx_m, cat in enumerate(["Magic Armor", "Magic Weapons", "Wondrous Items", "Misc. Magic Items"]):
            r_main = 1 + idx_m * 2
            ttk.Label(mag_box, text=f"{cat}:", width=18).grid(row=r_main, column=0, sticky="w", pady=2)
            cb = ttk.Combobox(mag_box, state="readonly", width=48)
            cb.grid(row=r_main, column=1, padx=4, pady=2, sticky="ew")
            cb.bind("<<ComboboxSelected>>", lambda e, c=cat: self.on_eq_select(c))
            self.eq_combos[cat] = cb
            btn_add = ttk.Button(mag_box, text="Add", width=6, command=lambda c=cat: self.add_equipment(c))
            btn_add.grid(row=r_main, column=2, padx=2)
            lbl_sub = ttk.Label(mag_box, text="   ↳ Base Item:", width=18, foreground="#2c5aa0")
            sub_cb = ttk.Combobox(mag_box, state="readonly", width=48)
            self.eq_var_rows[cat] = (lbl_sub, sub_cb, r_main, r_main + 1)
            self.eq_var_combos[cat] = sub_cb
            self.eq_add_btns[cat] = btn_add
            self.refresh_eq_dropdown(cat)
        att_box = ttk.LabelFrame(left, text="Attunement Slots (Populated from Equipment List)", padding=6)





        att_box.pack(fill="x", pady=4)





        self.attune_combos = [ttk.Combobox(att_box, textvariable=self.attune_vars[i], state="readonly", width=36) for i in range(3)]





        for i, acb in enumerate(self.attune_combos):





            ttk.Label(att_box, text=f"Slot {i+1}:").grid(row=i, column=0, sticky="w", pady=2)





            acb.grid(row=i, column=1, padx=4, pady=2)
        desc_box, list_box = ttk.LabelFrame(right, text="Item Description", padding=6), ttk.LabelFrame(right, text="Persona Equipment List", padding=6)
        desc_box.pack(fill="both", expand=True, pady=(0, 4))
        list_box.pack(fill="both", expand=True, pady=(4, 0))
        self.lbl_eq_img = ttk.Label(desc_box, text="", anchor="center")
        self.txt_eq_desc, self.lst_equip = scrolledtext.ScrolledText(desc_box, height=11, wrap="word", font=("Segoe UI", 9)), tk.Listbox(list_box, height=11)
        self.txt_eq_desc.pack(fill="both", expand=True)





        self.lst_equip.pack(fill="both", expand=True)





        ttk.Button(list_box, text="Remove Selected Item", command=self.remove_equipment).pack(anchor="e", pady=4)











    def _build_tab6(self):
        left, right = ttk.Frame(self.tabs[6], padding=8), ttk.LabelFrame(self.tabs[6], text="Spell Description", padding=8)





        left.pack(side="left", fill="both", expand=True)





        right.pack(side="right", fill="both", expand=True, padx=6, pady=6)





        self.lbl_spell_img = ttk.Label(right, text="Select a spell to preview artwork", anchor="center")
        self.lbl_spell_img.pack(fill="x", pady=(0, 6))
        self.txt_spell_desc = scrolledtext.ScrolledText(right, wrap="word", font=("Segoe UI", 9))
        self.txt_spell_desc.pack(fill="both", expand=True)





        self.wiz_cap_box = ttk.LabelFrame(left, text="Wizard Capstone Spells (Spell Mastery & Signature Spells)", padding=6)
        self.wiz_cap_vars = {k: tk.StringVar() for k in ("sm1", "sm2", "sig1", "sig2")}
        self.wiz_cap_cbs = {}
        for r_w, (wk, wlbl) in enumerate([("sm1", "Spell Mastery (Lvl 1):"), ("sm2", "Spell Mastery (Lvl 2):"), ("sig1", "Signature Spell #1 (Lvl 3):"), ("sig2", "Signature Spell #2 (Lvl 3):")]):
            ttk.Label(self.wiz_cap_box, text=wlbl, width=22).grid(row=r_w, column=0, sticky="w", pady=1)
            wcb = ttk.Combobox(self.wiz_cap_box, textvariable=self.wiz_cap_vars[wk], state="readonly", width=26)
            wcb.grid(row=r_w, column=1, sticky="ew", padx=4, pady=1)
            wcb.bind("<<ComboboxSelected>>", lambda e, v=self.wiz_cap_vars[wk]: (self.show_spell_desc(v.get()), self.refresh_spell_list_ui()))
            self.wiz_cap_cbs[wk] = wcb
        self.wiz_cap_box.columnconfigure(1, weight=1)

        src_box = ttk.LabelFrame(left, text="Spells by Source (Species, Feats, Class & Subclass)", padding=6)





        src_box.pack(fill="x", pady=4)





        self.lbl_auto_spells = ttk.Label(src_box, text="Select Class & Level to filter unlocked class spells.", wraplength=520, justify="left")





        self.lbl_auto_spells.pack(anchor="w", pady=4)





        add_box = ttk.LabelFrame(left, text="Add Prepared / Known Spells (By Spell Level)", padding=6)
        add_box.pack(fill="both", expand=True, pady=4)
        self.lbl_spell_caps = ttk.Label(add_box, text="Cantrips: 0 / 0 | Prepared Spells: 0 / 0", font=("Segoe UI", 9, "bold"))
        self.lbl_spell_caps.pack(anchor="w", pady=(0, 4))
        lvl_grid = ttk.Frame(add_box)
        lvl_grid.pack(fill="x", pady=2)
        self.spell_lvl_cbs, self.spell_lvl_btns = {}, {}
        for sl in range(10):
            r, c = divmod(sl, 2)
            cell = ttk.Frame(lvl_grid)
            cell.grid(row=r, column=c, sticky="ew", padx=(0, 8), pady=2)
            lvl_grid.columnconfigure(c, weight=1)
            ttk.Label(cell, text=("Cantrip:" if sl == 0 else f"Lvl {sl}:"), width=7).pack(side="left")
            cb = ttk.Combobox(cell, state="readonly", width=22)
            cb.pack(side="left", fill="x", expand=True, padx=(2, 3))
            cb.bind("<<ComboboxSelected>>", lambda e, s_lvl=sl: self.show_spell_desc(self.spell_lvl_cbs[s_lvl].get()))
            btn = ttk.Button(cell, text="+", width=3, command=lambda s_lvl=sl: self.add_spell(s_lvl))
            btn.pack(side="left")
            self.spell_lvl_cbs[sl], self.spell_lvl_btns[sl] = cb, btn
        self.lst_spells = tk.Listbox(add_box, height=11)
        self.lst_spells.pack(fill="both", expand=True, pady=4)
        self.lst_spells.bind("<<ListboxSelect>>", lambda e: self.on_spell_list_select())





        ttk.Button(add_box, text="Remove Selected Spell", command=self.remove_spell).pack(anchor="e")











    def _build_tab7(self):
        self._preview_zoom = 1.0
        top = ttk.Frame(self.tabs[7], padding=6)
        top.pack(fill="x")
        ttk.Button(top, text="Render Preview", command=self.refresh_preview).pack(side="left", padx=4)
        ttk.Button(top, text="Zoom In (+)", command=lambda: self._zoom_preview(1.25)).pack(side="left", padx=2)
        ttk.Button(top, text="Zoom Out (-)", command=lambda: self._zoom_preview(0.8)).pack(side="left", padx=2)
        ttk.Button(top, text="Fit Width", command=lambda: self._zoom_preview(0.0)).pack(side="left", padx=2)
        ttk.Button(top, text="Pop Out Preview Window", command=self.popout_preview).pack(side="left", padx=6)
        ttk.Button(top, text="Load Persona (.pdf / .json)", command=self.load_persona_file).pack(side="right", padx=4)
        wrap = ttk.Frame(self.tabs[7])
        wrap.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.preview_canvas = tk.Canvas(wrap, bg="#2b2b2b", highlightthickness=0)
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.preview_canvas.yview)
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=self.preview_canvas.xview)
        self.preview_canvas.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y"); hsb.pack(side="bottom", fill="x")
        self.preview_canvas.pack(side="left", fill="both", expand=True)
        self.preview_canvas.bind("<MouseWheel>", lambda e: self.preview_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

    def _zoom_preview(self, factor):
        self._preview_zoom = 1.0 if factor == 0.0 else max(0.5, min(2.5, getattr(self, "_preview_zoom", 1.0) * factor))
        self.refresh_preview()

    def get_wildshape_statblocks(self):
        if not hasattr(self.db, "format_wildshape_statblock"):
            return []
        cls_name = self.var_class.get()
        sub_name = self.var_subclass.get()
        lvl = int(self.var_level.get())
        pb = 2 + (lvl - 1) // 4
        bg_bonuses = self._custom_bg_asi_bonuses() if hasattr(self, "_custom_bg_asi_bonuses") else {}
        ft_bonuses = self._feat_asi_bonuses() if hasattr(self, "_feat_asi_bonuses") else {}
        full_map = {
            "STR": "Strength", "DEX": "Dexterity", "CON": "Constitution",
            "INT": "Intelligence", "WIS": "Wisdom", "CHA": "Charisma"
        }
        d_scores = {}
        for short_ab, full_ab in full_map.items():
            try:
                base_val = int(float(self.score_vars[full_ab].get()))
            except Exception:
                base_val = 10
            d_scores[short_ab] = min(30, base_val + int(bg_bonuses.get(full_ab, 0)) + int(ft_bonuses.get(full_ab, 0)))
        d_skills = {k.lower() for k, v in getattr(self, "prof_vars", {}).items() if v.get()}
        out = []
        for fk, fvar in getattr(self, "class_subchoice_vars", {}).items():
            if fk.startswith("Wild Shape Form #") and fvar.get().strip():
                sb = self.db.format_wildshape_statblock(fvar.get().strip(), cls_name, sub_name, lvl, d_scores, d_skills, pb, druid_hp=int((int(self.tk.globalgetvar(self.var_hp._name) or 10))))
                if sb:
                    out.append(sb)
        return out

    def refresh_reference_pane(self):
        if getattr(self, "_ref_after_id", None):
            try:
                self.after_cancel(self._ref_after_id)
            except Exception:
                pass
        self._ref_after_id = self.after(40, self._do_refresh_reference_pane)

    def _format_bullets(self, text, is_top=True):
        out, tbl_buf, bul_buf = [], [], []
        cls_cur = self.var_class.get()
        def _repl_table_ref(m):
            col_name = (m.group(1) or "").strip()
            prog = self.db.get_class_table_progression(cls_cur, col_name) if hasattr(self.db, "get_class_table_progression") else ""
            return f"({prog})" if prog else m.group(0)
        def _clean_str(s):
            s = re.sub(
                r",?\s*as shown in the\s+([^.,;]+?)\s+column of the\s+[^.,;]+?\s+table",
                lambda m: f" ({self.db.get_class_table_progression(cls_cur, m.group(1).strip())})" if (hasattr(self.db, "get_class_table_progression") and self.db.get_class_table_progression(cls_cur, m.group(1).strip())) else m.group(0),
                s,
                flags=re.I,
            )
            s = re.sub(r"(?:level|lvl)\s*(?:\([^)]+\))?\s*=\s*0\s*\|\s*class\s*=\s*([A-Za-z]+)", r"\1 cantrips", s, flags=re.I)
            s = re.sub(r"(?:level|lvl)\s*(?:\([^)]+\))?\s*=\s*(\d+)\s*\|\s*class\s*=\s*([A-Za-z]+)", r"level \1 \2 spells", s, flags=re.I)
            s = re.sub(r"\bclass\s*=\s*([A-Za-z]+)", r"\1 spells", s, flags=re.I)
            s = re.sub(r"source=[^\n]*?rarity=common[^\n]*?(?:!cursed\*|Varies)", "Permanent Common Magic Item", s, flags=re.I)
            s = re.sub(r"source=[^\n]*?rarity=(uncommon|rare)[^\n]*?(?:!cursed\*|Varies)", lambda m: f"{m.group(1).title()} Wondrous Item", s, flags=re.I)
            return s.strip()
        def _emit_item_grid(items):
            if not items: return
            short_it = [x for x in items if len(x) <= 22]
            long_it = [x for x in items if len(x) > 22]
            out.append(("tbl", ""))
            if short_it:
                cw = max(18, min(25, max(len(x) for x in short_it) + 3))
                for i in range(0, len(short_it), 4):
                    out.append(("tbl", "".join(f"-{x}".ljust(cw) for x in short_it[i:i+4]).rstrip()))
            if long_it:
                cw2 = max(28, max(len(x) for x in long_it) + 3)
                for i in range(0, len(long_it), 2):
                    out.append(("tbl", "".join(f"-{x}".ljust(cw2) for x in long_it[i:i+2]).rstrip()))
            out.append(("tbl", ""))
        def _flush_bul():
            if not bul_buf: return
            if len(bul_buf) >= 10 and all(":" not in x and len(x) <= 28 for x in bul_buf):
                _emit_item_grid(bul_buf)
            else:
                for b in bul_buf: out.append(("sub", f"-{b}"))
            bul_buf.clear()
        def _flush_tbl():
            if not tbl_buf: return
            rows = [[c.strip().lstrip("-•* ") for c in r.split("|")] for r in tbl_buf]
            hdr = " ".join(next(iter(rows), [])).lower()
            is_item_tbl = any(k in hdr for k in ("magic item", "attunement", "object", "tinker")) or (len(rows) > 1 and len(next(iter(rows), [])) <= 2 and all(len(r) <= 2 or r[-1].lower() in ("yes", "no", "varies", "") for r in rows))
            if is_item_tbl and len(rows) >= 10:
                items = [next(iter(r), "").lstrip("-•* ") for r in rows[1:] if next(iter(r), "") and next(iter(r), "").lower() not in ("yes", "no", "varies", "attunement", "magic item", "item", "object") and not re.match(r"^(?:artificer level|level)\s+\d+", next(iter(r), ""), re.I)]
                _emit_item_grid(items)
            else:
                out.append(("tbl", ""))
                widths = [max((len(r[i]) if i < len(r) else 0) for r in rows) for i in range(max(len(r) for r in rows))]
                for r in rows:
                    out.append(("tbl", " | ".join((r[i] if i < len(r) else "").ljust(widths[i]) for i in range(len(widths)))))
                out.append(("tbl", ""))
            tbl_buf.clear()
        in_sub = False
        _lead_phrases = (
            "you have ", "you gain ", "you know ", "you can ", "you learn ",
            "you are ", "you count ", "you also ", "when you ", "while you ",
            "if you ", "as a ", "as an ", "once per ", "at level "
        )
        for idx, raw_ln in enumerate((text or "").splitlines()):
            ln = _clean_str(raw_ln)
            if not ln: continue
            if raw_ln.strip().startswith(("• ", "- ", "* ")) and "|" not in ln:
                _flush_tbl()
                bul_buf.append(ln.lstrip("-•* ")); in_sub = True; continue
            _flush_bul()
            if "|" in ln and not ln.startswith(("•", "~", "===")):
                tbl_buf.append(ln); continue
            _flush_tbl()
            low_ln = ln.lower()
            m_dot_hdr = re.match(r"^([A-Z][A-Za-z0-9'\- ]{1,32})\.\s+(.*)$", ln)
            if idx == 0 and is_top:
                out.append(("feat", f"•{ln}")); in_sub = True
            elif ":" in ln and len(ln.partition(":")) <= 36 and not ln.startswith("==="):
                out.append(("feat", f"•{ln}") if not is_top else ("sub", f"-{ln}"))
                in_sub = True
            elif not is_top and m_dot_hdr and not any(low_ln.startswith(p) for p in _lead_phrases):
                out.append(("feat", f"•{m_dot_hdr.group(1)}: {m_dot_hdr.group(2)}"))
                in_sub = True
            elif any(low_ln.startswith(p) for p in _lead_phrases):
                out.append(("sub", f"-{ln}") if not in_sub else ("subsub", f"~{ln}"))
                in_sub = True
            else:
                out.append(("subsub" if in_sub else "para", f"~{ln}" if in_sub else ln))
        _flush_bul(); _flush_tbl()
        return out

    def _do_refresh_reference_pane(self):
        self._ref_after_id = None
        cls_name, lvl, cmode = self.var_class.get(), self.var_level.get(), self.var_condense.get()
        if hasattr(self, "core_img_labels"):
            for k_im, cat_im, val_im in [("species", "species", self.var_species.get()), ("background", "background", self.var_bg.get()), ("class", "class", cls_name), ("subclass", "subclass", self.var_subclass.get() if lvl >= 3 else "")]:
                lbl_w = self.core_img_labels.get(k_im)
                if not lbl_w: continue
                self._set_preview_image(lbl_w, cat_im, val_im, 140, 120, "")
                if lbl_w.cget("text") == "":
                    if not lbl_w.winfo_ismapped(): lbl_w.pack(before=lbl_w.master.winfo_children()[-1], pady=(0, 4))
                else:
                    lbl_w.pack_forget()
        self._ref_updating = True
        self.txt_ref.delete("1.0", "end")
        if hasattr(self, "txt_ref_sp"): self.txt_ref_sp.delete("1.0", "end")
        if hasattr(self, "txt_ref_bg"): self.txt_ref_bg.delete("1.0", "end")
        sb_target = getattr(self, "txt_ref_bg", self.txt_ref)
        def _txt(r):
            if cmode == "Max Shorthand":
                from sheet_engine import pick_condensed_text
                return pick_condensed_text(r, "Max Shorthand")
            return format_reference_text(r, cmode)
        sp, bg = self.var_species.get(), self.var_bg.get()
        for kind, lbl, key in [("species", "Species", sp)] + ([] if bg == "Custom Background (2024 DMG)" else [("background", "Background", bg)]):
            row = next((r for r in self.db.sb_cond if r.get("Name", "").strip().lower() == key.lower()), None)
            if row:
                (self.txt_ref_sp if kind == "species" and hasattr(self, "txt_ref_sp") else sb_target).insert("end", f"=== {lbl}: {key} ===\n", "hdr")
                fluff = self.db.get_fluff_text(kind, key)
                if cmode == "Full Text" and fluff: (self.txt_ref_sp if kind == "species" and hasattr(self, "txt_ref_sp") else sb_target).insert("end", f"{fluff}\n", "fluff")
                body = _txt(row)
                if fluff and body.lower().startswith(fluff[:60].lower()):
                    idx_cut = body.find("\n\n")
                    body = body[idx_cut+2:].strip() if idx_cut != -1 else body[len(fluff):].strip()
                tgt_sb = self.txt_ref_sp if (kind == "species" and hasattr(self, "txt_ref_sp")) else sb_target
                for tag, ln in self._format_bullets(body, is_top=False): tgt_sb.insert("end", ln + "\n", tag)
        if bg == "Custom Background (2024 DMG)":
            asi_s = f"{self.var_custom_asi1.get()} +1, {self.var_custom_asi2.get()} +1, {self.var_custom_asi3.get()} +1" if self.var_custom_asi_mode.get() == "+1 / +1 / +1" else f"{self.var_custom_asi1.get()} +2, {self.var_custom_asi2.get()} +1"
            sb_target.insert("end", "=== Background: Custom Background (2024 DMG) ===\n", "hdr")
            for ln in (f"Ability Scores: {asi_s}", f"Feat: {self.var_custom_feat.get() or 'None'}", f"Skills: {self.var_custom_sk1.get()}, {self.var_custom_sk2.get()}", f"Tool: {self.var_custom_tool.get()}"):
                sb_target.insert("end", f"•{ln}\n", "feat")
        if hasattr(self, "txt_ref_sub"): self.txt_ref_sub.delete("1.0", "end")
        if cls_name:
            self.txt_ref.insert("end", f"=== Class: {cls_name} ===\n", "hdr")
            if cmode == "Full Text" and self.db.get_fluff_text("class", cls_name):
                self.txt_ref.insert("end", self.db.get_fluff_text("class", cls_name) + "\n", "fluff")
            clean_c = re.sub(r"\s*\[[^\]]+\]$", "", cls_name).strip()
            cm_ref = self.db.class_meta.get(cls_name) or self.db.class_meta.get(clean_c, {})
            if cm_ref.get("core_traits"):
                for ln in cm_ref["core_traits"].splitlines():
                    if ln.strip(): self.txt_ref.insert("end", ln.strip() + "\n", "core")
        sub_target = getattr(self, "txt_ref_sub", self.txt_ref)
        if self.var_subclass.get() and lvl >= 3:
            sub_target.insert("end", f"=== Subclass: {self.var_subclass.get()} ===\n", "hdr")
            if cmode == "Full Text" and self.db.get_fluff_text("subclass", self.var_subclass.get()):
                sub_target.insert("end", self.db.get_fluff_text("subclass", self.var_subclass.get()) + "\n", "fluff")
        chosen_by_f = {}
        for lbl, var in self.dynamic_choice_vars.items():
            if var.get().strip(): chosen_by_f.setdefault(lbl.partition("] ")[-1].partition(" (#")[0].strip().lower(), []).append(var.get().strip())
        matched = set()
        cls_only_rows = self.db.get_auto_class_features(cls_name, "", lvl)
        cls_only_keys = {r["Name"].strip().lower() for r in cls_only_rows}
        for r in self.db.get_auto_class_features(cls_name, self.var_subclass.get(), lvl):
            fn, fk = r["Name"].strip(), r["Name"].strip().lower()
            tgt = self.txt_ref if fk in cls_only_keys else sub_target
            if fk in chosen_by_f:
                matched.add(fk)
                for p in chosen_by_f[fk]:
                    pr = self.db.get_choice_row(p)
                    for tag, ln in self._format_bullets(f"{fn} ({p}): {_txt(pr) if pr else ''}"): tgt.insert("end", ln + "\n", tag)
            else:
                for tag, ln in self._format_bullets(f"{fn}: {_txt(r)}"): tgt.insert("end", ln + "\n", tag)
        for lbl, var in self.dynamic_choice_vars.items():
            val, bf = var.get().strip(), lbl.partition("] ")[-1].partition(" (#")[0].strip().lower()
            if val and bf not in matched:
                sub_picks = [sv.get().strip() for sk, sv in getattr(self, "class_subchoice_vars", {}).items() if sk.startswith(f"{lbl}::") and sv.get().strip()]
                disp_title = f"{val} ({', '.join(sub_picks)})" if sub_picks else val
                base_it = self.db.equipment_lookup.get(sub_picks[0]) if sub_picks else None
                pr = self.db.get_choice_row(val)
                body_txt = _txt(pr) if pr else ""
                if base_it and base_it.get("original"):
                    it_desc = format_reference_text({"Original": base_it["original"], "Condensed": base_it["condensed"]}, cmode)
                    body_txt = f"{body_txt}\n{it_desc}".strip() if body_txt else it_desc
                for tag, ln in self._format_bullets(f"{disp_title}: {body_txt}"): self.txt_ref.insert("end", ln + "\n", tag)

        lvl_c = int(self.var_level.get() or 1)
        pb_c = 2 + (lvl_c - 1) // 4
        sc_c = {ab: min(30, int(self.tk.globalgetvar(self.score_vars[ab]._name) or 10) + self._custom_bg_asi_bonuses().get(ab, 0) + self._feat_asi_bonuses().get(ab, 0)) for ab in ABILITY_INDEX}
        ch_c = {v.get().strip().lower() for v in self.dynamic_choice_vars.values() if v.get().strip()}
        for pet_sb in (self.db.get_companion_statblocks(cls_name, self.var_subclass.get(), lvl_c, sc_c, pb_c, ch_c, {k.split("::", 1)[-1]: v.get() for k, v in getattr(self, "class_subchoice_vars", {}).items()}) if hasattr(self.db, "get_companion_statblocks") else []):
            sub_target.insert("end", pet_sb + "\n\n", "feat")
        for ws_sb in self.get_wildshape_statblocks():
            self.txt_ref.insert("end", ws_sb + "\n", "feat")
        self._ref_user_edited = False; self.txt_ref.edit_modified(False); self._ref_updating = False

    def rebuild_class_subchoices(self):
        if not hasattr(self, "frm_dynamic_choices"):
            return
        prev = {k: v.get() for k, v in getattr(self, "class_subchoice_vars", {}).items()}
        for w in list(self.frm_dynamic_choices.winfo_children()):
            if getattr(w, "_is_subchoice", False):
                w.destroy()
        self.class_subchoice_vars = {}

        parent_rows = {}
        cb_var_by_row = {}
        var_to_lbl = {str(v): lbl for lbl, v in self.dynamic_choice_vars.items()}
        for w in self.frm_dynamic_choices.winfo_children():
            if w is getattr(self, "frm_class_profs", None): continue
            r = int(w.grid_info().get("row", 0))
            parent_rows.setdefault(r, []).append(w)
            if isinstance(w, ttk.Combobox):
                tv = str(w.cget("textvariable"))
                if tv in var_to_lbl:
                    cb_var_by_row[r] = var_to_lbl[tv]

        ordered_parents = sorted(parent_rows.items(), key=lambda x: next(iter(x)))
        cur_row = 1
        for orig_r, widgets in ordered_parents:
            for w in widgets:
                w.grid_configure(row=cur_row)
            cur_row += 1
            parent_lbl = cb_var_by_row.get(orig_r)
            if parent_lbl:
                pval = self.dynamic_choice_vars[parent_lbl].get().strip()
                for sub in self.db.get_class_subchoices(pval):
                    fk = f"{parent_lbl}::{sub['key']}"
                    opts = [""] + sub["options"]
                    v = tk.StringVar(value=prev.get(fk, "") if prev.get(fk, "") in opts else "")
                    self.class_subchoice_vars[fk] = v
                    l = ttk.Label(self.frm_dynamic_choices, text=f"  {sub['label']}")
                    l._is_subchoice = True
                    l.grid(row=cur_row, column=0, sticky="w", pady=2, padx=(8, 8))
                    cb = ttk.Combobox(self.frm_dynamic_choices, textvariable=v, values=opts, state="readonly", width=24)
                    cb._is_subchoice = True
                    cb.grid(row=cur_row, column=1, sticky="w", pady=2)
                    cb.bind("<<ComboboxSelected>>", lambda e: self.on_class_subchoice_changed())
                    cur_row += 1

        cl_n, sl_n, lv_n = re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip().lower(), self.var_subclass.get().strip().lower(), int(self.var_level.get() or 1)
        pet_specs = []
        if cl_n == "ranger" and "beast master" in sl_n and lv_n >= 3:
            pet_specs.append(("pet::primal_companion", "  Primal Companion:", ["Beast of the Land", "Beast of the Sea", "Beast of the Sky"]))
        if cl_n == "artificer" and "artillerist" in sl_n and lv_n >= 3:
            pet_specs.append(("pet::eldritch_cannon", "  Eldritch Cannon:", ["Flamethrower", "Force Ballista", "Protector"]))
        for pk, plbl, popts in pet_specs:
            d_opt = next(iter(popts), "")
            pv = tk.StringVar(value=prev.get(pk, d_opt) if prev.get(pk, d_opt) in popts else d_opt)
            self.class_subchoice_vars[pk] = pv
            pl = ttk.Label(self.frm_dynamic_choices, text=plbl); pl._is_subchoice = True
            pl.grid(row=cur_row, column=0, sticky="w", pady=2, padx=(4, 4))
            pcb = ttk.Combobox(self.frm_dynamic_choices, textvariable=pv, values=[""] + popts, state="readonly", width=24); pcb._is_subchoice = True
            pcb.grid(row=cur_row, column=1, sticky="w", pady=2)
            pcb.bind("<<ComboboxSelected>>", lambda e: self.on_class_subchoice_changed())
            cur_row += 1
        if hasattr(self.db, "get_wildshape_options") and not any(k.startswith("Wild Shape Form #") for k in self.class_subchoice_vars):
            ws_slots, ws_opts = self.db.get_wildshape_options(self.var_class.get(), self.var_subclass.get(), self.var_level.get())
            if ws_slots > 0 and ws_opts:
                whdr = ttk.Label(self.frm_dynamic_choices, text="[Lvl 2] Wild Shape Forms:", font=("Segoe UI", 8, "bold"))
                whdr._is_subchoice = True
                whdr.grid(row=cur_row, column=0, columnspan=2, sticky="w", pady=(4, 1), padx=(2, 4))
                cur_row += 1
                for wi in range(1, ws_slots + 1):
                    wkey = f"Wild Shape Form #{wi}"
                    wv = tk.StringVar(value=prev.get(wkey, ""))
                    self.class_subchoice_vars[wkey] = wv
                    wl = ttk.Label(self.frm_dynamic_choices, text=f"  Form #{wi}:")
                    wl._is_subchoice = True
                    wl.grid(row=cur_row, column=0, sticky="w", pady=1, padx=(4, 4))
                    wcb = ttk.Combobox(self.frm_dynamic_choices, textvariable=wv, values=[""] + ws_opts, state="readonly", width=24)
                    wcb._is_subchoice = True
                    wcb.grid(row=cur_row, column=1, sticky="w", pady=1)
                    wcb.bind("<<ComboboxSelected>>", lambda e: self.on_class_subchoice_changed())
                    cur_row += 1
        self.on_class_subchoice_changed()


    def _sync_replicated_equipment(self):
        if not hasattr(self, "equip_cart"):
            return
        self.equip_cart = [it for it in self.equip_cart if not it.get("is_replicated")]
        for lbl, var in getattr(self, "dynamic_choice_vars", {}).items():
            if "replicate magic item" not in lbl.lower():
                continue
            plan = var.get().strip()
            if not plan:
                continue
            sub_picks_chk = [sv.get().strip() for sk, sv in getattr(self, "class_subchoice_vars", {}).items() if sk.startswith(f"{lbl}::") and sv.get().strip()]
            base_chk = next(iter(sub_picks_chk), "")
            if base_chk and any((not x.get("is_replicated")) and base_chk.lower() in x.get("name", "").lower() and ("+1" in x.get("name", "") or "+2" in x.get("name", "")) for x in self.equip_cart):
                continue
            sub_picks = [sv.get().strip() for sk, sv in getattr(self, "class_subchoice_vars", {}).items() if sk.startswith(f"{lbl}::") and sv.get().strip()]
            base_name = next(iter(sub_picks), "")
            disp = f"{plan} ({', '.join(sub_picks)})" if sub_picks else plan
            base_it = self.db.equipment_lookup.get(base_name) or self.db.equipment_lookup.get(plan) or {}
            cat = base_it.get("category") or ("Weapons" if any(k in plan.lower() for k in ("weapon", "returning", "repeating", "dazzling", "wraps")) else ("Armor" if any(k in plan.lower() for k in ("armor", "shield", "elven chain")) else "Wondrous Items"))
            tag = base_it.get("tag") or ("[Shield]" if "shield" in plan.lower() else "[Replicated]")
            bonus_tag = "+2" if "+2" in plan else ("+1" if any(k in plan.lower() for k in ("+1", "returning", "repeating", "dazzling")) else "")
            atk_name = f"{bonus_tag} {base_name}".strip() if (base_name and bonus_tag) else (base_name or plan)
            self.equip_cart.append({
                "name": atk_name, "category": cat, "tag": tag, "is_magic": True,
                "rarity": base_it.get("rarity", "Common"), "rarity_rank": 1, "cost_gp": 0.0,
                "attune": bool(base_it.get("attune")), "original": base_it.get("original", ""),
                "condensed": base_it.get("condensed", ""), "one_line": disp, "is_replicated": True,
            })
        if hasattr(self, "lst_equip"):
            self.lst_equip.delete(0, "end")
            for it in self.equip_cart:
                prefix = "[ ] " if it.get("is_replicated") else ""
                self.lst_equip.insert("end", prefix + it.get("one_line", it["name"]))
            self._sync_attunement_dropdowns()

    def on_class_subchoice_changed(self):


        for fk, var in getattr(self, "class_subchoice_vars", {}).items():


            val = var.get().strip()


            if "::scholar_exp" in fk and val.lower() in SKILL_NAME_TO_CB:


                self.prof_vars[SKILL_NAME_TO_CB[val.lower()]].set(True)


        for cat in ("Armor", "Weapons", "Magic Armor", "Magic Weapons"):


            if hasattr(self, "eq_combos") and cat in self.eq_combos:


                self.refresh_eq_dropdown(cat)


        self._sync_replicated_equipment()
        if hasattr(self, "refresh_combat_pane"): self.refresh_combat_pane()
        self.refresh_spell_list_ui()


        self._rebuild_species_bg_prof_widgets()
        if hasattr(self, "refresh_wt_prof_list"): self.refresh_wt_prof_list()
        if hasattr(self, "refresh_wt_prof_list"): self.refresh_wt_prof_list()
        self.refresh_reference_pane()





    def _class_subchoice_spells(self):


        out = {}


        for fk, var in getattr(self, "class_subchoice_vars", {}).items():


            val = var.get().strip()


            if val in self.db.spell_lookup:


                src = fk.split("::", 1).pop(0).split("] ", 1).pop(-1)


                out[val] = src


        return out





    def _get_equipment_proficiencies(self):


        cmeta = self.db.class_meta.get(self.var_class.get()) or self.db.class_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip(), {})


        arm_raw = " ".join(cmeta.get("armor_profs", []))


        wep_raw = " ".join(cmeta.get("weapon_profs", []))


        choices = {v.get().strip().lower() for v in self.dynamic_choice_vars.values() if v.get().strip()}


        feats = {v.get().strip().lower() for _, fn, _, _, _ in self._all_active_feat_entries() for v in (tk.StringVar(value=fn),) if v.get().strip()}


        sub = self.var_subclass.get().lower()


        arm = set()


        if "light" in arm_raw or "lightly armored" in feats:


            arm.add("[L]")


        if "medium" in arm_raw or "moderately armored" in feats or "warden" in choices or any(k in sub for k in ("valor", "hexblade", "battle smith", "armorer")):


            arm.update({"[L]", "[M]"})


        if "heavy" in arm_raw or "heavily armored" in feats or "protector" in choices or "war domain" in sub or "armorer" in sub:


            arm.update({"[L]", "[M]", "[H]"})


        if "shield" in arm_raw or "moderately armored" in feats or "warden" in choices or "protector" in choices or any(k in sub for k in ("valor", "war domain")):


            arm.add("[Shield]")


        wep_tags = set()
        wep_cond_props = set()
        wep_clean = re.sub(r"\{@filter\s+([^|]+)\|[^}]+\}", r"\1", wep_raw)
        wep_clean = re.sub(r"\{@item\s+([^|}]+)(?:\|[^}]+)?\}", r"\1", wep_clean)
        if "simple" in wep_clean:
            wep_tags.update({"[Simple]", "[Simple, Ranged]"})
        for m in re.finditer(r"martial weapons? (?:that have|with) the ([^.]+?) property", wep_clean):
            for p in ("finesse", "light", "heavy", "reach", "thrown", "two-handed", "versatile", "loading", "ammunition"):
                if p in m.group(1):
                    wep_cond_props.add(p)
        uncond_wep = re.sub(r"martial weapons? (?:that have|with) the [^.]+? property", "", wep_clean)
        if "martial" in uncond_wep or "weapon master" in feats or "protector" in choices or "warden" in choices or (int(self.var_level.get() or 1) >= 3 and any(k in sub for k in ("battle smith", "valor", "swords", "war domain", "bladesinger"))):
            wep_tags.update({"[Simple]", "[Simple, Ranged]", "[Martial]", "[Martial, Ranged]"})
        def _wep_ok(it):
            if not (wep_tags or wep_cond_props or wep_clean.strip()):
                return True
            if it["tag"] in wep_tags:
                return True
            if wep_cond_props and "Martial" in it["tag"]:
                props_txt = it.get("original", "").lower()
                if any(p in props_txt for p in wep_cond_props):
                    return True
            nm = it["name"].lower()
            return bool(nm and re.search(rf"\b{re.escape(nm)}s?\b", wep_clean))
        return arm, _wep_ok





    def on_dynamic_choice_selected(self, choice_name):


        self.rebuild_class_subchoices()





    def refresh_combat_pane(self):
        if not hasattr(self, "lst_combat"): return
        lvl = max(1, min(20, int(self.var_level.get() or 1)))
        pb = 2 + (lvl - 1) // 4
        cls_n = re.sub(r"\s*\[[^\]]+\]$", "", (getattr(self, "committed_class", "") or self.var_class.get())).strip()
        sub_n = re.sub(r"\s*\[[^\]]+\]$", "", (getattr(self, "committed_subclass", "") or self.var_subclass.get())).strip().lower()
        sp_full = self.var_species.get().strip()
        sp_n = re.sub(r"\s*\[[^\]]+\]$", "", sp_full).strip()
        sp_sub = self.var_species_sub.get().strip().lower()
        asi_b = {ab: self._custom_bg_asi_bonuses().get(ab, 0) + self._feat_asi_bonuses().get(ab, 0) for ab in ABILITY_INDEX}
        scores = {ab: min(20, int(self.tk.globalgetvar(self.score_vars[ab]._name) or 10) + asi_b.get(ab, 0)) for ab in ABILITY_INDEX}
        mods = {ab: (scores[ab] - 10) // 2 for ab in ABILITY_INDEX}
        feats_low = {fn.lower() for _, fn, _, _, _ in self._all_active_feat_entries()}
        choices_low = {v.get().strip().lower() for v in list(self.dynamic_choice_vars.values()) + list(getattr(self, "class_subchoice_vars", {}).values()) if v.get().strip()}
        attuned = {v.get().strip().lower() for v in getattr(self, "attune_vars", []) if v.get().strip()}
        item_b = sum(1 for k in ("ring of protection", "cloak of protection") if k in attuned)
        sp_ac = 1 if "warforged" in sp_n.lower() else 0
        armors = [it for it in self.equip_cart if it.get("category") == "Armor" and it.get("tag") != "[Shield]"]
        has_sh = any(it.get("tag") == "[Shield]" for it in self.equip_cart)
        sh_b = (2 + sum(int(m.group(1)) for it in self.equip_cart if it.get("tag") == "[Shield]" for m in [re.search(r"\+(\d)", it["name"])] if m)) if has_sh else 0
        all_sp_ac = {s.lower() for s in (self._class_granted_spells() + list(self._class_subchoice_spells().keys()) + self._species_granted_spells() + self._feat_granted_spells() + list(self.selected_spells) + [v.get().strip() for v in getattr(self, "wiz_cap_vars", {}).values() if v.get().strip()])}
        has_free_ma = (not armors) and ("armor of shadows" in choices_low or "mage armor" in {s.lower() for s in self._species_granted_spells()} or ("mage armor" in all_sp_ac and any("magic initiate" in fn for fn in feats_low)) or any("wand of mage armor" in it["name"].lower() for it in self.equip_cart))
        has_slot_ma = (not armors) and (not has_free_ma) and ("mage armor" in all_sp_ac)
        if hasattr(self, "chk_mage_armor"):
            if has_free_ma:
                self.chk_mage_armor.configure(text="Mage Armor Active (Free Cast)", state="normal")
                if not getattr(self, "_ma_auto_applied", False): self.var_mage_armor_active.set(True); self._ma_auto_applied = True
            elif has_slot_ma:
                self.chk_mage_armor.configure(text="Mage Armor Active (1st-Lvl Slot)", state="normal"); self._ma_auto_applied = False
            else:
                self.chk_mage_armor.configure(text="Mage Armor (N/A)", state="disabled"); self.var_mage_armor_active.set(False); self._ma_slot_confirmed = False; self._ma_auto_applied = False
        ma_on = bool(getattr(self, "var_mage_armor_active", None) and self.var_mage_armor_active.get() and (has_free_ma or has_slot_ma))
        self._ma_slot_spent = bool(ma_on and has_slot_ma and getattr(self, "_ma_slot_confirmed", False))
        ac2_val, ac2_lbl = "", ""
        if armors:
            best_ac, ac_src = 10 + mods["Dexterity"], ""
            for a in armors:
                m_ac, m_mg = re.search(r"Armor Class:\s*AC\s*(\d+)", a.get("original", "")), re.search(r"\+(\d)", a["name"])
                b_ac = (int(m_ac.group(1)) if m_ac else 11) + (int(m_mg.group(1)) if m_mg else 0)
                val = b_ac + mods["Dexterity"] if a["tag"] == "[L]" else (b_ac + min(2 + (1 if "medium armor master" in feats_low else 0), mods["Dexterity"]) if a["tag"] == "[M]" else b_ac)
                if val >= best_ac: best_ac, ac_src = val, a["name"]
            fs_d = 1 if ("defense" in feats_low or "defense" in choices_low) else 0
            ac_val, ac_src = best_ac + fs_d + item_b + sp_ac, f"{ac_src}{' + Defense' if fs_d else ''}{' + Integrated Protection' if sp_ac else ''}"
            if has_sh: ac2_val = ac_val + sh_b; ac2_lbl = f"AC2 (+Shield): {ac2_val}"
        else:
            cands = [(10 + mods["Dexterity"], "Unarmored")]
            if "tortle" in sp_n.lower(): cands.append((17, "Natural Armor (Tortle)"))
            if cls_n == "Barbarian": cands.append((10 + mods["Dexterity"] + mods["Constitution"], "Barbarian Unarmored"))
            if cls_n == "Monk" and not has_sh: cands.append((10 + mods["Dexterity"] + mods["Wisdom"], "Monk Unarmored"))
            if cls_n == "Sorcerer" and "draconic" in sub_n and lvl >= 3: cands.append((10 + mods["Dexterity"] + mods["Charisma"], "Draconic Resilience"))
            best_u, ac_src = max(cands, key=lambda x: x[0])
            base_u, ma_ac = best_u + item_b + sp_ac, 13 + mods["Dexterity"] + item_b + sp_ac
            if sp_ac: ac_src += " + Integrated Protection"
            if ma_on:
                ac_val, ac_src = max(base_u, ma_ac), f"Mage Armor ({'Free' if has_free_ma else '1st-Lvl Slot Dedicated'})"
                if has_sh: ac2_val = ac_val + sh_b; ac2_lbl = f"AC2 (Mage Armor + Shield): {ac2_val}"
            else:
                ac_val = base_u
                if has_sh and (has_free_ma or has_slot_ma) and ma_ac > base_u: ac2_val = ma_ac + sh_b; ac2_lbl = f"AC2 (Mage Armor + Shield): {ac2_val}"
                elif (has_free_ma or has_slot_ma) and ma_ac > base_u: ac2_val = ma_ac; ac2_lbl = f"AC2 (Mage Armor): {ac2_val}"
                elif has_sh: ac2_val = base_u + sh_b; ac2_lbl = f"AC2 (+Shield): {ac2_val}"
        if not ac2_val and not has_sh:
            if cls_n == "Wizard" and "bladesing" in sub_n and lvl >= 3 and not any(a["tag"] in ("[M]", "[H]") for a in armors):
                ac2_val = ac_val + max(1, mods["Intelligence"]); ac2_lbl = f"AC2 (Bladesong): {ac2_val}"
            elif cls_n == "Wizard" and "war magic" in sub_n and lvl >= 10 and not armors:
                ac2_val = ac_val + 2; ac2_lbl = f"AC2 (Durable Magic): {ac2_val}"
            elif cls_n == "Monk" and "kensei" in sub_n and lvl >= 3 and not armors:
                ac2_val = ac_val + 2; ac2_lbl = f"AC2 (Agile Parry): {ac2_val}"
        self._computed_ac1, self._computed_ac2 = ac_val, ac2_val
        init_b = mods["Dexterity"] + (pb if "alert" in feats_low else 0) + (mods["Charisma"] if "swashbuckler" in sub_n and lvl >= 3 else 0) + (mods["Wisdom"] if "gloom stalker" in sub_n and lvl >= 3 else 0)
        spd = (35 if (sp_n == "Goliath" or (sp_n == "Elf" and "wood" in sp_sub)) else 30) + (10 if "speedy" in feats_low else 0) + (10 if cls_n == "Barbarian" and lvl >= 5 and not any(a.get("tag") == "[H]" for a in armors) else 0)
        if cls_n == "Monk" and lvl >= 2 and not armors and not has_sh: spd += 10 + 5 * ((lvl - 2) // 4)
        senses, res, imm, advs = [], [], [], []
        if "warforged" in sp_n.lower(): res.append("Poison"); advs.append("Poisoned saves"); imm.extend(["Disease", "Magical Sleep"])
        if sp_n == "Dwarf": res.append("Poison"); advs.append("Poisoned saves")
        if sp_n == "Aasimar": res.extend(["Necrotic", "Radiant"])
        if sp_n == "Tiefling": res.append("Poison" if "abyssal" in sp_sub else ("Necrotic" if "chthonic" in sp_sub else "Fire"))
        if sp_n in ("Dwarf", "Orc") or (sp_n == "Elf" and "drow" in sp_sub): senses.append("Darkvision 120 ft.")
        elif sp_n in ("Elf", "Gnome", "Tiefling"): senses.append("Darkvision 60 ft.")
        if sp_n == "Elf": advs.append("Charmed saves")
        if sp_n == "Gnome": advs.append("Int/Wis/Cha magic saves")
        hd = int(self.db.class_meta.get(self.var_class.get(), {}).get("hd", 8))
        p_perc = 10 + mods["Wisdom"] + (pb if self.prof_vars.get("Proficiency18", tk.BooleanVar()).get() else 0) + (pb if getattr(self, "exp_vars", {}).get("Proficiency18", tk.BooleanVar()).get() else 0)
        lines = [f"AC1: {ac_val} ({ac_src}){('  |  ' + ac2_lbl) if ac2_lbl else ''}  |  HP: {getattr(self, 'committed_hp', int(self.tk.globalgetvar(self.var_hp._name) or 10))} ({lvl}d{hd})", f"Init: {init_b:+d}  |  PB: +{pb}  |  Speed: {spd} ft.  |  Passive Perc: {p_perc}", f"Senses: {', '.join(senses) or 'Normal'}  |  Resistances: {', '.join(dict.fromkeys(res)) or 'None'}  |  Immunities: {', '.join(dict.fromkeys(imm)) or 'None'}", f"Save Advantages: {', '.join(dict.fromkeys(advs + ([f'+{item_b} All Saves'] if item_b else []))) or 'None'}", "-" * 72, "ATTACKS & WEAPON RULES:"]
        has_pact = ("pact of the blade" in choices_low or "hexblade" in sub_n)
        is_bs = (cls_n == "Artificer" and "battle smith" in sub_n)
        all_sp_low = {s.lower() for s in (self._class_granted_spells() + list(self._class_subchoice_spells().keys()) + self._species_granted_spells() + self._feat_granted_spells() + list(self.selected_spells) + [v.get().strip() for v in getattr(self, "wiz_cap_vars", {}).values() if v.get().strip()])}
        has_shil = ("shillelagh" in all_sp_low) or ("druidic warrior" in choices_low)
        atk_ov = getattr(self, "var_atk_stat", None).get() if hasattr(self, "var_atk_stat") else "Auto (Class/Spell Rules)"
        ov_map = {"STR": ("STR", mods["Strength"]), "DEX": ("DEX", mods["Dexterity"]), "INT": ("INT", mods["Intelligence"]), "WIS": ("WIS", mods["Wisdom"]), "CHA": ("CHA", mods["Charisma"])}
        for w in [it for it in self.equip_cart if it.get("category") == "Weapons"]:
            ow = w.get("original", ""); is_r = "Ranged" in w.get("tag", ""); wn_low = w["name"].lower()
            if atk_ov in ov_map:
                albl, amod = ov_map[atk_ov]
            else:
                cabs = []
                if is_bs: cabs.append(("INT", mods["Intelligence"]))
                if has_pact: cabs.append(("CHA", mods["Charisma"]))
                if has_shil and any(k in wn_low for k in ("club", "quarterstaff")): cabs.append(("WIS", mods["Wisdom"]))
                if is_r or "finesse" in ow.lower(): cabs.append(("DEX", mods["Dexterity"]))
                if cls_n == "Monk" and not is_r and ("Simple" in w.get("tag", "") or ("Martial" in w.get("tag", "") and "light" in ow.lower())): cabs.append(("DEX", mods["Dexterity"]))
                if cls_n == "Monk" and "kensei" in sub_n and "heavy" not in ow.lower() and "special" not in ow.lower(): cabs.append(("DEX", mods["Dexterity"]))
                if not is_r: cabs.append(("STR", mods["Strength"]))
                albl, amod = max(cabs, key=lambda x: x[1])
            mag = int(m.group(1)) if (m := re.search(r"\+(\d)", w["name"])) else 0
            dmg = m2.group(1).strip() if (m2 := re.search(r"Damage:\s*([^\r\n]+)", ow)) else "1d6"
            if has_shil and any(k in wn_low for k in ("club", "quarterstaff")):
                sh_d = "1d8" if lvl < 5 else ("1d10" if lvl < 11 else ("1d12" if lvl < 17 else "2d6"))
                dmg = f"{sh_d} Force/Bludgeoning"
            wm_picks = {re.sub(r"\s*\([^)]+\)$", "", v.get().strip()).lower(): v.get().strip() for k, v in self.dynamic_choice_vars.items() if "weapon mastery" in k.lower() and v.get().strip()}
            base_w = re.sub(r"^\+\d+\s+|\s*\+\d+$", "", wn_low).strip()
            wm_desc = {"cleave": "Cleave (2nd target w/in 5 ft.)", "graze": f"Graze ({max(0, amod)} dmg on miss)", "nick": "Nick (Extra Light atk)", "push": "Push (Push 10 ft.)", "sap": "Sap (Disadv next atk)", "slow": "Slow (-10 ft. speed)", "topple": f"Topple (CON DC {8+pb+amod} or Prone)", "vex": "Vex (Adv next atk)"}
            wm_tag = ""
            if base_w in wm_picks:
                m_wp = re.search(r"\(([^)]+)\)$", wm_picks[base_w])
                if m_wp: wm_tag = f" | Mastery: {wm_desc.get(m_wp.group(1).strip().lower(), m_wp.group(1).strip())}"
            lines.append(f"  * {w['name']} [{albl}]: {pb + amod + mag:+d} to hit | {dmg} {amod + mag:+d}{wm_tag}")
        if cls_n == "Rogue" and "soulknife" in sub_n and lvl >= 3:
            sk_lbl, sk_mod = ov_map.get(atk_ov) or max([("STR", mods["Strength"]), ("DEX", mods["Dexterity"])], key=lambda x: x[1])
            lines.append(f"  * Psychic Blade [{sk_lbl}]: {pb + sk_mod:+d} to hit | 1d6 {sk_mod:+d} Psychic (Vex)")
        if cls_n == "Artificer" and "armorer" in sub_n and lvl >= 3:
            ar_lbl, ar_mod = ov_map.get(atk_ov) or max([("STR", mods["Strength"]), ("INT", mods["Intelligence"])], key=lambda x: x[1])
            lines.append(f"  * Thunder Gauntlets [{ar_lbl}]: {pb + ar_mod:+d} to hit | 1d8 {ar_mod:+d} Thunder")
            ll_lbl, ll_mod = ov_map.get(atk_ov) or max([("DEX", mods["Dexterity"]), ("INT", mods["Intelligence"])], key=lambda x: x[1])
            lines.append(f"  * Lightning Launcher [{ll_lbl}]: {pb + ll_mod:+d} to hit | 1d6 {ll_mod:+d} Lightning")
        u_ab, u_mod = max([("STR", mods["Strength"]), ("DEX", mods["Dexterity"])], key=lambda x: x[1]) if cls_n == "Monk" else ("STR", mods["Strength"])
        ma = "1d6" if lvl < 5 else ("1d8" if lvl < 11 else ("1d10" if lvl < 17 else "1d12"))
        lines.append(f"  * Unarmed Strike [{u_ab}]: {pb + u_mod:+d} to hit | {f'{ma} {u_mod:+d}' if cls_n == 'Monk' else max(1, 1 + u_mod)} Bludgeoning")
        sc = "Intelligence" if (cls_n in ("Artificer", "Wizard") or "eldritch knight" in sub_n or "arcane trickster" in sub_n) else ("Wisdom" if cls_n in ("Cleric", "Druid", "Ranger") else ("Charisma" if cls_n in ("Bard", "Paladin", "Sorcerer", "Warlock") else ""))
        if sc: lines.append(f"  * Spell Attack [{sc[:3].upper()}]: {pb + mods[sc]:+d} to hit | Spell Save DC: {8 + pb + mods[sc]}")
        c_ab = sc or "Intelligence"; c_mod = mods[c_ab]; c_dc, c_atk = 8 + pb + c_mod, pb + c_mod
        known_sp = list(dict.fromkeys(self._class_granted_spells() + list(self._class_subchoice_spells().keys()) + self._species_granted_spells() + self._feat_granted_spells() + list(self.selected_spells) + [v.get().strip() for v in getattr(self, "wiz_cap_vars", {}).values() if v.get().strip()]))
        cmult = 1 if lvl < 5 else (2 if lvl < 11 else (3 if lvl < 17 else 4))
        has_ab = any("agonizing blast" in v.get().strip().lower() for v in self.dynamic_choice_vars.values())
        ccants = []
        for sp_n in known_sp:
            sp_r = self.db.spell_lookup.get(sp_n) or {}
            if str(sp_r.get("Level", "")).strip() != "0": continue
            otxt = sp_r.get("Original") or ""; olow = otxt.lower()
            is_atk = ("spell attack" in olow) or ("attack roll" in olow)
            m_sv = re.search(r"(Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma)\s+saving\s+throw", otxt, re.I)
            if not (is_atk or m_sv): continue
            m_d = re.search(r"(\d+)d(\d+)\s+(Acid|Bludgeoning|Cold|Fire|Force|Lightning|Necrotic|Piercing|Poison|Psychic|Radiant|Slashing|Thunder)", otxt, re.I)
            dmg_s = (f"{cmult}x 1d10{f' {mods["Charisma"]:+d}' if has_ab else ''} Force" if sp_n.lower() == "eldritch blast" else (f"{cmult}d8 / {cmult}d12 Necrotic" if sp_n.lower() == "toll the dead" else f"{cmult}d{m_d.group(2)} {m_d.group(3).title()}")) if m_d else "Cantrip Effect"
            riders = {"ray of frost": "Slow (-10 ft. speed)", "shocking grasp": "No Reactions", "chill touch": "Can't regain HP", "mind sliver": "-1d4 next save", "vicious mockery": "Disadv next atk", "thorn whip": "Pull 10 ft.", "lightning lure": "Pull 10 ft.", "frostbite": "Disadv next wpn atk", "eldritch blast": "Push 10 ft. (Repelling)" if any("repelling blast" in v.get().strip().lower() for v in self.dynamic_choice_vars.values()) else "", "acid splash": "5-ft. splash", "thunderclap": "5-ft. emanation", "word of radiance": "5-ft. emanation"}
            r_sfx = f" | {riders[sp_n.lower()]}" if riders.get(sp_n.lower()) else ""
            ccants.append(f"  * {sp_n} [{c_ab[:3].upper()}]: {c_atk:+d} to hit | {dmg_s}{r_sfx}" if is_atk else f"  * {sp_n} [{m_sv.group(1)[:3].upper()} Save DC {c_dc}]: {dmg_s}{r_sfx}")
        if ccants: lines.append("COMBAT CANTRIPS:"); lines.extend(ccants)
        if hasattr(self, "txt_defenses"):
            self.txt_defenses.configure(state="normal")
            self.txt_defenses.delete("1.0", "end")
            def_lines = []
            for dl in lines[:4]:
                if "Senses:" in dl and "Resistances:" in dl:
                    for part in dl.split("  |  "): def_lines.append(part.strip())
                else:
                    def_lines.append(dl)
            self.txt_defenses.insert("1.0", "\n".join(def_lines))
            self.txt_defenses.configure(state="disabled")
        self.lst_combat.delete(0, "end")
        for ln in lines[5:]:
            if len(ln) > 66 and " | " in ln:
                p1, p2 = ln.rsplit(" | ", 1)
                self.lst_combat.insert("end", p1)
                self.lst_combat.insert("end", "    | " + p2)
            else:
                self.lst_combat.insert("end", ln)
        if hasattr(self, "refresh_wt_prof_list"): self.refresh_wt_prof_list()

    def refresh_final_scores(self):


        if not hasattr(self, "final_score_lbls"):


            return


        asi_b = {ab: self._custom_bg_asi_bonuses().get(ab, 0) + self._feat_asi_bonuses().get(ab, 0) for ab in ABILITY_INDEX}


        for ab in ABILITY_INDEX:


            try:


                base = int(self.tk.globalgetvar(self.score_vars[ab]._name) or 10)


            except Exception:


                base = 10


            bonus = asi_b.get(ab, 0)


            has_eb_asi = any(fk.startswith("sel_") and next((t for sid, _, t, _, _ in self._all_active_feat_entries() if sid == fk.split("::", 1)[0]), "") == "Epic Boon Feat" and "::asi_" in fk and v.get() == ab for fk, v in getattr(self, "feat_choice_vars", {}).items())
            final = min(30 if has_eb_asi else 20, base + bonus)


            mod = (final - 10) // 2


            mstr = f"+{mod}" if mod >= 0 else str(mod)


            bstr = f" (+{bonus} BG)" if bonus else ""


            self.final_score_lbls[ab].configure(text=f"Final: {final} ({mstr}){bstr}", foreground="#0b57d0" if bonus else "")
        if hasattr(self, "refresh_combat_pane"): self.refresh_combat_pane()
        if hasattr(self, "refresh_reference_pane"):
            self.refresh_reference_pane()





    def on_custom_asi_change(self):


        ab_list = list(self.cb_casi1.cget("values")) or list(ABILITY_INDEX)


        is_triple = (self.var_custom_asi_mode.get() == "+1 / +1 / +1")


        self.lbl_casi1.configure(text="+1 Ability:" if is_triple else "+2 Ability:")


        if is_triple:


            self.lbl_casi3.grid(row=4, column=0, sticky="w")


            self.cb_casi3.grid(row=4, column=1, sticky="w", padx=4, pady=1)


        else:


            self.lbl_casi3.grid_remove()


            self.cb_casi3.grid_remove()


        a1 = self.var_custom_asi1.get()


        if self.var_custom_asi2.get() == a1:


            self.var_custom_asi2.set(next(x for x in ab_list if x != a1))


        a2 = self.var_custom_asi2.get()


        if is_triple and self.var_custom_asi3.get() in (a1, a2):


            self.var_custom_asi3.set(next(x for x in ab_list if x not in (a1, a2)))


        self._refresh_feat_dropdowns()
        self.refresh_reference_pane()
        self.refresh_final_scores()

    def on_custom_bg_skills_change(self):
        if self.var_bg.get() != "Custom Background (2024 DMG)":
            return
        all_sk = sorted(k.title() for k in SKILL_NAME_TO_CB)
        s1 = self.var_custom_sk1.get()
        if self.var_custom_sk2.get() == s1:
            self.var_custom_sk2.set(next(x for x in all_sk if x != s1))
        prev_cl = {k: v.get() for k, v in self.class_prof_vars.items()}
        if getattr(self, "frm_class_profs", None) and self.frm_class_profs.winfo_exists():
            for w in self.frm_class_profs.winfo_children(): w.destroy()
            self.class_prof_vars = {}
            cmeta = self.db.class_meta.get(self.var_class.get(), {})
            cl_ch = [("cl_sk_" + str(i), c) for i, c in enumerate(cmeta.get("skill_choices", []))] + [("cl_tl_" + str(i), c) for i, c in enumerate(cmeta.get("tool_choices", []))]
            for r_i, (k, ch) in enumerate(cl_ch):
                opts = [""] + ch["options"]; v = tk.StringVar(value=prev_cl.get(k, "") if prev_cl.get(k, "") in opts else ""); self.class_prof_vars[k] = v
                ttk.Label(self.frm_class_profs, text=f"{ch['label'].replace('Skill Choice', 'Class Skill')}:").grid(row=r_i, column=0, sticky="w", pady=2)
                cb = ttk.Combobox(self.frm_class_profs, textvariable=v, values=opts, state="readonly", width=22); cb.grid(row=r_i, column=1, sticky="w", padx=4, pady=2)
                cb.bind("<<ComboboxSelected>>", lambda e: self._on_species_bg_prof_selected())
                (self._skill_choice_combos if "_sk_" in k else self._tool_choice_combos).append((cb, v, ch["options"]))
        self._on_species_bg_prof_selected()





    def _custom_bg_asi_bonuses(self):


        bg_sel = self.var_bg.get()


        if not bg_sel:


            return {}


        if bg_sel != "Custom Background (2024 DMG)" and not self.db.bg_meta.get(bg_sel, {}).get("abilities"):


            return {}


        if self.var_custom_asi_mode.get() == "+1 / +1 / +1":


            picks = {self.var_custom_asi1.get(), self.var_custom_asi2.get(), self.var_custom_asi3.get()}


            return {ab: 1 for ab in picks if ab in ABILITY_INDEX}


        bonuses = {}


        if self.var_custom_asi1.get() in ABILITY_INDEX:


            bonuses[self.var_custom_asi1.get()] = 2


        if self.var_custom_asi2.get() in ABILITY_INDEX and self.var_custom_asi2.get() != self.var_custom_asi1.get():


            bonuses[self.var_custom_asi2.get()] = 1


        return bonuses





    def sync_origin_feat(self):
        for i, (_, _, pre_sl) in enumerate(self._granted_origin_feats()):
            if pre_sl and hasattr(self, "feat_choice_vars"):
                self.feat_choice_vars[f"orig_{i}::spell_list"] = tk.StringVar(value=pre_sl)
        self._rebuild_feat_slots()
    def _calc_hp_params(self):
        cls_raw = self.var_class.get()
        cls_clean = re.sub(r"\s*\([^)]+\)$", "", cls_raw).strip()
        meta = self.db.class_meta.get(cls_raw) or self.db.class_meta.get(cls_clean) or {}
        hd = int(meta.get("hd", 8))
        lvl = int(self.var_level.get())
        try:
            base_con = int(float(self.score_vars["Constitution"].get()))
        except Exception:
            base_con = 10
        con_score = min(20, base_con + int(self._custom_bg_asi_bonuses().get("Constitution", 0)))
        con_mod = (con_score - 10) // 2
        bonus_per_lvl = 0
        chosen_feats = " ".join(v.get().strip().lower() for _, fn, _, _, _ in self._all_active_feat_entries() for v in (tk.StringVar(value=fn),) if v.get().strip())
        if "tough" in chosen_feats:
            bonus_per_lvl += 2
        if "dwarf" in self.var_species.get().lower():
            bonus_per_lvl += 1
        if "sorcerer" in cls_clean.lower() and "draconic" in self.var_subclass.get().lower() and lvl >= 3:
            bonus_per_lvl += 1
        return hd, lvl, con_mod, bonus_per_lvl

    def _recent_class_hd(self, fallback_hd):
        raw = self.var_class.get().strip()
        parts = [p.strip() for p in re.split(r"[/,|;]+", raw) if p.strip()]
        recent = re.sub(r"\s*(?:\[[^\]]+\]|\([^)]+\)|\d+)\s*$", "", parts[-1] if parts else raw).strip()
        meta = self.db.class_meta.get(recent) or next((v for k, v in self.db.class_meta.items() if k.lower().startswith(recent.lower())), {})
        return int(meta.get("hd", fallback_hd))

    def on_toggle_mage_armor(self):
        if self.var_mage_armor_active.get() and "1st-Lvl Slot" in self.chk_mage_armor.cget("text"):
            if not messagebox.askyesno("Dedicate 1st-Level Spell Slot", "Dedicate one 1st-level spell slot to keep Mage Armor active as your baseline AC1?\n\nYour printed sheet will show 1 fewer available 1st-level spell slot."):
                self.var_mage_armor_active.set(False); self._ma_slot_confirmed = False
            else:
                self._ma_slot_confirmed = True
        else:
            self._ma_slot_confirmed = False
        self.refresh_combat_pane()

    def confirm_hp(self):
        try: val = max(1, int(float(self.tk.globalgetvar(self.var_hp._name) or 10)))
        except Exception: val = 10
        cur_lvl = max(1, min(20, int(self.var_level.get() or 1)))
        self.var_hp.set(val); self.committed_hp = val; self._hp_rolled_lvl = cur_lvl
        if hasattr(self, "lbl_hp_status"): self.lbl_hp_status.configure(text=f"Confirmed (Lvl {cur_lvl}: {val})")
        if hasattr(self, "refresh_combat_pane"): self.refresh_combat_pane()

    def roll_hit_die_hp(self):
        hd, lvl, con_mod, bpl = self._calc_hp_params()
        self._hp_rolled_lvl = lvl
        self.var_hp.set(max(1, (hd + con_mod + bpl) + sum(max(1, random.randint(1, hd) + con_mod) + bpl for _ in range(lvl - 1)))); self.confirm_hp()

    def level_up_hp(self):
        hd, lvl, con_mod, bpl = self._calc_hp_params()
        prev = getattr(self, "_hp_rolled_lvl", 0)
        if prev < 1:
            if hasattr(self, "lbl_hp_status"): self.lbl_hp_status.configure(text="Confirm HP first")
            return
        if lvl <= prev:
            if hasattr(self, "lbl_hp_status"): self.lbl_hp_status.configure(text=f"Raise Level on Tab 2 first (Lvl {prev})")
            return
        r_hd = self._recent_class_hd(hd)
        self._hp_rolled_lvl = lvl
        self.var_hp.set(max(1, int(self.tk.globalgetvar(self.var_hp._name) or 10) + sum(max(1, random.randint(1, r_hd) + con_mod) + bpl for _ in range(lvl - prev)))); self.confirm_hp()

    def avg_hit_die_hp(self):
        hd, lvl, con_mod, bpl = self._calc_hp_params()
        self._hp_rolled_lvl = lvl
        self.var_hp.set(max(1, (hd + con_mod + bpl) + max(0, lvl - 1) * (max(1, (hd // 2) + 1 + con_mod) + bpl))); self.confirm_hp()











    def _set_preview_image(self, lbl_widget, kind, name, max_w=135, max_h=150, placeholder="No Image"):
        if not hasattr(self, "_img_refs"):
            self._img_refs = {}
        if not hasattr(self, "_img_cache"):
            self._img_cache = {}
        path = self.db.get_image_path(kind, name) if hasattr(self.db, "get_image_path") else None
        if not path:
            if self._img_refs.get(id(lbl_widget)) is not None:
                lbl_widget.configure(image="", text=placeholder)
                self._img_refs[id(lbl_widget)] = None
            return
        cache_key = (path, max_w, max_h)
        if self._img_refs.get(id(lbl_widget)) == cache_key:
            return
        try:
            tk_im = self._img_cache.get(cache_key)
            if tk_im is None:
                im = Image.open(path)
                im.thumbnail((max_w, max_h), Image.Resampling.BILINEAR)
                tk_im = ImageTk.PhotoImage(im)
                self._img_cache[cache_key] = tk_im
            self._img_refs[id(lbl_widget)] = cache_key
            lbl_widget.configure(image=tk_im, text="")
        except Exception:
            lbl_widget.configure(image="", text=placeholder)
            self._img_refs[id(lbl_widget)] = None

    def _get_species_meta(self, sp_label):
        if not hasattr(self.db, "species_meta"):
            return {}
        m_src = re.search(r"\[([^\]]+)\]$", sp_label.strip())
        src_k = m_src.group(1).strip().lower() if m_src else ""
        clean_k = re.sub(r"\s*\[[^\]]+\]$", "", sp_label).strip().lower()
        return self.db.species_meta.get((clean_k, src_k)) or self.db.species_meta.get((clean_k, ""), {})

    def _expertise_cap(self):
        cls_n = re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip()
        lvl = max(1, min(20, int(self.var_level.get() or 1)))
        cap = (2 if lvl >= 1 else 0) + (2 if lvl >= 6 else 0) if cls_n == "Rogue" else ((2 if lvl >= 2 else 0) + (2 if lvl >= 9 else 0) if cls_n == "Bard" else ((1 if lvl >= 2 else 0) + (2 if lvl >= 9 else 0) if cls_n == "Ranger" else 0))
        if any("skill expert" in v.get().strip().lower() for _, fn, _, _, _ in self._all_active_feat_entries() for v in (tk.StringVar(value=fn),)): cap += 1
        return cap

    def _on_expertise_selected(self):
        if not hasattr(self, "exp_vars"): return
        prof_names = sorted(SKILL_LABELS[k].split(" (", 1)[0] for k, (_, cb) in SKILL_DEFS.items() if cb not in SAVE_CBS and self.prof_vars[cb].get())
        prof_low = {p.lower() for p in prof_names}
        chosen = []
        for v in getattr(self, "expertise_vars", {}).values():
            val = v.get().strip()
            if val and val.lower() not in prof_low: v.set(""); val = ""
            chosen.append(val)
        for idx, (cb_w, _) in enumerate(getattr(self, "_expertise_combos", [])):
            if not cb_w.winfo_exists(): continue
            others = {chosen[j].lower() for j in range(len(chosen)) if j != idx and chosen[j]}
            cb_w.configure(values=[""] + [p for p in prof_names if p.lower() not in others or p.lower() == chosen[idx].lower()])
        act = {c.lower() for c in chosen if c}
        for cb, ev in self.exp_vars.items():
            t = next((SKILL_LABELS[k].split(" (", 1)[0].lower() for k, (_, c) in SKILL_DEFS.items() if c == cb), "")
            ev.set(t in act and self.prof_vars[cb].get())
        if hasattr(self, "lbl_skill_rules") and getattr(self, "_base_skill_rule_txt", ""):
            cap = self._expertise_cap()
            self.lbl_skill_rules.configure(text=f"{self._base_skill_rule_txt} | Expertise: {len(act)} / {cap}" if cap else self._base_skill_rule_txt)
        self.refresh_reference_pane()

    def _rebuild_expertise_dropdowns(self):
        if not hasattr(self, "frm_class_profs") or not self.frm_class_profs.winfo_exists(): return
        prev = {k: v.get() for k, v in getattr(self, "expertise_vars", {}).items()}
        for w in getattr(self, "_expertise_widgets", []):
            if w.winfo_exists(): w.destroy()
        self._expertise_widgets, self._expertise_combos, self.expertise_vars = [], [], {}
        for i in range(self._expertise_cap()):
            k, v = f"exp_{i}", tk.StringVar(value=prev.get(f"exp_{i}", ""))
            self.expertise_vars[k] = v
            lbl = ttk.Label(self.frm_class_profs, text=f"Expertise {i + 1}:")
            lbl.grid(row=50 + i, column=0, sticky="w", pady=2)
            cb = ttk.Combobox(self.frm_class_profs, textvariable=v, values=[""], state="readonly", width=22)
            cb.grid(row=50 + i, column=1, sticky="w", padx=4, pady=2)
            cb.bind("<<ComboboxSelected>>", lambda e: self._on_expertise_selected())
            self._expertise_widgets.extend([lbl, cb]); self._expertise_combos.append((cb, v))
        self._on_expertise_selected()

    def _norm_tool(self, t):
        s = re.sub(r"^(?:gaming set|musical instrument)\s*\(([^)]+)\)$", r"\1", (t or "").strip(), flags=re.IGNORECASE)
        return re.sub(r"\s+set$", "", s, flags=re.IGNORECASE).strip().lower()


    def confirm_class_choices(self):
        self.committed_class_choices = [f"{v.get().strip()} ({", ".join(sv.get().strip() for sk, sv in getattr(self, "class_subchoice_vars", {}).items() if sk.startswith(f"{k}::") and sv.get().strip())})" if any(sk.startswith(f"{k}::") and sv.get().strip() for sk, sv in getattr(self, "class_subchoice_vars", {}).items()) else v.get().strip() for k, v in self.dynamic_choice_vars.items() if v.get().strip()]
        if hasattr(self, "lbl_ch_status"):
            cnt = len(self.committed_class_choices)
            self.lbl_ch_status.configure(text=f"Confirmed ({cnt} choice{'s' if cnt != 1 else ''})", foreground="#0d652d")
        self.refresh_final_scores()

    def _refresh_skill_dropdown_exclusions(self):
        fixed_sk = {sk.strip().lower() for sk in self._get_species_meta(self.var_species.get()).get("skills", [])}
        fixed_tl = {self._norm_tool(tl) for tl in self._get_species_meta(self.var_species.get()).get("tools", [])}
        bg_cur = self.var_bg.get()
        if bg_cur and bg_cur != "Custom Background (2024 DMG)":
            bmeta = self.db.bg_meta.get(bg_cur) or self.db.bg_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", bg_cur).strip(), {})
            fixed_sk.update(sk.strip().lower() for sk in bmeta.get("skills", []))
            fixed_tl.update(self._norm_tool(tl) for tl in bmeta.get("tools", []))
        cmeta = self.db.class_meta.get(self.var_class.get(), {})
        fixed_sk.update(sk.strip().lower() for sk in cmeta.get("fixed_skills", []))
        fixed_tl.update(self._norm_tool(tl) for tl in cmeta.get("tools", []))
        dd = []
        if bg_cur == "Custom Background (2024 DMG)" and hasattr(self, "cb_csk1"):
            all_sk = sorted(k.title() for k in SKILL_NAME_TO_CB)
            dd.extend([(self.cb_csk1, self.var_custom_sk1, all_sk, False), (self.cb_csk2, self.var_custom_sk2, all_sk, False)])
        for cb, var, opts in getattr(self, "_skill_choice_combos", []):
            if cb.winfo_exists(): dd.append((cb, var, opts, True))
        for cb, var, opts in getattr(self, "_feat_skill_combos", []):
            if cb.winfo_exists(): dd.append((cb, var, opts, False))
        chosen = [v.get().strip().lower() for _, v, _, _ in dd]
        for i, (cb, v, opts, blank) in enumerate(dd):
            others = fixed_sk | {chosen[j] for j in range(len(dd)) if j != i and chosen[j]}
            cur = v.get().strip()
            flt = [o for o in opts if o.strip().lower() not in others or o.strip().lower() == cur.lower()]
            vals = ([""] + flt) if blank else flt
            cb.configure(values=vals); cb._full_values = vals
        tdd = []
        if bg_cur == "Custom Background (2024 DMG)" and hasattr(self, "cb_ctool"):
            tdd.append((self.cb_ctool, self.var_custom_tool, getattr(self, "_all_custom_tools", list(self.cb_ctool.cget("values"))), False))
        for cb, var, opts in getattr(self, "_tool_choice_combos", []):
            if cb.winfo_exists(): tdd.append((cb, var, opts, True))
        t_chosen = [self._norm_tool(v.get()) for _, v, _, _ in tdd]
        for i, (cb, v, opts, blank) in enumerate(tdd):
            others = fixed_tl | {t_chosen[j] for j in range(len(tdd)) if j != i and t_chosen[j]}
            cur = self._norm_tool(v.get())
            flt = [o for o in opts if self._norm_tool(o) not in others or self._norm_tool(o) == cur]
            vals = ([""] + flt) if blank else flt
            cb.configure(values=vals); cb._full_values = vals

    def _on_species_bg_prof_selected(self):
        cur_skills = {v.get().strip().lower() for v in list(self.species_prof_vars.values()) + list(self.bg_prof_vars.values()) + list(self.class_prof_vars.values()) if v.get().strip().lower() in SKILL_NAME_TO_CB}
        if self.var_bg.get() == "Custom Background (2024 DMG)":
            cur_skills.update(sk.strip().lower() for sk in (self.var_custom_sk1.get(), self.var_custom_sk2.get()) if sk and sk.strip().lower() in SKILL_NAME_TO_CB)
        for old_sk in self._prev_dropdown_skills - cur_skills:
            self.prof_vars[SKILL_NAME_TO_CB[old_sk]].set(False)
        for new_sk in cur_skills:
            self.prof_vars[SKILL_NAME_TO_CB[new_sk]].set(True)
        self._prev_dropdown_skills = cur_skills
        self._refresh_skill_dropdown_exclusions()
        self._rebuild_expertise_dropdowns()

    def _rebuild_species_bg_prof_widgets(self):
        for cb in SKILL_NAME_TO_CB.values():
            if cb not in SAVE_CBS: self.prof_vars[cb].set(False)
        self._prev_dropdown_skills, self._skill_choice_combos, self._tool_choice_combos = set(), [], []
        prev_sp = {k: v.get() for k, v in self.species_prof_vars.items()}
        for w in self.frm_species_profs.winfo_children(): w.destroy()
        self.species_prof_vars = {}
        smeta = self._get_species_meta(self.var_species.get())
        for sk in smeta.get("skills", []):
            if sk.lower() in SKILL_NAME_TO_CB: self.prof_vars[SKILL_NAME_TO_CB[sk.lower()]].set(True)
        for grp_p, frm_p, store_d, choices_l in [
            ("sp", self.frm_species_profs, self.species_prof_vars, [("sp_sk_" + str(i), c) for i, c in enumerate(smeta.get("skill_choices", []))] + [("sp_tl_" + str(i), c) for i, c in enumerate(smeta.get("tool_choices", []))]),
        ]:
            frm_p.grid() if choices_l else frm_p.grid_remove()
            for r_i, (k, ch) in enumerate(choices_l):
                opts = [""] + ch["options"]; v = tk.StringVar(value=prev_sp.get(k, "") if prev_sp.get(k, "") in opts else ""); store_d[k] = v
                ttk.Label(frm_p, text=f"{ch['label']}:").grid(row=r_i, column=0, sticky="w", pady=2)
                cb = ttk.Combobox(frm_p, textvariable=v, values=opts, state="readonly", width=22); cb.grid(row=r_i, column=1, sticky="w", padx=4, pady=2)
                cb.bind("<<ComboboxSelected>>", lambda e: self._on_species_bg_prof_selected())
                (self._skill_choice_combos if "_sk_" in k else self._tool_choice_combos).append((cb, v, ch["options"]))
        prev_bg = {k: v.get() for k, v in self.bg_prof_vars.items()}
        for w in self.frm_bg_profs.winfo_children(): w.destroy()
        self.bg_prof_vars = {}
        bg_cur = self.var_bg.get()
        bmeta = self.db.bg_meta.get(bg_cur) or self.db.bg_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", bg_cur).strip(), {}) if (bg_cur and bg_cur != "Custom Background (2024 DMG)") else {}
        bg_ch = [("bg_sk_" + str(i), c) for i, c in enumerate(bmeta.get("skill_choices", []))] + [("bg_tl_" + str(i), c) for i, c in enumerate(bmeta.get("tool_choices", []))]
        self.frm_bg_profs.grid() if bg_ch else self.frm_bg_profs.grid_remove()
        for r_i, (k, ch) in enumerate(bg_ch):
            opts = [""] + ch["options"]; v = tk.StringVar(value=prev_bg.get(k, "") if prev_bg.get(k, "") in opts else ""); self.bg_prof_vars[k] = v
            ttk.Label(self.frm_bg_profs, text=f"{ch['label']}:").grid(row=r_i, column=0, sticky="w", pady=2)
            cb = ttk.Combobox(self.frm_bg_profs, textvariable=v, values=opts, state="readonly", width=22); cb.grid(row=r_i, column=1, sticky="w", padx=4, pady=2)
            cb.bind("<<ComboboxSelected>>", lambda e: self._on_species_bg_prof_selected())
            (self._skill_choice_combos if "_sk_" in k else self._tool_choice_combos).append((cb, v, ch["options"]))
        self._on_species_bg_prof_selected()

    def _get_species_size_options(self, sp_label):
        if not sp_label: return []
        smeta = self._get_species_meta(sp_label)
        sz_raw = smeta.get("size") or smeta.get("sizes") or []
        sz_map = {"T": "Tiny", "S": "Small", "M": "Medium", "L": "Large", "H": "Huge", "G": "Gargantuan"}
        out = [sz_map.get(str(x).strip().upper(), str(x).strip().title()) for x in sz_raw if str(x).strip()]
        if len(out) <= 1:
            row = next((r for r in self.db.sb_cond if r.get("Name", "").strip().lower() == sp_label.strip().lower()), None)
            txt = (row.get("Original") or "") if row else ""
            for ln in txt.splitlines():
                if ln.strip().lower().startswith("size:"):
                    found = re.findall(r"\b(Tiny|Small|Medium|Large)\b", ln, re.I)
                    if len(dict.fromkeys(w.title() for w in found)) > 1:
                        out = list(dict.fromkeys(w.title() for w in found))
                    break
        return list(dict.fromkeys(out))

    def _render_species_bg_options(self):
        for w in getattr(self, "species_sub_widgets", []): w.destroy()
        self.species_sub_widgets = []
        sp_full = self.var_species.get()
        sp = re.sub(r"\s*\[[^\]]+\]$", "", sp_full).strip()
        r_cur = 0
        for w in self.frm_species_sub.winfo_children(): w.destroy()
        if sp in SPECIES_SUBCHOICES:
            lbl_txt, opts = SPECIES_SUBCHOICES[sp]
            ttk.Label(self.frm_species_sub, text=f"{lbl_txt}:").grid(row=r_cur, column=0, sticky="w", pady=2, padx=(0, 8))
            cb_sub = ttk.Combobox(self.frm_species_sub, textvariable=self.var_species_sub, values=opts or sorted(r["Name"] for r in self.db.feats_by_tier["Origin Feat"]), state="readonly", width=24)
            cb_sub.grid(row=r_cur, column=1, sticky="w", pady=2)
            cb_sub.bind("<<ComboboxSelected>>", lambda e: self.refresh_reference_pane())
            r_cur += 1
        sz_opts = self._get_species_size_options(sp_full)
        if len(sz_opts) > 1:
            if self.var_species_size.get() not in sz_opts:
                self.var_species_size.set(sz_opts[0])
            ttk.Label(self.frm_species_sub, text="Size:").grid(row=r_cur, column=0, sticky="w", pady=2, padx=(0, 8))
            cb_sz = ttk.Combobox(self.frm_species_sub, textvariable=self.var_species_size, values=sz_opts, state="readonly", width=24)
            cb_sz.grid(row=r_cur, column=1, sticky="w", pady=2)
            cb_sz.bind("<<ComboboxSelected>>", lambda e: self.refresh_reference_pane())
        else:
            self.var_species_size.set(sz_opts[0] if sz_opts else "")
        self._update_bg_options_panel()

    def _update_bg_options_panel(self):
        bg_cur = self.var_bg.get()
        is_custom_bg = (bg_cur == "Custom Background (2024 DMG)")
        bmeta = self.db.bg_meta.get(bg_cur) or self.db.bg_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", bg_cur).strip(), {})
        ab_short_map = {"str": "Strength", "dex": "Dexterity", "con": "Constitution", "int": "Intelligence", "wis": "Wisdom", "cha": "Charisma"}
        allowed_abs = []
        def _collect(node):
            if isinstance(node, str):
                if node.lower() == "any":
                    for a in ABILITY_INDEX:
                        if a not in allowed_abs: allowed_abs.append(a)
                else:
                    fk = ab_short_map.get(node.lower(), node.title())
                    if fk in ABILITY_INDEX and fk not in allowed_abs: allowed_abs.append(fk)
            elif isinstance(node, list):
                for x in node: _collect(x)
            elif isinstance(node, dict):
                for k, v in node.items():
                    if k.lower() in ab_short_map or k.title() in ABILITY_INDEX: _collect(k)
                    elif k in ("choose", "weighted", "from"): _collect(v)
        _collect(bmeta.get("abilities", []))
        if is_custom_bg: allowed_abs = list(ABILITY_INDEX)
        has_prof = bool(bmeta.get("skill_choices") or bmeta.get("tool_choices"))
        if is_custom_bg or allowed_abs or has_prof:
            self.frm_custom_bg.configure(text="Custom Background (2024 DMG)" if is_custom_bg else f"{bg_cur} — Ability Increases")
            self.frm_custom_bg.grid()
            for w_bg in (self.lbl_custom_feat, self.cb_custom_feat, self.lbl_csk1, self.cb_csk1, self.lbl_csk2, self.cb_csk2, self.lbl_ctool, self.cb_ctool):
                w_bg.grid() if is_custom_bg else w_bg.grid_remove()
            if is_custom_bg: self.on_custom_bg_skills_change()
            if allowed_abs:
                for cb_a, v_a in ((self.cb_casi1, self.var_custom_asi1), (self.cb_casi2, self.var_custom_asi2), (self.cb_casi3, self.var_custom_asi3)):
                    cb_a.configure(values=allowed_abs)
                    if v_a.get() not in allowed_abs: v_a.set(allowed_abs[0])
                self.on_custom_asi_change()
        else:
            self.frm_custom_bg.grid_remove()
        self._rebuild_species_bg_prof_widgets()
        if hasattr(self, "refresh_wt_prof_list"): self.refresh_wt_prof_list()

    def _has_smiths_tools(self):
        if self.var_custom_tool.get().strip().lower() == "smith's tools": return True
        if any(v.get().strip().lower() == "smith's tools" for v in getattr(self, "class_prof_vars", {}).values()): return True
        if any(v.get().strip().lower() == "smith's tools" for v in getattr(self, "sb_prof_vars", {}).values()): return True
        return hasattr(self, "lst_wt_profs") and any("smith's tools" in x.lower() for x in self.lst_wt_profs.get(0, "end"))

    def _render_class_choices(self, reset_choices=False):
        cls_name, lvl = self.var_class.get(), int(self.var_level.get() or 1)
        prev = {} if reset_choices else {k: v.get() for k, v in self.dynamic_choice_vars.items()}
        prev_sub = {} if reset_choices else {k: v.get() for k, v in getattr(self, "class_subchoice_vars", {}).items()}
        for w in self.frm_dynamic_choices.winfo_children(): w.destroy()
        if hasattr(self, "frm_subclass_choices"):
            for w in self.frm_subclass_choices.winfo_children(): w.destroy()
        self.dynamic_choice_vars, self.class_subchoice_vars = {}, prev_sub
        self.frm_class_profs = ttk.Frame(self.frm_dynamic_choices); self.frm_class_profs.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 4))
        prev_cl = {k: v.get() for k, v in getattr(self, "class_prof_vars", {}).items()}
        self.class_prof_vars = {}
        cmeta = self.db.class_meta.get(cls_name) or self.db.class_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", cls_name).strip(), {})
        cl_ch = [("cl_sk_" + str(i), c) for i, c in enumerate(cmeta.get("skill_choices", []))] + [("cl_tl_" + str(i), c) for i, c in enumerate(cmeta.get("tool_choices", []))]
        for pr_i, (pk, ch) in enumerate(cl_ch):
            opts = [""] + ch["options"]
            pv = tk.StringVar(value=prev_cl.get(pk, "") if prev_cl.get(pk, "") in opts else "")
            self.class_prof_vars[pk] = pv
            ttk.Label(self.frm_class_profs, text=f"[Core] {ch['label'].replace('Skill Choice', 'Class Skill')}:").grid(row=pr_i, column=0, sticky="w", pady=2, padx=(2, 4))
            pcb = ttk.Combobox(self.frm_class_profs, textvariable=pv, values=opts, state="readonly", width=24); pcb.grid(row=pr_i, column=1, sticky="w", pady=2)
            pcb.bind("<<ComboboxSelected>>", lambda e: (self._on_species_bg_prof_selected(), self._render_class_choices(False), self.refresh_wt_prof_list() if hasattr(self, "refresh_wt_prof_list") else None))
            (self._skill_choice_combos if "_sk_" in pk else self._tool_choice_combos).append((pcb, pv, ch["options"]))
        cls_only = self.db.get_dynamic_class_choices(cls_name, "", lvl)
        cls_lbls = {c["label"] for c in cls_only}
        all_dyn = self.db.get_dynamic_class_choices(cls_name, self.var_subclass.get(), lvl) if lvl >= 3 else cls_only
        sub_only = [c for c in all_dyn if c["label"] not in cls_lbls]
        for host, items in [(self.frm_dynamic_choices, cls_only), (getattr(self, "frm_subclass_choices", self.frm_dynamic_choices), sub_only)]:
            r_i, seen_hdr = (1 if host is self.frm_dynamic_choices else 0), set()
            for ch in items:
                lbl, opts = ch["label"], [""] + ch["options"]
                if "tools of the trade" in lbl.lower() and not self._has_smiths_tools(): continue
                v = tk.StringVar(value=prev.get(lbl, "") if prev.get(lbl, "") in opts else "")
                self.dynamic_choice_vars[lbl] = v
                m_grp = re.match(r"^(\[Lvl \d+\]\s*.+?)\s*\(#(\d+)\)$", lbl)
                if m_grp:
                    hdr, num = m_grp.group(1), m_grp.group(2)
                    if hdr not in seen_hdr:
                        seen_hdr.add(hdr); ttk.Label(host, text=f"{hdr}:", font=("Segoe UI", 8, "bold")).grid(row=r_i, column=0, columnspan=2, sticky="w", pady=(4, 1), padx=(2, 4)); r_i += 1
                    ttk.Label(host, text=f"  {'Plan' if 'replicate' in hdr.lower() else 'Option'} #{num}:").grid(row=r_i, column=0, sticky="w", pady=1, padx=(4, 4))
                else:
                    ttk.Label(host, text=f"{lbl}:", wraplength=155, justify="left").grid(row=r_i, column=0, sticky="w", pady=2, padx=(2, 4))
                cb = ttk.Combobox(host, textvariable=v, values=opts, state="readonly", width=24); cb.grid(row=r_i, column=1, sticky="w", pady=1)
                cb.bind("<<ComboboxSelected>>", lambda e, var=v: self.on_dynamic_choice_selected(var.get())); r_i += 1
        self.rebuild_class_subchoices()

    def preview_core_selection(self, class_changed=False):
        if int(self.var_level.get() or 1) < 3:
            self.cb_subclass.configure(values=[], state="disabled"); self.var_subclass.set("")
        else:
            subs = sorted(self.db.subclasses_by_class.get(self.var_class.get(), []))
            self.cb_subclass.configure(values=subs, state="readonly"); self.cb_subclass._full_values = subs
            if self.var_subclass.get() not in subs:
                self.var_subclass.set(next(iter(subs), ""))
        self._render_species_bg_options()
        self._render_class_choices(reset_choices=class_changed)
        self.refresh_reference_pane()

    def confirm_identity_only(self):
        self.committed_species = self.var_species.get()
        if hasattr(self, "lbl_id_status"):
            self.lbl_id_status.configure(text=f"Active Species: {self.committed_species or 'None'}", foreground="#0d652d")
        self.on_core_change()

    def confirm_background_only(self):
        self.committed_bg = self.var_bg.get()
        if hasattr(self, "lbl_sb_status"):
            self.lbl_sb_status.configure(text=f"Active Background: {self.committed_bg or 'None'}", foreground="#0d652d")
        self.on_core_change()

    def confirm_species_bg(self):
        self.confirm_identity_only(); self.confirm_background_only()

    def confirm_class_only(self):
        reset = getattr(self, "committed_class", "") != self.var_class.get()
        self.committed_class = self.var_class.get()
        if hasattr(self, "lbl_cls_status"): self.lbl_cls_status.configure(text=f"Active Class: {self.committed_class or 'None'}", foreground="#0d652d")
        self.on_core_change(reset_choices=reset); self.confirm_class_choices()

    def confirm_subclass_only(self):
        self.committed_subclass = self.var_subclass.get()
        if hasattr(self, "lbl_sub_status"): self.lbl_sub_status.configure(text=f"Active Subclass: {self.committed_subclass or 'None'}", foreground="#0d652d")
        self.on_core_change(reset_choices=False); self.confirm_class_choices()

    def confirm_class_sub(self):
        reset = getattr(self, "committed_class", "") != self.var_class.get()
        self.committed_class, self.committed_subclass = self.var_class.get(), self.var_subclass.get()
        if hasattr(self, "lbl_cls_status"):
            sub_t = f" ({self.committed_subclass})" if self.committed_subclass else ""
            self.lbl_cls_status.configure(text=f"Active: {self.committed_class or 'None'}{sub_t}", foreground="#0d652d")
        self.on_core_change(reset_choices=reset)

    def on_core_change(self, reset_choices=False):
        if getattr(self, "_last_viewed_feat", ""): self.show_feat_desc(self._last_viewed_feat)
        if getattr(self, "_last_viewed_spell", ""): self.show_spell_desc(self._last_viewed_spell)
        if not hasattr(self, "cb_subclass"): return
        cls_name, lvl, cmode = self.var_class.get(), self.var_level.get(), self.var_condense.get()
        if lvl < 3:
            self.cb_subclass.configure(values=[], state="disabled"); self.var_subclass.set("")
        else:
            subs = sorted(self.db.subclasses_by_class.get(cls_name, []))
            self.cb_subclass.configure(values=subs, state="readonly"); self.cb_subclass._full_values = subs
            if self.var_subclass.get() not in subs: self.var_subclass.set(subs[0] if subs else "")
        cmeta, bmeta = self.db.class_meta.get(cls_name, {}), self.db.bg_meta.get(self.var_bg.get(), {})
        locked_saves = {SAVE_TO_CB[s] for s in cmeta.get("saves", []) if s in SAVE_TO_CB}
        for cb_name in SAVE_CBS: self.prof_vars[cb_name].set(cb_name in locked_saves)
        for sk in bmeta.get("skills", []):
            if sk.lower() in SKILL_NAME_TO_CB: self.prof_vars[SKILL_NAME_TO_CB[sk.lower()]].set(True)
        bg_sk_txt = f"{self.var_custom_sk1.get()}, {self.var_custom_sk2.get()}" if self.var_bg.get() == "Custom Background (2024 DMG)" else (", ".join(bmeta.get("skills", [])) or "None")
        self._base_skill_rule_txt = f"Choose {cmeta.get('skill_count', 2)} from: {', '.join(cmeta.get('skill_pool', [])) or 'Any'} | BG Skills: {bg_sk_txt}"
        self._rebuild_expertise_dropdowns()
        self._rebuild_feat_slots()
        self._render_species_bg_options()
        self.sync_origin_feat()











        self._render_class_choices(reset_choices=reset_choices)











        max_sp = 0 if cls_name in ("Barbarian", "Fighter", "Monk", "Rogue") else (min(5, (lvl + 1) // 2) if cls_name == "Warlock" else (min(5, (lvl + 3) // 4) if cls_name in ("Artificer", "Paladin", "Ranger") else min(9, (lvl + 1) // 2)))





        excl_sp = self._always_prepared_granted_spells()
        sp_vals = [s for s in self.db.get_spells_for_class(cls_name, max_sp) if s not in excl_sp]
        self.refresh_spell_list_ui()
        self.lbl_auto_spells.configure(text=f"Showing {len(sp_vals)} {cls_name or 'All'} spells up to Spell Level {max_sp}.")


        self.refresh_spell_list_ui()





        self.rebuild_class_subchoices()


        self.recalc_gold()


        self.refresh_final_scores()























    def on_score_mode_change(self):


        mode = self.var_score_mode.get()


        self.btn_roll_pool.pack_forget()


        if mode == "Direct":


            for ab in ABILITY_INDEX:


                self.score_spins[ab].configure(from_=3, to=20, state="normal")


                self.assign_combos[ab].grid_remove()


            self.lbl_pb.configure(text="Direct Entry: Enter base scores (3-20) directly.", foreground="")


        elif mode == "Point Buy (27)":


            for ab in ABILITY_INDEX:


                val = max(8, min(15, int(self.score_vars[ab].get() or 8)))


                self.score_vars[ab].set(val)


                self.score_spins[ab].configure(from_=8, to=15, state="normal")


                self.assign_combos[ab].grid_remove()


            self._prev_pb = {ab: self.score_vars[ab].get() for ab in ABILITY_INDEX}


            self.update_point_buy_label()


        elif mode == "Standard Array":


            self.rolled_pool = list((15, 14, 13, 12, 10, 8))


            self._setup_pool_assignment("Standard Array Pool: 15, 14, 13, 12, 10, 8 - assign each below:")


        elif mode == "4d6 Drop Low":


            self.btn_roll_pool.pack(side="right")


            if len(self.rolled_pool) != 6:


                self.roll_4d6_pool()


            else:


                self._setup_pool_assignment(f"Rolled 4d6 Pool: {', '.join(map(str, self.rolled_pool))} - assign each below:")





    def _setup_pool_assignment(self, banner):


        self.lbl_pb.configure(text=banner, foreground="")


        labels = [f"#{i+1}: {v}" for i, v in enumerate(self.rolled_pool)]


        for ab in ABILITY_INDEX:


            self.score_spins[ab].configure(state="disabled")


            self.assign_vars[ab].set("")


            self.assign_combos[ab].configure(values=[""] + labels)


            self.assign_combos[ab].grid()





    def roll_4d6_pool(self):


        self.rolled_pool = sorted((sum(sorted(random.randint(1, 6) for _ in range(4))[1:]) for _ in range(6)), reverse=True)


        self._setup_pool_assignment(f"Rolled 4d6 Pool: {', '.join(map(str, self.rolled_pool))} - assign each below:")





    def on_pool_assign(self, changed_ab):
        picked = self.assign_vars[changed_ab].get()
        if picked:
            for ab in ABILITY_INDEX:
                if ab != changed_ab and self.assign_vars[ab].get() == picked:
                    self.assign_vars[ab].set("")
            self.score_vars[changed_ab].set(int(picked.split(": ", 1).pop(-1)))
        labels = [f"#{i+1}: {v}" for i, v in enumerate(self.rolled_pool)]
        taken = {self.assign_vars[ab].get() for ab in ABILITY_INDEX if self.assign_vars[ab].get()}
        for ab in ABILITY_INDEX:
            cur = self.assign_vars[ab].get()
            avail = [""] + [lbl for lbl in labels if lbl not in taken or lbl == cur]
            self.assign_combos[ab].configure(values=avail)
        self._refresh_feat_dropdowns()
        self.refresh_final_scores()





    def on_direct_or_pb_spin(self):


        if self.var_score_mode.get() != "Point Buy (27)":


            self.refresh_final_scores()


            return


        prev = getattr(self, "_prev_pb", {ab: 8 for ab in ABILITY_INDEX})


        for ab in ABILITY_INDEX:


            try:


                v = int(self.tk.globalgetvar(self.score_vars[ab]._name) or 10)


            except Exception:


                v = prev.get(ab, 8)


            v = max(8, min(15, v))


            self.score_vars[ab].set(v)


        spent = sum(POINT_BUY_COSTS.get(self.score_vars[ab].get(), 99) for ab in ABILITY_INDEX)


        if spent > 27:


            for ab in ABILITY_INDEX:


                self.score_vars[ab].set(prev.get(ab, 8))


        else:


            self._prev_pb = {ab: self.score_vars[ab].get() for ab in ABILITY_INDEX}


        self.update_point_buy_label()





    def update_point_buy_label(self):


        rem = 27 - sum(POINT_BUY_COSTS.get(self.score_vars[ab].get(), 99) for ab in ABILITY_INDEX)


        self.lbl_pb.configure(text=f"Point Buy Remaining: {rem} / 27 (Min 8, Max 15 pre-background)", foreground="#b00020" if rem < 0 else "")





    def _feat_tier_caps(self):
        cls_n = re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip()
        sub_n = self.var_subclass.get().lower()
        lvl = max(1, min(20, int(self.var_level.get() or 1)))
        gen_m = list((4, 8, 12, 16)) + (list((6, 14)) if cls_n == "Fighter" else (list((10,)) if cls_n == "Rogue" else list()))
        gen_cap = sum(1 for m in gen_m if lvl >= m)
        fs_cap = (2 if ("champion" in sub_n and lvl >= 7) else 1) if (cls_n == "Fighter" and lvl >= 1) else (1 if (cls_n in ("Paladin", "Ranger") and lvl >= 2) else 0)
        return {"Origin Feat": max(1, gen_cap), "General Feat": gen_cap, "Fighting Style Feat": fs_cap, "Epic Boon Feat": 1 if lvl >= 19 else 0}

    def _granted_origin_feats(self):
        out, bg_cur = [], self.var_bg.get()
        if bg_cur == "Custom Background (2024 DMG)":
            raw, src = self.var_custom_feat.get().strip(), "Custom Background"
        else:
            raw = (self.db.bg_meta.get(bg_cur) or self.db.bg_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", bg_cur).strip(), {})).get("feat", "").strip()
            src = f"Background: {bg_cur}" if bg_cur else "Background"
        if raw:
            base = raw.split(";", 1).pop(0).strip()
            cand = f"{base} ({raw.split(';', 1).pop(-1).strip()})" if ";" in raw else base
            fn = next((k for k in self.db.feat_lookup if k.lower() in (cand.lower(), base.lower()) or k.lower().startswith(base.lower() + " (")), base)
            out.append((fn, src, raw.split(";", 1).pop(-1).strip() if ";" in raw else ""))
        if re.sub(r"\s*\[[^\]]+\]$", "", self.var_species.get()).strip() == "Human" and self.var_species_sub.get().strip():
            out.append((self.var_species_sub.get().strip(), "Human: Versatile", ""))
        return out

    def _all_active_feat_entries(self):
        entries = [(f"orig_{i}", fn, "Origin Feat", src, True) for i, (fn, src, _) in enumerate(self._granted_origin_feats())]
        for i, item in enumerate(getattr(self, "selected_feats", [])):
            entries.append((f"sel_{i}", item["name"], item["tier"], item["tier"], False))
        return entries

    def _feat_prereq_ok(self, fname):
        prereqs = self.db.feat_json_by_name.get(fname, {}).get("prerequisite") or []
        if not prereqs: return True
        cls_n = re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip()
        sub_n, lvl = self.var_subclass.get().lower(), max(1, min(20, int(self.var_level.get() or 1)))
        ab_map = {"str": "Strength", "dex": "Dexterity", "con": "Constitution", "int": "Intelligence", "wis": "Wisdom", "cha": "Charisma"}
        scores = {ab: min(30, int(self.tk.globalgetvar(self.score_vars[ab]._name) or 10) + self._custom_bg_asi_bonuses().get(ab, 0) + self._feat_asi_bonuses().get(ab, 0)) for ab in ABILITY_INDEX}
        arm_p, _ = self._get_equipment_proficiencies()
        wep_raw = " ".join(self.db.class_meta.get(self.var_class.get(), {}).get("weapon_profs", [])).lower()
        owned = {fn.lower() for _, fn, _, _, _ in self._all_active_feat_entries()}
        has_martial = ("martial" in wep_raw) or ("weapon master" in owned) or any(k in sub_n for k in ("valor", "swords", "war domain", "bladesinger"))
        has_cast = cls_n in ("Artificer", "Bard", "Cleric", "Druid", "Paladin", "Ranger", "Sorcerer", "Warlock", "Wizard") or (cls_n == "Fighter" and "eldritch knight" in sub_n and lvl >= 3) or (cls_n == "Rogue" and "arcane trickster" in sub_n and lvl >= 3)
        for br in prereqs:
            if not isinstance(br, dict): return True
            ok = True
            if br.get("level") and lvl < int(br["level"]): ok = False
            if (br.get("spellcasting") or br.get("spellcasting2020") or br.get("spellcastingFeature") or br.get("pactMagic")) and not has_cast: ok = False
            if any(str(f).lower() in ("spellcasting", "pact magic") and not has_cast for f in br.get("feature", [])): ok = False
            other_ent = str((br.get("otherSummary") or {}).get("entry", "")).lower()
            if ("paladin" in other_ent and cls_n != "Paladin") or ("ranger" in other_ent and cls_n != "Ranger"): ok = False
            if any(str(rf).split("|").pop(0).strip().lower() not in " | ".join(owned) for rf in br.get("feat", [])): ok = False
            if "D" in br.get("featCategory", []) and not any("mark of " in of or "aberrant dragonmark" in of for of in owned): ok = False
            for ab_req in br.get("ability", []):
                if isinstance(ab_req, dict) and not any(scores.get(ab_map.get(k.lower(), ""), 0) >= int(v) for k, v in ab_req.items()): ok = False
            for pr in br.get("proficiency", []):
                if isinstance(pr, dict):
                    ar = str(pr.get("armor", "")).lower()
                    if (ar == "light" and "[L]" not in arm_p) or (ar == "medium" and "[M]" not in arm_p) or (ar == "heavy" and "[H]" not in arm_p) or (ar == "shield" and "[Shield]" not in arm_p): ok = False
                    if str(pr.get("weaponGroup", "")).lower() == "martial" and not has_martial: ok = False
            if ok: return True
        return False
    def _rebuild_feat_slots(self):
        if not hasattr(self, "feat_combos"): return
        caps = self._feat_tier_caps()
        gen_cap, trimmed, gen_used = caps["General Feat"], [], 0
        counts = {"Origin Feat": 0, "General Feat": 0, "Fighting Style Feat": 0, "Epic Boon Feat": 0}
        for item in getattr(self, "selected_feats", []):
            t = item["tier"]
            if t in ("Origin Feat", "General Feat") and gen_used < gen_cap:
                trimmed.append(item); gen_used += 1; counts[t] += 1
            elif t not in ("Origin Feat", "General Feat") and counts.get(t, 0) < caps.get(t, 0):
                trimmed.append(item); counts[t] += 1
        self.selected_feats = trimmed
        for t in ("Origin Feat", "General Feat", "Fighting Style Feat", "Epic Boon Feat"):
            short_t = t.replace(" Feat", "")
            cap, used = (gen_cap, gen_used) if t in ("Origin Feat", "General Feat") else (caps[t], counts[t])
            unlk = "Unlocks Lvl 4 (or BG/Human)" if t == "Origin Feat" else ("Unlocks Lvl 4" if t == "General Feat" else ("Lvl 1 Ftr / Lvl 2 Pal, Rng" if t == "Fighting Style Feat" else "Unlocks Lvl 19"))
            if cap == 0:
                self.feat_tier_lbls[t].configure(text=f"{short_t} ({unlk}):")
                self.feat_vars[t].set(""); self.feat_combos[t].configure(values=[""], state="disabled"); self.feat_btns[t].configure(state="disabled")
            else:
                self.feat_tier_lbls[t].configure(text=f"{short_t} (Uses Gen Slot {used}/{cap}):" if t == "Origin Feat" else f"{short_t} ({used} / {cap} slots):")
                at_cap = used >= cap
                self.feat_combos[t].configure(state="disabled" if at_cap else "readonly"); self.feat_btns[t].configure(state="disabled" if at_cap else "normal")
                if at_cap: self.feat_vars[t].set("")
        self._refresh_feat_dropdowns(); self._refresh_feat_listbox()
        if hasattr(self, "frm_feat_choices"): self.rebuild_feat_choices()

    def _feat_choice_summary(self, slot_id):
        picks = [v.get().strip() for k, v in getattr(self, "feat_choice_vars", {}).items() if k.startswith(f"{slot_id}::") and v.get().strip()]
        return f" ({', '.join(picks)})" if picks else ""

    def confirm_feat_options(self):
        self.sync_feat_effects()
        self._refresh_feat_listbox()
        if hasattr(self, "lbl_feat_opt_status"):
            self.lbl_feat_opt_status.configure(text="Feat options confirmed!", foreground="#0d652d")

    def _refresh_feat_listbox(self):
        if not hasattr(self, "lst_feats"): return
        prev_sel = next(iter(self.lst_feats.curselection()), 0)
        self.lst_feats.delete(0, "end")
        entries = self._all_active_feat_entries()
        for sid, fn, _, src, _ in entries:
            self.lst_feats.insert("end", f"{fn}{self._feat_choice_summary(sid)} [{src}]")
        if entries:
            idx = min(prev_sel, len(entries) - 1)
            self.lst_feats.selection_set(idx)
            self.show_feat_desc(entries[idx][1])

    def add_feat(self, tier):
        fn = self.feat_vars[tier].get().strip()
        if not fn: return
        caps = self._feat_tier_caps()
        used = sum(1 for x in self.selected_feats if x["tier"] in ("Origin Feat", "General Feat")) if tier in ("Origin Feat", "General Feat") else sum(1 for x in self.selected_feats if x["tier"] == tier)
        if used >= caps["General Feat" if tier in ("Origin Feat", "General Feat") else tier]: return
        self.selected_feats.append({"name": fn, "tier": tier})
        self.feat_vars[tier].set(""); self.show_feat_desc(fn); self._rebuild_feat_slots()

    def remove_feat(self):
        if not hasattr(self, "lst_feats"): return
        sel = self.lst_feats.curselection()
        if not sel: return
        idx = next(iter(sel)) - len(self._granted_origin_feats())
        if 0 <= idx < len(self.selected_feats):
            self.selected_feats.pop(idx); self._rebuild_feat_slots()

    def on_feat_list_select(self):
        sel = self.lst_feats.curselection()
        if sel:
            raw = self.lst_feats.get(next(iter(sel))).split(" [", 1).pop(0).strip()
            self.show_feat_desc(raw if raw in self.db.feat_lookup else raw.split(" (", 1).pop(0).strip())

    def _refresh_feat_dropdowns(self):
        if not hasattr(self, "feat_combos"): return
        rep = getattr(self.db, "repeatable_feats", set()) | {"Ability Score Improvement", "Skilled", "Elemental Adept"}
        chosen = {fn for _, fn, _, _, _ in self._all_active_feat_entries()}
        for t, cb in self.feat_combos.items():
            pool = list(self.db.feats_by_tier[t]) + (self.db.feats_by_tier["Fighting Style Feat"] if t == "General Feat" else [])
            avail = [""] + [fn for fn in sorted({r["Name"] for r in pool}) if (fn in rep or fn not in chosen) and self._feat_prereq_ok(fn)]
            cb.configure(values=avail); cb._full_values = avail
        if hasattr(self, "cb_custom_feat"):
            cur_cf = self.var_custom_feat.get().strip()
            avail_cf = [fn for fn in sorted(r["Name"] for r in self.db.feats_by_tier["Origin Feat"]) if fn == cur_cf or fn in rep or fn not in chosen]
            self.cb_custom_feat.configure(values=avail_cf); self.cb_custom_feat._full_values = avail_cf
    def on_feat_selected(self, tier):
        self._refresh_feat_dropdowns()
        self.show_feat_desc(self.feat_vars[tier].get())
        self.rebuild_feat_choices()





    def rebuild_feat_choices(self):
        if not hasattr(self, "frm_feat_choices"): return
        prev = {k: v.get() for k, v in self.feat_choice_vars.items()}
        for i, (fn_g, _, pre_sl) in enumerate(self._granted_origin_feats()):
            if pre_sl: prev[f"orig_{i}::spell_list"] = pre_sl
            elif "(" in fn_g and fn_g.endswith(")"):
                sub_t = fn_g.rsplit("(", 1)[-1].rstrip(")").strip()
                if sub_t in ("Cleric", "Druid", "Wizard"): prev[f"orig_{i}::spell_list"] = sub_t
        for w in self.frm_feat_choices.winfo_children(): w.destroy()
        self.feat_choice_vars, self._feat_skill_combos = {}, []
        row_idx = 0
        for slot_id, fname, tier, src_lbl, _ in self._all_active_feat_entries():
            cur_sub = {k.split("::", 1).pop(-1): val for k, val in prev.items() if k.startswith(f"{slot_id}::")}
            choices = self.db.get_feat_choices(fname, cur_sub)
            if not choices: continue
            ttk.Label(self.frm_feat_choices, text=f"{fname} ({src_lbl})", font=("Segoe UI", 9, "bold")).grid(row=row_idx, column=0, columnspan=2, sticky="w", pady=(6, 2))
            row_idx += 1
            for ch in choices:
                full_k = f"{slot_id}::{ch['key']}"
                opts = ch["options"]
                default_v = prev.get(full_k) if prev.get(full_k) in opts else (opts[0] if len(opts) == 1 else ("Wizard" if ch["kind"] == "spell_list" else ""))
                v = tk.StringVar(value=default_v)
                self.feat_choice_vars[full_k] = v
                ttk.Label(self.frm_feat_choices, text=f"  {ch['label']}").grid(row=row_idx, column=0, sticky="w", pady=2)
                cb = ttk.Combobox(self.frm_feat_choices, textvariable=v, values=opts, state="readonly", width=30)
                cb.grid(row=row_idx, column=1, sticky="w", padx=6, pady=2)
                cb.bind("<<ComboboxSelected>>", lambda e, k=ch["kind"]: self.on_feat_subchoice_changed(k))
                if ch["kind"] == "skill": self._feat_skill_combos.append((cb, v, opts))
                row_idx += 1
        if row_idx == 0:
            ttk.Label(self.frm_feat_choices, text="Add or grant a feat with options (e.g., Magic Initiate, Skilled, Resilient, Fey-Touched) to configure choices.", font=("Segoe UI", 8, "italic")).grid(row=0, column=0, sticky="w")
        else:
            btn_r = ttk.Frame(self.frm_feat_choices); btn_r.grid(row=row_idx, column=0, columnspan=2, sticky="ew", pady=(6, 0))
            ttk.Button(btn_r, text="Confirm Feat Options", command=self.confirm_feat_options).pack(side="left")
            self.lbl_feat_opt_status = ttk.Label(btn_r, text="", font=("Segoe UI", 8, "italic")); self.lbl_feat_opt_status.pack(side="left", padx=8)
        self.sync_feat_effects()
        self._refresh_feat_listbox()
    def on_feat_subchoice_changed(self, kind):


        if kind == "spell_list":


            self.rebuild_feat_choices()


        else:


            self.sync_feat_effects()





    def _feat_asi_bonuses(self):


        bonuses = {}


        for full_k, var in getattr(self, "feat_choice_vars", {}).items():


            if "::asi_" in full_k and var.get() in ABILITY_INDEX:


                ab = var.get()


                bonuses[ab] = bonuses.get(ab, 0) + 1


        return bonuses





    def _feat_granted_spell_sources(self):


        sources = {}


        for full_k, var in getattr(self, "feat_choice_vars", {}).items():


            val = var.get().strip()


            if val and any(tag in full_k for tag in ("::mi_", "::ft_", "::st_", "::fixed_sp")):


                slot_id = full_k.split("::", 1).pop(0)
                fname = next((fn for sid, fn, _, _, _ in self._all_active_feat_entries() if sid == slot_id), "Feat")


                sources.setdefault(val, fname)


        return sources





    def _feat_granted_spells(self):


        return list(self._feat_granted_spell_sources().keys())





    def sync_feat_effects(self):
        prev_fsk = getattr(self, "_prev_feat_skills", set())
        cur_fsk = {var.get().strip().lower() for fk, var in getattr(self, "feat_choice_vars", {}).items() if "::sk_" in fk and var.get().strip().lower() in SKILL_NAME_TO_CB}
        for old_sk in prev_fsk - cur_fsk:
            if old_sk not in getattr(self, "_prev_dropdown_skills", set()):
                self.prof_vars[SKILL_NAME_TO_CB[old_sk]].set(False)
        self._prev_feat_skills = cur_fsk
        for full_k, var in getattr(self, "feat_choice_vars", {}).items():


            val = var.get().strip()


            if not val:


                continue


            slot_id = full_k.split("::", 1).pop(0)
            fname = next((fn.lower() for sid, fn, _, _, _ in self._all_active_feat_entries() if sid == slot_id), "")


            if "::asi_" in full_k and "resilient" in fname and val in SAVE_TO_CB:


                self.prof_vars[SAVE_TO_CB[val]].set(True)


            elif ("::sk_" in full_k or "::exp_" in full_k) and val.lower() in SKILL_NAME_TO_CB:


                self.prof_vars[SKILL_NAME_TO_CB[val.lower()]].set(True)


        self._refresh_skill_dropdown_exclusions()
        self._rebuild_expertise_dropdowns()
        self.refresh_final_scores()


        self.refresh_spell_list_ui()


        for cat in ("Armor", "Weapons", "Magic Armor", "Magic Weapons"):


            if hasattr(self, "eq_combos") and cat in self.eq_combos:


                self.refresh_eq_dropdown(cat)





    def show_feat_desc(self, name):
        clean_f = re.sub(r"\s*\[[^\]]+\]$", "", (name or "")).strip()
        self._last_viewed_feat = clean_f
        row = self.db.get_choice_row(clean_f) or self.db.get_choice_row(re.sub(r"\s*\([^)]+\)$", "", clean_f).strip())
        self.txt_feat_desc.delete("1.0", "end")
        if row:
            txt_f = pick_condensed_text(row, "Max Shorthand") if self.var_condense.get() == "Max Shorthand" else format_reference_text(row, self.var_condense.get())
            self.txt_feat_desc.insert("1.0", f"{clean_f}\n\n{txt_f}")











    def refresh_eq_dropdown(self, cat):
        armor_rank = {"[H]": 0, "[M]": 1, "[L]": 2, "[L/M/H]": 3, "[Shield]": 4}
        weapon_rank = {"[Simple]": 0, "[Simple, Ranged]": 1, "[Martial]": 2, "[Martial, Ranged]": 3, "[Any]": 4}
        def sort_key(x):
            core_r = 0 if x.get("is_core_book", True) else 1
            if cat in ("Armor", "Magic Armor"): return (x.get("rarity_rank", 0), core_r, armor_rank.get(x["tag"], 9), x["name"])
            if cat in ("Weapons", "Magic Weapons"): return (x.get("rarity_rank", 0), core_r, weapon_rank.get(x["tag"], 9), x["name"])
            return (x.get("rarity_rank", 1), core_r, x["name"])
        arm_p, wep_p = self._get_equipment_proficiencies()
        items = [it for it in self.db.equipment_items if it["category"] == cat]
        if cat in ("Magic Armor", "Magic Weapons", "Wondrous Items", "Misc. Magic Items"):
            if getattr(self, "var_core_magic_only", None) and self.var_core_magic_only.get():
                items = [it for it in items if it.get("is_core_book", True)]
            rar_f = self.var_magic_rarity.get() if getattr(self, "var_magic_rarity", None) else "All"
            if rar_f and rar_f != "All":
                items = [it for it in items if it.get("rarity", "").lower() == rar_f.lower()]
            q_f = (self.var_magic_search.get() or "").strip().lower() if getattr(self, "var_magic_search", None) else ""
            if q_f:
                items = [it for it in items if q_f in it["name"].lower() or q_f in it.get("tag", "").lower()]
        if cat == "Armor" and arm_p:
            items = [it for it in items if it["tag"] in arm_p or it["tag"] == "[L/M/H]"]
        elif cat == "Weapons" and callable(wep_p):
            items = [it for it in items if wep_p(it) or it["tag"] == "[Any]"]
        items = sorted(items, key=sort_key)
        vals = []
        for it in items:
            if it["is_magic"]:
                r_tag = f"[{it.get('rarity', 'Common')}]"
                s_tag = "" if it.get("is_core_book", True) else f" [{it.get('source', '')}]"
                vals.append(f"{r_tag} {it['name']}{s_tag}" if cat in ("Wondrous Items", "Misc. Magic Items") else f"{it['name']} {r_tag}{s_tag}")
            else:
                vals.append(f"{it['name']} {it['tag']} ({it['cost_gp']:g} gp)")
        self.eq_combos[cat].configure(values=vals)

    def _item_from_label(self, label):
        s = (label or "").strip()
        if s.startswith("[") and "] " in s: s = s.split("] ", 1)[1]
        return self.db.equipment_lookup.get(s.split(" [", 1)[0])

    def _refresh_all_magic_dropdowns(self):
        q_f = (self.var_magic_search.get() or "").strip() if getattr(self, "var_magic_search", None) else ""
        for c in ("Magic Armor", "Magic Weapons", "Wondrous Items", "Misc. Magic Items"):
            self.refresh_eq_dropdown(c)
            cb = self.eq_combos.get(c)
            if cb:
                vals = list(cb.cget("values"))
                cb._full_values = vals
                if q_f and vals:
                    cb.set(vals[0]); self.on_eq_select(c)
                elif not q_f and cb.get() not in vals:
                    cb.set("")
        if hasattr(self, "lbl_magic_hits"):
            tot = sum(len(list(self.eq_combos[c].cget("values"))) for c in ("Magic Armor", "Magic Weapons", "Wondrous Items", "Misc. Magic Items") if c in self.eq_combos)
            self.lbl_magic_hits.configure(text=f"{tot} matching item(s) across categories" if q_f else "")

    def _eligible_variant_bases(self, it):
        if not it or not it.get("is_variant"): return []
        reqs = it.get("variant_requires") or []
        req_s = json.dumps(reqs).lower()
        bases = []
        for b in self.db.equipment_items:
            if b.get("is_magic"): continue
            bn, bt, bc = b["name"].lower(), b.get("tag", ""), b.get("category", "")
            ok = False
            for r in reqs:
                rt = str(r.get("type", "")).split("|")[0].upper()
                if r.get("weapon") and bc == "Weapons": ok = True
                elif r.get("armor") and bc == "Armor" and bt != "[Shield]": ok = True
                elif r.get("shield") and bt == "[Shield]": ok = True
                elif r.get("sword") and bc == "Weapons" and any(k in bn for k in ("sword", "rapier", "scimitar")): ok = True
                elif r.get("axe") and bc == "Weapons" and ("axe" in bn or "halberd" in bn): ok = True
                elif r.get("bow") and bc == "Weapons" and "bow" in bn and "crossbow" not in bn: ok = True
                elif r.get("crossbow") and bc == "Weapons" and "crossbow" in bn: ok = True
                elif r.get("net") and "net" in bn: ok = True
                elif rt == "LA" and bt == "[L]": ok = True
                elif rt == "MA" and bt == "[M]": ok = True
                elif rt == "HA" and bt == "[H]": ok = True
                elif rt == "S" and bt == "[Shield]": ok = True
                elif rt == "M" and bc == "Weapons" and "Ranged" not in bt: ok = True
                elif rt == "R" and bc == "Weapons" and "Ranged" in bt: ok = True
                elif rt in ("A", "AF") and bc == "Combat & Ammo": ok = True
                elif r.get("name") and r["name"].lower() == bn: ok = True
            if not reqs and ("weapon" in req_s or it["category"] == "Magic Weapons") and bc == "Weapons": ok = True
            if ok: bases.append(b)
        return sorted(bases, key=lambda x: x["name"])

    def _filter_evolving_text(self, text, state, tiers):
        if not text or not state or len(tiers) < 2: return text
        keep_idx = tiers.index(state) if state in tiers else 0
        allowed = set(tiers[:keep_idx + 1])
        out = []
        cur_tier = None
        for ln in text.splitlines():
            m = re.match(r"^\s*(Slumbering|Stirring|Wakened|Ascendant|Dormant|Awakened|Exalted)\b[:.\s-]*", ln)
            if m: cur_tier = m.group(1)
            if cur_tier is None or cur_tier in allowed:
                out.append(ln)
        return "\n".join(out).strip()

    def on_eq_select(self, cat):
        it = self._item_from_label(self.eq_combos[cat].get())
        if cat in self.eq_var_rows:
            lbl_sub, sub_cb, r_main, r_sub = self.eq_var_rows[cat]
            btn_add = self.eq_add_btns[cat]
            bases = self._eligible_variant_bases(it) if it else []
            if bases:
                sub_cb.configure(values=[b["name"] for b in bases])
                if sub_cb.get() not in [b["name"] for b in bases]: sub_cb.current(0)
                sub_cb.bind("<<ComboboxSelected>>", lambda e, c=cat: self.on_eq_select(c))
                lbl_sub.grid(row=r_sub, column=0, sticky="w", pady=(0, 3))
                sub_cb.grid(row=r_sub, column=1, padx=4, pady=(0, 3), sticky="ew")
                btn_add.grid(row=r_sub, column=2, padx=2, pady=(0, 3))
            else:
                sub_cb.set("")
                lbl_sub.grid_remove(); sub_cb.grid_remove()
                btn_add.grid(row=r_main, column=2, padx=2)
        self._last_magic_cat = cat
        if it:
            if hasattr(self, "lbl_eq_img"):
                self._set_preview_image(self.lbl_eq_img, "item", it.get("name", ""), 180, 145, "")
                if self.lbl_eq_img.cget("text") == "":
                    if not self.lbl_eq_img.winfo_ismapped(): self.lbl_eq_img.pack(before=self.txt_eq_desc, fill="x", pady=(0, 4))
                else:
                    self.lbl_eq_img.pack_forget()
            body = format_reference_text({'Original': it['original'], 'Condensed': it['condensed']}, self.var_condense.get())
            tiers = [t for t in ("Slumbering", "Stirring", "Wakened", "Ascendant") if re.search(rf"\b{t}\b", it.get("original", ""))] or [t for t in ("Dormant", "Awakened", "Exalted") if re.search(rf"\b{t}\b", it.get("original", ""))]
            if hasattr(self, "frm_evo_row"):
                if len(tiers) >= 2:
                    self.cb_evo_state["values"] = tiers
                    if self.var_evo_state.get() not in tiers: self.var_evo_state.set(next(iter(tiers)))
                    self.frm_evo_row.grid(row=10, column=0, columnspan=3, sticky="w", pady=(2, 0))
                    body = self._filter_evolving_text(body, self.var_evo_state.get(), tiers)
                else:
                    self.frm_evo_row.grid_remove()
            b_pick = self.eq_var_combos[cat].get().strip() if cat in getattr(self, "eq_var_combos", {}) else ""
            b_obj = self.db.equipment_lookup.get(b_pick) if b_pick else None
            b_txt = f"\n\n--- Base Item: {b_obj['name']} ---\n{format_reference_text({'Original': b_obj['original'], 'Condensed': b_obj['condensed']}, self.var_condense.get())}" if b_obj else ""
            self.txt_eq_desc.delete("1.0", "end")
            self.txt_eq_desc.insert("1.0", f"{it['name']} {it['tag']}\n\n{body}{b_txt}")

    def _sync_attunement_dropdowns(self):
        vals = [""] + sorted({it["name"] for it in self.equip_cart if it.get("attune")})
        for i, cb in enumerate(self.attune_combos):
            cb.configure(values=vals)
            if self.attune_vars[i].get() and self.attune_vars[i].get() not in vals:
                self.attune_vars[i].set("")

    def apply_starting_gear(self):





        self.equip_cart = [it for it in self.equip_cart if not it.get("is_starting")]





        if self.var_cls_start_eq.get():





            self.equip_cart += [{"name": l, "one_line": l, "cost_gp": 0.0, "is_magic": False, "attune": False, "is_starting": True} for l in self.db.class_meta.get(self.var_class.get(), {}).get("start_eq", [])]





        if self.var_bg_start_eq.get():





            self.equip_cart += [{"name": l, "one_line": l, "cost_gp": 0.0, "is_magic": False, "attune": False, "is_starting": True} for l in self.db.bg_meta.get(self.var_bg.get(), {}).get("start_eq", [])]





        self.lst_equip.delete(0, "end")





        for it in self.equip_cart:





            self.lst_equip.insert("end", it.get("one_line", it["name"]))





        self._sync_attunement_dropdowns()





        self.recalc_gold()


        self.refresh_final_scores()











    def _prompt_base_variant(self, it):
        is_w = it.get("category") == "Magic Weapons" and (it.get("tag") == "[Any]" or "Base Weapon Damage" in it.get("original", ""))
        is_a = it.get("category") == "Magic Armor" and it.get("tag") == "[L/M/H]"
        if not (is_w or is_a): return dict(it)
        pool = [b for b in self.db.equipment_items if b.get("category") == ("Weapons" if is_w else "Armor") and b.get("tag") != "[Shield]"]
        if not pool: return dict(it)
        dlg = tk.Toplevel(self); dlg.title(f"Choose Base {'Weapon' if is_w else 'Armor'}"); dlg.geometry("360x140"); dlg.transient(self); dlg.grab_set()
        ttk.Label(dlg, text=f"Select base {'weapon' if is_w else 'armor'} for {it['name']}:", padding=8).pack(anchor="w")
        cb = ttk.Combobox(dlg, values=[b["name"] for b in pool], state="readonly", width=38); cb.pack(padx=10, pady=4); cb.current(0)
        res = {"pick": None}
        def ok(): res["pick"] = cb.get(); dlg.destroy()
        ttk.Button(dlg, text="Confirm", command=ok).pack(pady=6)
        self.wait_window(dlg)
        base = next((b for b in pool if b["name"] == res["pick"]), None)
        if not base: return None
        merged = dict(it)
        merged["name"] = f"{it['name']} ({base['name']})"
        merged["tag"] = base["tag"]
        merged["original"] = f"{base.get('original', '')}\n--- Magic Variant: {it['name']} ---\n{it.get('original', '')}"
        return merged

    def add_equipment(self, cat):
        it = self._item_from_label(self.eq_combos[cat].get())
        if it:
            merged = dict(it)
            if cat in self.eq_var_combos and self.eq_var_combos[cat].get().strip():
                b_name = self.eq_var_combos[cat].get().strip()
                base = self.db.equipment_lookup.get(b_name)
                if base:
                    merged["name"] = f"{it['name']} ({base['name']})"
                    merged["tag"] = base["tag"]
                    merged["original"] = f"{base.get('original', '')}\n--- Magic Variant: {it['name']} ---\n{it.get('original', '')}"
            if hasattr(self, "frm_evo_row") and self.frm_evo_row.winfo_ismapped():
                st = self.var_evo_state.get().strip()
                tiers = list(self.cb_evo_state.cget("values"))
                if st and len(tiers) >= 2:
                    merged["name"] = f"{merged['name']} ({st})"
                    merged["original"] = self._filter_evolving_text(merged.get("original", ""), st, tiers)
                    merged["condensed"] = self._filter_evolving_text(merged.get("condensed", ""), st, tiers)
                self.frm_evo_row.grid_remove()
            self.equip_cart.append(merged)
            self.lst_equip.insert("end", f"{merged['name']} {merged['tag']}")
            if cat in self.eq_var_rows:
                lbl_sub, sub_cb, r_main, _ = self.eq_var_rows[cat]
                sub_cb.set(""); lbl_sub.grid_remove(); sub_cb.grid_remove()
                self.eq_add_btns[cat].grid(row=r_main, column=2, padx=2)
                self.eq_combos[cat].set("")
            self._sync_attunement_dropdowns()
            self.recalc_gold()
        self.refresh_final_scores()

    def remove_equipment(self):





        sel = self.lst_equip.curselection()





        if sel:





            self.lst_equip.delete(sel[0])





            self.equip_cart.pop(sel[0])





            self._sync_attunement_dropdowns()





            self.recalc_gold()


        self.refresh_final_scores()











    def recalc_gold(self):





        budget = (0.0 if self.var_cls_start_eq.get() else CLASS_STARTING_GOLD.get(self.var_class.get(), 100)) + (0.0 if self.var_bg_start_eq.get() else 50.0)





        try:





            if self.var_gold_override.get().strip():





                budget = float(self.var_gold_override.get().strip())





        except ValueError:





            pass





        self.lbl_gold.configure(text=f"Gold Wallet: {budget - sum(it['cost_gp'] for it in self.equip_cart if not it['is_magic']):.2f} GP (Budget: {budget:.2f} GP)")





    def _species_granted_spells(self):


        sp, sub, lvl = re.sub(r"\s*\[[^\]]+\]$", "", self.var_species.get()), self.var_species_sub.get(), self.var_level.get()


        table = {


            ("Elf", "Drow"): [(1, "Dancing Lights"), (3, "Faerie Fire"), (5, "Darkness")],


            ("Elf", "High Elf"): [(1, "Prestidigitation"), (3, "Detect Magic"), (5, "Misty Step")],


            ("Elf", "Wood Elf"): [(1, "Druidcraft"), (3, "Longstrider"), (5, "Pass without Trace")],


            ("Gnome", "Forest Gnome"): [(1, "Minor Illusion"), (1, "Speak with Animals")],


            ("Gnome", "Rock Gnome"): [(1, "Mending"), (1, "Prestidigitation")],


            ("Tiefling", "Abyssal"): [(1, "Thaumaturgy"), (1, "Poison Spray"), (3, "Ray of Sickness"), (5, "Hold Person")],


            ("Tiefling", "Chthonic"): [(1, "Thaumaturgy"), (1, "Chill Touch"), (3, "False Life"), (5, "Ray of Enfeeblement")],


            ("Tiefling", "Infernal"): [(1, "Thaumaturgy"), (1, "Fire Bolt"), (3, "Hellish Rebuke"), (5, "Darkness")],


            ("Aasimar", ""): [(1, "Light")],


        }


        picks = table.get((sp, sub), table.get((sp, ""), []))


        return [s for req_lvl, s in picks if lvl >= req_lvl and s in self.db.spell_lookup]





    def _is_always_prepared_source(self, src_name):
        sn = re.sub(r"\s*\[[^\]]+\]$", "", (src_name or "")).strip()
        sl = sn.lower()
        non_prep = (
            "mystic arcanum", "eldritch invocation", "gift of the depths", "trickster's escape",
            "shadow arts", "elementalism", "channel divinity", "wild shape", "natural recovery",
            "boon of ", "artificer initiate", "eldritch adept",
            "drow high magic", "fey teleportation", "svirfneblin magic", "wood elf magic",
        )
        if any(k in sl for k in non_prep):
            return False
        if sn in getattr(self.db, "feat_lookup", {}):
            if any(r.get("Name") == sn for r in self.db.feats_by_tier.get("Epic Boon Feat", [])):
                return False
            txt = (self.db.feat_lookup[sn].get("Original") or "").lower()
            return ("always prepared" in txt) or ("spell slot" in txt)
        if sn in getattr(self.db, "choice_lookup", {}):
            txt = (self.db.choice_lookup[sn].get("Original") or "").lower()
            return ("always prepared" in txt) or ("spell slot" in txt)
        return True

    def _always_prepared_granted_spells(self):
        excl = set(self._class_granted_spells())
        sp_clean = re.sub(r"\s*\[[^\]]+\]$", "", self.var_species.get()).strip()
        sp_row = next((r for r in self.db.sb_cond if r.get("Name", "").strip().lower() in (self.var_species.get().strip().lower(), sp_clean.lower())), None)
        sp_txt = (sp_row.get("Original") or "").lower() if sp_row else ""
        if not sp_txt or ("always prepared" in sp_txt) or ("spell slot" in sp_txt):
            excl.update(self._species_granted_spells())
        for s, src in {**self._class_subchoice_spells(), **self._feat_granted_spell_sources()}.items():
            if self._is_always_prepared_source(src):
                excl.add(s)
        return excl

    def _class_granted_spells(self):


        return self.db.get_auto_class_spells(self.var_class.get(), self.var_subclass.get(), self.var_level.get())





    def _fmt_spell_row(self, sp_name, tag=""):
        sp = self.db.spell_lookup.get(sp_name, {})
        lvl_raw = str(sp.get("Level", "0")).strip()
        lvl_lbl = "Cantrip" if lvl_raw in ("0", "") else f"Lvl {lvl_raw}"
        rng = (sp.get("Range") or "-").strip()
        dur_raw = (sp.get("Duration") or "-").strip()
        is_conc = "Yes" if ("conc" in dur_raw.lower() or "conc" in str(sp.get("Original", "")).lower()) else "No"
        dur_clean = re.sub(r"^Concentration,\s*up to\s*", "", dur_raw, flags=re.IGNORECASE).strip() or dur_raw
        suffix = f" [{tag}]" if tag else ""
        return f"{lvl_lbl} | {sp_name} | {rng} | {dur_clean} | Conc: {is_conc}{suffix}"

    def _parse_spell_row_name(self, row_txt):
        txt = re.sub(r"\s*\[[^\]]+\]$", "", (row_txt or "")).strip()
        parts = [p.strip() for p in txt.split("|")]
        return parts[1] if len(parts) >= 2 else txt

    def _get_spellcasting_caps(self):
        cls_n = re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip()
        sub_n = re.sub(r"\s*\[[^\]]+\]$", "", self.var_subclass.get()).strip().lower()
        lvl = max(1, min(20, int(self.var_level.get() or 1)))
        is_third = (cls_n == "Fighter" and "eldritch knight" in sub_n) or (cls_n == "Rogue" and "arcane trickster" in sub_n)
        if cls_n in ("Barbarian", "Fighter", "Monk", "Rogue") and not is_third:
            return "", 0, 0, 0
        if is_third:
            max_s = 0 if lvl < 3 else (1 if lvl < 7 else (2 if lvl < 13 else (3 if lvl < 19 else 4)))
            cant_cap = 0 if lvl < 3 else (2 if lvl < 10 else 3)
            prep_tbl = [0, 0, 0, 3, 4, 4, 4, 5, 6, 6, 7, 8, 8, 9, 10, 10, 11, 11, 11, 12, 13]
            return "Wizard", max_s, cant_cap, prep_tbl[lvl]
        if cls_n == "Warlock":
            prep_tbl = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14, 15, 15]
            return "Warlock", min(5, (lvl + 1) // 2), (2 if lvl < 4 else (3 if lvl < 10 else 4)), prep_tbl[lvl]
        if cls_n in ("Artificer", "Paladin", "Ranger"):
            cant_cap = (2 if lvl < 10 else (3 if lvl < 14 else 4)) if cls_n == "Artificer" else 0
            prep_tbl = [0, 2, 3, 4, 5, 6, 6, 7, 7, 9, 9, 10, 10, 11, 11, 12, 12, 14, 14, 15, 15]
            return cls_n, min(5, (lvl + 3) // 4), cant_cap, prep_tbl[lvl]
        max_s = min(9, (lvl + 1) // 2)
        if cls_n == "Wizard":
            prep_tbl = [0, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 18, 19, 21, 22, 23, 24, 25]
            return "Wizard", max_s, (3 if lvl < 4 else (4 if lvl < 10 else 5)), prep_tbl[lvl]
        if cls_n in ("Bard", "Sorcerer"):
            cant_cap = (2 if lvl < 4 else (3 if lvl < 10 else 4)) if cls_n == "Bard" else (4 if lvl < 4 else (5 if lvl < 10 else 6))
            prep_tbl = [0, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 18, 19, 20, 21, 22, 22, 22]
            return cls_n, max_s, cant_cap, prep_tbl[lvl]
        if cls_n in ("Cleric", "Druid"):
            prep_tbl = [0, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 16, 17, 18, 19, 20, 21, 22, 22, 22]
            return cls_n, max_s, (3 if lvl < 4 else (4 if lvl < 10 else 5)), prep_tbl[lvl]
        return cls_n, max_s, 4, 25
    def refresh_spell_list_ui(self):
        if not hasattr(self, "lst_spells"):
            return
        cls_spells, sp_spells = self._class_granted_spells(), self._species_granted_spells()
        ft_sources = {**self._class_subchoice_spells(), **self._feat_granted_spell_sources()}
        auto_excl = self._always_prepared_granted_spells()
        self.selected_spells = [s for s in self.selected_spells if s not in auto_excl]
        self.lst_spells.delete(0, "end")
        seen, rows = set(), []
        cls_tag = self.var_subclass.get() or self.var_class.get()
        for s in cls_spells:
            if s not in seen: seen.add(s); rows.append((s, cls_tag))
        for s in sp_spells:
            if s not in seen: seen.add(s); rows.append((s, self.var_species.get()))
        for s, fname in ft_sources.items():
            if s not in seen: seen.add(s); rows.append((s, fname))
        for s in self.selected_spells:
            if s not in seen: seen.add(s); rows.append((s, ""))
        rows.sort(key=lambda item: (int(str(self.db.spell_lookup.get(item[0], {}).get("Level", "0")).strip() or 0), item[1].lower(), item[0].lower()))
        for s, tag in rows:
            self.lst_spells.insert("end", self._fmt_spell_row(s, tag))
        if hasattr(self, "lbl_auto_spells"):
            base = self.lbl_auto_spells.cget("text").split(" | Auto-Granted:", 1).pop(0).split(" | Feat Spells:", 1).pop(0)
            granted = list(dict.fromkeys(cls_spells + sp_spells + list(ft_sources.keys())))
            self.lbl_auto_spells.configure(text=base + (f" | Auto-Granted: {', '.join(granted)}" if granted else ""))
        if hasattr(self, "refresh_combat_pane"): self.refresh_combat_pane()
        if hasattr(self, "wiz_cap_box"):
            cls_w = re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip()
            lvl_w = int(self.var_level.get() or 1)
            if cls_w == "Wizard" and lvl_w >= 18:
                self.wiz_cap_box.pack(before=self.lst_spells.master, fill="x", pady=4)
                for wk, sl_req in (("sm1", "1"), ("sm2", "2"), ("sig1", "3"), ("sig2", "3")):
                    pool = [s for s in self.db.get_spells_for_class("Wizard", 3) if str(self.db.spell_lookup.get(s, {}).get("Level", "")) == sl_req]
                    self.wiz_cap_cbs[wk].configure(values=[""] + pool, state="normal" if (sl_req != "3" or lvl_w >= 20) else "disabled")
            else:
                self.wiz_cap_box.pack_forget()
        if hasattr(self, "spell_lvl_cbs"):
            spell_cls, max_s, cant_cap, prep_cap = self._get_spellcasting_caps()
            cant_used = sum(1 for s in self.selected_spells if str(self.db.spell_lookup.get(s, {}).get("Level", "0")).strip() in ("0", ""))
            prep_used = len(self.selected_spells) - cant_used
            self.lbl_spell_caps.configure(text="No Class Spellcasting at Current Level" if (not spell_cls or (cant_cap == 0 and prep_cap == 0)) else f"Cantrips: {cant_used} / {cant_cap}  |  Prepared Spells (Lvl 1-{max_s}): {prep_used} / {prep_cap}")
            excl_s = auto_excl | set(cls_spells) | set(sp_spells) | set(ft_sources.keys()) | set(self.selected_spells)
            all_cls_sp = self.db.get_spells_for_class(spell_cls, max_s) if (spell_cls and (cant_cap > 0 or prep_cap > 0)) else []
            by_lvl = {i: [] for i in range(10)}
            for s in all_cls_sp:
                if s not in excl_s:
                    sl = int(str(self.db.spell_lookup.get(s, {}).get("Level", "0")).strip() or 0)
                    if 0 <= sl <= 9: by_lvl[sl].append(s)
            for sl in range(10):
                cb, btn = self.spell_lvl_cbs[sl], self.spell_lvl_btns[sl]
                allowed = bool(spell_cls) and ((sl == 0 and cant_cap > 0) or (1 <= sl <= max_s and prep_cap > 0))
                at_cap = (sl == 0 and cant_used >= cant_cap) or (sl >= 1 and prep_used >= prep_cap)
                if not allowed:
                    cb.set(""); cb.configure(values=[], state="disabled"); btn.configure(state="disabled")
                else:
                    cb.configure(values=by_lvl[sl], state="readonly"); cb._full_values = list(by_lvl[sl])
                    if cb.get() not in by_lvl[sl]: cb.set("")
                    btn.configure(state="disabled" if at_cap else "normal")

    def show_spell_desc(self, name):
        clean_name = self._parse_spell_row_name(name)
        if not clean_name: return
        self._last_viewed_spell = clean_name
        sp = self.db.spell_lookup.get(clean_name)
        if hasattr(self, "lbl_spell_img"):
            self._set_preview_image(self.lbl_spell_img, "spell", clean_name, 200, 165, "")
            if self.lbl_spell_img.cget("text") == "":
                if not self.lbl_spell_img.winfo_ismapped(): self.lbl_spell_img.pack(before=self.txt_spell_desc, fill="x", pady=(0, 6))
            else:
                self.lbl_spell_img.pack_forget()
        self.txt_spell_desc.delete("1.0", "end")
        if sp:
            cm = self.var_condense.get()
            body = pick_condensed_text(sp, "Max Shorthand") if cm == "Max Shorthand" else format_reference_text(sp, cm)
            self.txt_spell_desc.insert("1.0", f"{clean_name} (Lvl {sp.get('Level','')})\n{sp.get('Cast_Time','')} | {sp.get('Range','')} | {sp.get('Duration','')}\n\n{body}")

    def add_spell(self, sl=0):
        cb = self.spell_lvl_cbs.get(sl) if hasattr(self, "spell_lvl_cbs") else None
        val = self._parse_spell_row_name(cb.get() if cb else "")
        if not val or val in self.selected_spells: return
        _, _, cant_cap, prep_cap = self._get_spellcasting_caps()
        cant_used = sum(1 for s in self.selected_spells if str(self.db.spell_lookup.get(s, {}).get("Level", "0")).strip() in ("0", ""))
        prep_used = len(self.selected_spells) - cant_used
        if (sl == 0 and cant_used >= cant_cap) or (sl >= 1 and prep_used >= prep_cap): return
        self.selected_spells.append(val)
        if cb: cb.set("")
        self.refresh_spell_list_ui()

    def remove_spell(self):
        sel = self.lst_spells.curselection()
        if sel:
            sp_name = self._parse_spell_row_name(self.lst_spells.get(sel))
            if sp_name in self.selected_spells:
                self.selected_spells.remove(sp_name)
                self.refresh_spell_list_ui()











    def on_spell_list_select(self):





        sel = self.lst_spells.curselection()





        if sel:





            self.show_spell_desc(self.lst_spells.get(sel[0]).split(" [", 1).pop(0))











    def toggle_bio_inputs(self):
        (self.ent_align.pack_forget(), self.cb_align.pack(side="left", padx=6)) if self.var_align_dd.get() else (self.cb_align.pack_forget(), self.ent_align.pack(side="left", padx=6))

    def _compute_language_rules(self):
        cls_l, sub_l, sp_l = self.var_class.get().lower(), self.var_subclass.get().lower(), self.var_species.get().lower()
        auto = ["Common"]
        if "rogue" in cls_l: auto.append("Thieves' Cant")
        if "druid" in cls_l: auto.append("Druidic")
        if "dragonborn" in sp_l or ("sorcerer" in cls_l and "draconic" in sub_l): auto.append("Draconic")
        bonus_picks = 2 + (1 if any("linguist" in fn.lower() for _, fn, _, _, _ in self._all_active_feat_entries()) else 0)
        return auto, len(auto) + bonus_picks

    def _sync_lang_widgets(self, langs_list):
        auto, max_langs = self._compute_language_rules()
        clean = list(dict.fromkeys(auto + [x.strip() for x in langs_list if x.strip()]))
        if hasattr(self, "lst_langs_tab2"):
            self.lst_langs_tab2.delete(0, "end")
            for lg in clean: self.lst_langs_tab2.insert("end", lg)
        if hasattr(self, "cb_lang_tab2"):
            avail = [l for l in LANGUAGES_2024 if l not in clean]
            self.cb_lang_tab2.configure(values=avail); self.cb_lang_tab2._full_values = avail
            if self.cb_lang_tab2.get() not in avail: self.cb_lang_tab2.set("")
        if hasattr(self, "lang_box"):
            self.lang_box.configure(text=f"Languages ({len(clean)} / {max_langs} Known — Auto: {', '.join(auto)})")
        if hasattr(self, "txt_langs"):
            self.txt_langs.delete("1.0", "end"); self.txt_langs.insert("1.0", ", ".join(clean))
    def add_language_tab2(self):
        lg = self.cb_lang_tab2.get().strip()
        if lg:
            _, max_langs = self._compute_language_rules()
            cur = list(self.lst_langs_tab2.get(0, "end"))
            if lg not in cur: self._sync_lang_widgets(cur + [lg])
            self.cb_lang_tab2.set("")
    def add_custom_language(self):
        lg = (self.var_custom_lang.get() or "").strip()
        if lg:
            _, max_langs = self._compute_language_rules()
            cur = list(self.lst_langs_tab2.get(0, "end"))
            if lg not in cur:
                self._sync_lang_widgets(cur + [lg])
                self.var_custom_lang.set("")
    def remove_language_tab2(self):
        sel = self.lst_langs_tab2.curselection()
        if sel:
            auto, _ = self._compute_language_rules()
            cur = list(self.lst_langs_tab2.get(0, "end"))
            val = cur[next(iter(sel))]
            if val not in auto: cur.pop(next(iter(sel))); self._sync_lang_widgets(cur)
    def _compute_auto_wt_profs(self):
        out = []
        if self.var_class.get() or self._all_active_feat_entries():
            arm_p, _ = self._get_equipment_proficiencies()
            if "[L]" in arm_p: out.append("Light Armor")
            if "[M]" in arm_p: out.append("Medium Armor")
            if "[H]" in arm_p: out.append("Heavy Armor")
            if "[Shield]" in arm_p: out.append("Shields")
        cmeta = self.db.class_meta.get(self.var_class.get()) or self.db.class_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip(), {})
        for w in cmeta.get("weapon_profs", []):
            wc = strip_5etools(str(w)).title()
            if wc: out.append(wc)
        sub_l = self.var_subclass.get().lower()
        choices_l = {v.get().strip().lower() for v in self.dynamic_choice_vars.values() if v.get().strip()}
        feats_l = {fn.lower() for _, fn, _, _, _ in self._all_active_feat_entries()}
        if ("martial weapons" not in [x.lower() for x in out]) and (
            "weapon master" in feats_l or "protector" in choices_l or "warden" in choices_l
            or (int(self.var_level.get() or 1) >= 3 and any(k in sub_l for k in ("battle smith", "valor", "swords", "war domain", "bladesinger")))
        ):
            out.append("Martial Weapons")
        out.extend(self._get_species_meta(self.var_species.get()).get("tools", []))
        bg_cur = self.var_bg.get()
        if bg_cur == "Custom Background (2024 DMG)" and self.var_custom_tool.get().strip():
            out.append(self.var_custom_tool.get().strip())
        elif bg_cur:
            out.extend((self.db.bg_meta.get(bg_cur) or {}).get("tools", []))
        out.extend(cmeta.get("tools", []))
        if re.sub(r"\s*\[[^\]]+\]$", "", self.var_class.get()).strip() == "Artificer" and int(self.var_level.get() or 1) >= 3 and not self._has_smiths_tools():
            out.append("Smith's Tools")
        sub_cur, lvl_cur = self.var_subclass.get().strip(), int(self.var_level.get() or 1)
        if sub_cur and lvl_cur >= 3:
            known_tools = ["Alchemist's Supplies", "Brewer's Supplies", "Calligrapher's Supplies", "Carpenter's Tools", "Cartographer's Tools", "Cobbler's Tools", "Cook's Utensils", "Disguise Kit", "Forgery Kit", "Glassblower's Tools", "Herbalism Kit", "Jeweler's Tools", "Leatherworker's Tools", "Mason's Tools", "Navigator's Tools", "Painter's Supplies", "Poisoner's Kit", "Potter's Tools", "Smith's Tools", "Thieves' Tools", "Tinker's Tools", "Weaver's Tools", "Woodcarver's Tools"]
            sub_blob = "\n".join(f"{ft.get('Name','')}: {ft.get('Original','')}" for ft in self.db.get_auto_class_features(self.var_class.get(), sub_cur, lvl_cur) if ft.get("Type") == "subclassFeature").lower()
            if "heavy armor" in sub_blob and "Heavy Armor" not in out: out.append("Heavy Armor")
            if "medium armor" in sub_blob and "Medium Armor" not in out: out.append("Medium Armor")
            if "shield" in sub_blob and "proficiency" in sub_blob and "Shields" not in out: out.append("Shields")
            for kt in known_tools:
                if kt.lower() in sub_blob and kt not in out: out.append(kt)
        for st in (getattr(self, "species_prof_vars", {}), getattr(self, "bg_prof_vars", {}), getattr(self, "class_prof_vars", {})):
            out.extend(v.get().strip() for k, v in st.items() if ("_tl_" in k or "tool" in k.lower()) and v.get().strip())
        clean_out = [re.sub(r"(?<=['’])([A-Z])", lambda m: m.group(1).lower(), p.strip()) for p in out if p.strip()]
        return [p for p in dict.fromkeys(clean_out) if p not in self.removed_auto_wt_profs]
    def refresh_wt_prof_list(self):
        if hasattr(self, "lst_wt_profs"):
            self.lst_wt_profs.delete(0, "end")
            for p in dict.fromkeys(self._compute_auto_wt_profs() + self.manual_wt_profs): self.lst_wt_profs.insert("end", p)
    def add_wt_prof(self):
        val = self.cb_wt_prof.get().strip()
        if val:
            self.removed_auto_wt_profs.discard(val)
            if val not in self.manual_wt_profs: self.manual_wt_profs.append(val)
            self.cb_wt_prof.set(""); self.refresh_wt_prof_list()
    def remove_wt_prof(self):
        sel = self.lst_wt_profs.curselection()
        if sel:
            val = self.lst_wt_profs.get(next(iter(sel)))
            if val in self.manual_wt_profs: self.manual_wt_profs.remove(val)
            else: self.removed_auto_wt_profs.add(val)
            self.refresh_wt_prof_list()
    def add_selected_attack(self):
        sel = self.lst_combat.curselection()
        if sel and len(self.selected_attacks) < 6:
            idx = next(iter(sel))
            ln = self.lst_combat.get(idx).strip()
            if idx + 1 < self.lst_combat.size() and self.lst_combat.get(idx + 1).startswith("    | "):
                ln = f"{ln} | {self.lst_combat.get(idx + 1).strip().lstrip('| ')}"
            if ln.startswith("*") and ln not in self.selected_attacks:
                self.selected_attacks.append(ln); self.lst_selected_attacks.delete(0, "end")
                for a in self.selected_attacks: self.lst_selected_attacks.insert("end", a)
    def remove_selected_attack(self):
        sel = self.lst_selected_attacks.curselection()
        if sel:
            self.selected_attacks.pop(next(iter(sel))); self.lst_selected_attacks.delete(0, "end")
            for a in self.selected_attacks: self.lst_selected_attacks.insert("end", a)

    def add_language(self):





        lang, cur = self.cb_lang.get().strip(), self.txt_langs.get("1.0", "end").strip()





        if lang and lang not in cur:





            self.txt_langs.delete("1.0", "end")





            self.txt_langs.insert("1.0", f"{cur}, {lang}" if cur else lang)











    def _active_spell_ability(self):
        cls_n = re.sub(r"\s*\[[^\]]+\]$", "", getattr(self, "committed_class", "") or self.var_class.get()).strip()
        sub_n = re.sub(r"\s*\[[^\]]+\]$", "", getattr(self, "committed_subclass", "") or self.var_subclass.get()).strip().lower()
        ab_map = {"Artificer": "Intelligence", "Wizard": "Intelligence", "Cleric": "Wisdom", "Druid": "Wisdom", "Ranger": "Wisdom", "Bard": "Charisma", "Paladin": "Charisma", "Sorcerer": "Charisma", "Warlock": "Charisma"}
        if cls_n in ab_map: return ab_map[cls_n]
        if (cls_n == "Fighter" and "eldritch knight" in sub_n) or (cls_n == "Rogue" and "arcane trickster" in sub_n): return "Intelligence"
        for k, v in getattr(self, "feat_choice_vars", {}).items():
            if "::spell_ability" in k and v.get().strip():
                ab = v.get().strip()
                return {"INT": "Intelligence", "WIS": "Wisdom", "CHA": "Charisma"}.get(ab[:3].upper(), ab)
        return ""

    def _active_spell_slots(self):
        cls_n = re.sub(r"\s*\[[^\]]+\]$", "", getattr(self, "committed_class", "") or self.var_class.get()).strip()
        sub_n = re.sub(r"\s*\[[^\]]+\]$", "", getattr(self, "committed_subclass", "") or self.var_subclass.get()).strip().lower()
        lvl = max(1, min(20, int(self.var_level.get() or 1)))
        if cls_n == "Warlock":
            cnt = 1 if lvl == 1 else (2 if lvl < 11 else (3 if lvl < 17 else 4))
            sl = 1 if lvl < 3 else (2 if lvl < 5 else (3 if lvl < 7 else (4 if lvl < 9 else 5)))
            return {str(sl): cnt}
        if cls_n in ("Bard", "Cleric", "Druid", "Sorcerer", "Wizard"): eff = lvl
        elif cls_n in ("Artificer", "Paladin", "Ranger"): eff = (lvl + 1) // 2
        elif (cls_n == "Fighter" and "eldritch knight" in sub_n and lvl >= 3) or (cls_n == "Rogue" and "arcane trickster" in sub_n and lvl >= 3): eff = (lvl + 2) // 3
        else: eff = 0
        tbl = {1:{1:2},2:{1:3},3:{1:4,2:2},4:{1:4,2:3},5:{1:4,2:3,3:2},6:{1:4,2:3,3:3},7:{1:4,2:3,3:3,4:1},8:{1:4,2:3,3:3,4:2},9:{1:4,2:3,3:3,4:3,5:1},10:{1:4,2:3,3:3,4:3,5:2},11:{1:4,2:3,3:3,4:3,5:2,6:1},12:{1:4,2:3,3:3,4:3,5:2,6:1},13:{1:4,2:3,3:3,4:3,5:2,6:1,7:1},14:{1:4,2:3,3:3,4:3,5:2,6:1,7:1},15:{1:4,2:3,3:3,4:3,5:2,6:1,7:1,8:1},16:{1:4,2:3,3:3,4:3,5:2,6:1,7:1,8:1},17:{1:4,2:3,3:3,4:3,5:2,6:1,7:1,8:1,9:1},18:{1:4,2:3,3:3,4:3,5:3,6:1,7:1,8:1,9:1},19:{1:4,2:3,3:3,4:3,5:3,6:2,7:1,8:1,9:1},20:{1:4,2:3,3:3,4:3,5:3,6:2,7:2,8:1,9:1}}
        return {str(k): v for k, v in tbl.get(eff, {}).items()}

    def load_persona_file(self):
        import json as _json
        p = filedialog.askopenfilename(filetypes=[("Persona Sheet or JSON", "*.pdf *.json"), ("PDF files", "*.pdf"), ("JSON files", "*.json")])
        if not p: return
        st = None
        if p.lower().endswith(".json"):
            with open(p, "r", encoding="utf-8") as f: st = _json.load(f)
        else:
            d = pymupdf.open(p); kw = (d.metadata or {}).get("keywords", ""); d.close()
            if "PERSONA_STATE:" in kw: st = _json.loads(kw.split("PERSONA_STATE:", 1)[1])
        if not st:
            messagebox.showwarning("Load Persona", "No saved persona state found in that file."); return
        self.var_level.set(int(st.get("level", 1))); self.var_name.set(st.get("name", ""))
        self.var_condense.set(st.get("condense_mode", "Condensed"))
        if st.get("class") in self.db.classes: self.var_class.set(st["class"]); self.committed_class = st["class"]
        if st.get("subclass"): self.var_subclass.set(st["subclass"]); self.committed_subclass = st["subclass"]
        sp_raw = re.sub(r"\s*\([^)]+\)$", "", st.get("species", "")).strip()
        if sp_raw: self.var_species.set(sp_raw); self.committed_species = sp_raw
        bg_raw = st.get("background", "")
        if bg_raw.startswith("Custom ("): self.var_bg.set("Custom Background (2024 DMG)"); self.committed_bg = "Custom Background (2024 DMG)"
        elif bg_raw: self.var_bg.set(bg_raw); self.committed_bg = bg_raw
        for ab, val in (st.get("scores") or {}).items():
            if ab in self.score_vars: self.score_vars[ab].set(int(val))
        if st.get("max_hp"): self.var_hp.set(int(st["max_hp"])); self.committed_hp = int(st["max_hp"])
        self.selected_feats = [{"name": fn, "tier": "General Feat"} for fn in (st.get("feats") or []) if fn in self.db.feat_lookup]
        self.selected_spells = list(st.get("spells") or [])
        self.selected_attacks = list(st.get("selected_attacks") or [])
        self.manual_wt_profs = list(st.get("wt_proficiencies") or [])
        self.txt_appear.delete("1.0", "end"); self.txt_appear.insert("1.0", st.get("appearance", ""))
        self.txt_backstory.delete("1.0", "end"); self.txt_backstory.insert("1.0", st.get("backstory", ""))
        if st.get("languages") and hasattr(self, "_sync_lang_widgets"):
            self._sync_lang_widgets([x.strip() for x in st["languages"].split(",") if x.strip()])
        self.on_core_change()
        p_set, e_set = set(st.get("proficiencies") or []), set(st.get("expertise") or [])
        for cb_k, v in self.prof_vars.items(): v.set(cb_k in p_set)
        for cb_k, v in getattr(self, "exp_vars", {}).items(): v.set(cb_k in e_set)
        self.refresh_final_scores(); self.refresh_preview()

    def _build_sheet_attacks_payload(self):
        rows = []
        raw_list = list(getattr(self, "selected_attacks", [])) or ([f"{self.lst_combat.get(i).strip()} | {self.lst_combat.get(i+1).strip().lstrip('| ')}" if (i + 1 < self.lst_combat.size() and self.lst_combat.get(i+1).startswith("    | ")) else self.lst_combat.get(i).strip() for i in range(self.lst_combat.size()) if self.lst_combat.get(i).strip().startswith("*")][:6] if hasattr(self, "lst_combat") else [])
        for row_s in raw_list[:6]:
            parts = [p.strip() for p in row_s.lstrip("* ").split("|")]
            if len(parts) >= 2 and ":" in parts[0]:
                nm, bon = parts[0].split(":", 1)
                bon = bon.replace("to hit", "").strip()
                dmg = parts[1]
                notes = " | ".join(parts[2:])
                rows.append({"name": nm.strip(), "bonus": bon, "damage": dmg, "notes": notes})
        return rows

    def gather_state(self):





        bg_val = f"Custom ({self.var_custom_feat.get()})" if self.var_bg.get() == "Custom Background (2024 DMG)" else self.var_bg.get()





        return {"attacks": self._build_sheet_attacks_payload(), "condense_mode": self.var_condense.get(), "custom_sheet_features": (self.txt_ref.get("1.0", "end").strip() if (self.var_condense.get() == "Max Shorthand" and getattr(self, "_ref_user_edited", False)) else ""), "level": self.var_level.get(), "name": self.var_name.get().strip() or "Unnamed Persona", "class": getattr(self, "committed_class", "") or self.var_class.get(), "subclass": getattr(self, "committed_subclass", "") or self.var_subclass.get(), "species": (lambda _s: f"{_s} ({", ".join(x for x in (self.var_species_sub.get(), self.var_species_size.get()) if x)})" if (self.var_species_sub.get() or self.var_species_size.get()) else _s)(re.sub(r"\s*\[[^\]]+\]$", "", getattr(self, "committed_species", self.var_species.get()))), "background": (f"Custom ({self.var_custom_feat.get()})" if getattr(self, "committed_bg", self.var_bg.get()) == "Custom Background (2024 DMG)" else getattr(self, "committed_bg", self.var_bg.get())), "scores": {ab: min(30 if any(fk.startswith("sel_") and next((t for sid, _, t, _, _ in self._all_active_feat_entries() if sid == fk.split("::", 1)[0]), "") == "Epic Boon Feat" and "::asi_" in fk and v.get() == ab for fk, v in getattr(self, "feat_choice_vars", {}).items()) else 20, int(self.tk.globalgetvar(self.score_vars[ab]._name) or 10) + self._custom_bg_asi_bonuses().get(ab, 0) + self._feat_asi_bonuses().get(ab, 0)) for ab in ABILITY_INDEX}, "max_hp": getattr(self, "committed_hp", int(self.tk.globalgetvar(self.var_hp._name) or 10)), "ac1": getattr(self, "_computed_ac1", None), "ac2": getattr(self, "_computed_ac2", None), "mage_armor_slot_spent": getattr(self, "_ma_slot_spent", False), "shield": any(it.get("tag") == "[Shield]" for it in self.equip_cart), "proficiencies": [cb for cb, v in self.prof_vars.items() if v.get()], "expertise": [cb for cb, v in getattr(self, "exp_vars", {}).items() if v.get()], "class_choices": getattr(self, "committed_class_choices", [v.get().strip() for v in self.dynamic_choice_vars.values() if v.get().strip()]), "feats": [fn for _, fn, _, _, _ in self._all_active_feat_entries()], "wt_proficiencies": list(self.lst_wt_profs.get(0, "end")) if hasattr(self, "lst_wt_profs") else [], "equipment": [{"one_line": it["one_line"], "is_replicated": bool(it.get("is_replicated"))} for it in self.equip_cart], "attunements": [v.get().strip() for v in self.attune_vars if v.get().strip()], "spellcasting_ability": self._active_spell_ability(), "spell_slots": self._active_spell_slots(), "spells": sorted(dict.fromkeys(self._class_granted_spells() + list(self._class_subchoice_spells().keys()) + self._species_granted_spells() + self._feat_granted_spells() + list(self.selected_spells) + [v.get().strip() for v in getattr(self, "wiz_cap_vars", {}).values() if v.get().strip()]), key=lambda s: (int(str(self.db.spell_lookup.get(s, {}).get("Level", "0")).strip() or 0), (self.var_subclass.get() or self.var_class.get() if s in self._class_granted_spells() else (self.var_species.get() if s in self._species_granted_spells() else ({**self._class_subchoice_spells(), **self._feat_granted_spell_sources()}.get(s, "")))).lower(), s.lower())), "appearance": self.txt_appear.get("1.0", "end").strip(), "backstory": self.txt_backstory.get("1.0", "end").strip(), "alignment": self.var_align_choice.get() if self.var_align_dd.get() else self.ent_align.get().strip(), "languages": ", ".join(self.lst_langs_tab2.get(0, "end")) if hasattr(self, "lst_langs_tab2") else "Common", "selected_attacks": list(getattr(self, "selected_attacks", []))}











    def _render_preview_images(self, target_w=None):
        tmp = os.path.join(tempfile.gettempdir(), "persona_preview.pdf")
        render_persona_pdf(self.gather_state(), self.db, tmp)
        doc = pymupdf.open(tmp)
        imgs = []
        for p in doc:
            dpi = max(72, min(140, int((target_w - 36) / max(1.0, p.rect.width / 72.0)))) if target_w and target_w > 120 else 115
            imgs.append(tk.PhotoImage(data=p.get_pixmap(dpi=dpi, annots=True).tobytes("ppm")))
        doc.close()
        return imgs

    def refresh_preview(self):
        self.nb.select(self.tabs[7])
        self.update_idletasks()
        cw = max(560, int(self.preview_canvas.winfo_width() * getattr(self, "_preview_zoom", 1.0)))
        self._preview_imgs = self._render_preview_images(target_w=cw)
        self.preview_canvas.delete("all")
        y_off, max_w = 12, 0
        for img in self._preview_imgs:
            x_off = max(12, (max(560, self.preview_canvas.winfo_width()) - img.width()) // 2)
            self.preview_canvas.create_image(x_off, y_off, anchor="nw", image=img)
            y_off += img.height() + 16
            max_w = max(max_w, x_off + img.width() + 12)
        self.preview_canvas.configure(scrollregion=(0, 0, max(cw, max_w), y_off))
        self.preview_canvas.yview_moveto(0)

    def popout_preview(self):





        win = tk.Toplevel(self)





        win.title("Persona Sheet Preview - Page 1 & Page 2")





        win.geometry("1380x900")





        cv = tk.Canvas(win, bg="#2b2b2b")





        cv.pack(fill="both", expand=True)





        win._imgs = self._render_preview_images()





        x_off = 12





        for img in win._imgs:





            cv.create_image(x_off, 12, anchor="nw", image=img)





            x_off += img.width() + 16











    def export_pdf(self):





        state = self.gather_state()





        safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in state["name"]).strip() or "Persona"





        out_path = os.path.join(PERSONAS_DIR, f"{safe}.pdf")





        render_persona_pdf(state, self.db, out_path)





        messagebox.showinfo("Persona Exported", f"Saved Persona PDF to:\n{out_path}")

















if __name__ == "__main__":
    app = PersonaSanctumApp()
    app.mainloop()

