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





    render_persona_pdf,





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
            return bool(b.get("is_homebrew") or sid in {"LFL", "WOW", "GGR", "MOT", "SCC", "AAG", "BAM"} or sid.startswith("PS-") or any(k in nm for k in ("lorwyn", "warcraft", "universes beyond", "ravnica", "theros", "strixhaven", "spelljammer")))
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





        self.var_name = tk.StringVar()





        self.var_class = tk.StringVar()





        self.var_subclass = tk.StringVar()





        self.var_species = tk.StringVar()





        self.var_species_sub = tk.StringVar()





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
        self.var_hp.trace_add("write", lambda *a: self.refresh_reference_pane() if hasattr(self, "refresh_reference_pane") else None)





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
        titles = ["1. Sources & Edition", "2. Identity, Species, Background & Class", "3. Stats & Skills", "4. Feats", "5. Equipment & Attunement", "6. Spells", "7. Bio & Persona", "8. Preview"]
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


            if full is None or (cur and not getattr(cb, "_is_filtering", False) and not cb.get().strip() and cur != full):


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


                if self.focus_get() != self._ac_list:


                    _hide_pop()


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
        specs = [(panes, "5.0e / 2014 Sources", self.var_all_2014, "2014", self.books_2014, {"side": "left", "fill": "both", "expand": True, "padx": 6}), (panes, "5.5e / 2024 Sources", self.var_all_2024, "2024", self.books_2024, {"side": "left", "fill": "both", "expand": True, "padx": 6}), (ub_col, "Universes Beyond & HB (5.5e / 2024)", self.var_all_ub_2024, "ub24", self.books_ub_2024, {"side": "top", "fill": "both", "expand": True, "pady": (0, 4)}), (ub_col, "Universes Beyond & HB (5.0e / 2014)", self.var_all_ub_2014, "ub14", self.books_ub_2014, {"side": "top", "fill": "both", "expand": True, "pady": (4, 0)})]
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





        left = ttk.Frame(self.tabs[1], padding=(4, 6))
        left.pack(side="left", fill="both", expand=True)
        right = ttk.LabelFrame(self.tabs[1], text="Species, Background, Class & Choice Reference", padding=6)
        right.pack(side="right", fill="both", expand=True, padx=(2, 6), pady=6)





        self.txt_ref = scrolledtext.ScrolledText(right, wrap="word", font=("Segoe UI", 9))





        self.txt_ref.pack(fill="both", expand=True)











        top_cols = ttk.Frame(left)





        top_cols.pack(fill="x", pady=2)





        col1 = ttk.LabelFrame(top_cols, text="Identity, Species & Background", padding=5)
        col1.pack(side="left", fill="both", expand=True, padx=(0, 2))
        col2 = ttk.LabelFrame(top_cols, text="Class & Subclass", padding=5)
        col2.pack(side="left", fill="both", expand=True, padx=(2, 0))











        ttk.Label(col1, text="Level (1-20):").grid(row=0, column=0, sticky="w", pady=3)





        ttk.Spinbox(col1, from_=1, to=20, textvariable=self.var_level, width=8, command=self.on_core_change).grid(row=0, column=1, sticky="w", pady=3)





        ttk.Label(col1, text="Persona Name:").grid(row=1, column=0, sticky="w", pady=3)





        ttk.Entry(col1, textvariable=self.var_name, width=26).grid(row=1, column=1, sticky="w", pady=3)





        ttk.Label(col1, text="Species:").grid(row=2, column=0, sticky="w", pady=3)





        self.cb_species = ttk.Combobox(col1, textvariable=self.var_species, values=self.db.species_list, state="readonly", width=24)





        self.cb_species.grid(row=2, column=1, sticky="w", pady=3)





        self.cb_species.bind("<<ComboboxSelected>>", lambda e: self.on_core_change())





        self.frm_species_sub = ttk.Frame(col1)





        self.frm_species_sub.grid(row=3, column=0, columnspan=2, sticky="ew", pady=2)
        self.frm_species_profs = ttk.Frame(col1)
        self.frm_species_profs.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(2, 0))





        ttk.Label(col1, text="Background:").grid(row=5, column=0, sticky="w", pady=3)





        self.cb_bg = ttk.Combobox(col1, textvariable=self.var_bg, values=["Custom Background (2024 DMG)"] + self.db.backgrounds_list, state="readonly", width=24)





        self.cb_bg.grid(row=5, column=1, sticky="w", pady=3)





        self.cb_bg.bind("<<ComboboxSelected>>", lambda e: self.on_core_change())











        self.frm_custom_bg = ttk.LabelFrame(col1, text="Custom Background (2024 DMG)", padding=6)





        self.frm_custom_bg.grid(row=6, column=0, columnspan=2, sticky="ew", pady=4)





        self.frm_custom_bg.grid_remove()





        origin_names = sorted(r["Name"] for r in self.db.feats_by_tier["Origin Feat"])





        self.lbl_custom_feat = ttk.Label(self.frm_custom_bg, text="Origin Feat:")
        self.lbl_custom_feat.grid(row=0, column=0, sticky="w")
        self.cb_custom_feat = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_feat, values=origin_names, state="readonly", width=22)
        self.cb_custom_feat.grid(row=0, column=1, sticky="w", padx=4)
        self.cb_custom_feat.bind("<<ComboboxSelected>>", lambda e: self.sync_origin_feat())





        asi_mode_frm = ttk.Frame(self.frm_custom_bg)


        asi_mode_frm.grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 2))


        ttk.Label(asi_mode_frm, text="Ability Increases:").pack(side="left")


        for am in ("+2 / +1", "+1 / +1 / +1"):


            ttk.Radiobutton(asi_mode_frm, text=am, variable=self.var_custom_asi_mode, value=am, command=self.on_custom_asi_change).pack(side="left", padx=4)


        self.lbl_casi1 = ttk.Label(self.frm_custom_bg, text="+2 Ability:")


        self.lbl_casi1.grid(row=2, column=0, sticky="w")


        self.cb_casi1 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_asi1, values=list(ABILITY_INDEX), state="readonly", width=15)


        self.cb_casi1.grid(row=2, column=1, sticky="w", padx=4, pady=1)


        self.cb_casi1.bind("<<ComboboxSelected>>", lambda e: self.on_custom_asi_change())


        ttk.Label(self.frm_custom_bg, text="+1 Ability:").grid(row=3, column=0, sticky="w")


        self.cb_casi2 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_asi2, values=list(ABILITY_INDEX), state="readonly", width=15)


        self.cb_casi2.grid(row=3, column=1, sticky="w", padx=4, pady=1)


        self.cb_casi2.bind("<<ComboboxSelected>>", lambda e: self.on_custom_asi_change())


        self.lbl_casi3 = ttk.Label(self.frm_custom_bg, text="+1 Ability:")
        self.cb_casi3 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_asi3, values=list(ABILITY_INDEX), state="readonly", width=15)
        self.cb_casi3.bind("<<ComboboxSelected>>", lambda e: self.on_custom_asi_change())

        all_skills_sorted = sorted(k.title() for k in SKILL_NAME_TO_CB)
        tools_2024 = [
            "Alchemist's Supplies", "Brewer's Supplies", "Calligrapher's Supplies",
            "Carpenter's Tools", "Cartographer's Tools", "Cobbler's Tools",
            "Cook's Utensils", "Disguise Kit", "Forgery Kit",
            "Gaming Set (Dice)", "Gaming Set (Dragonchess)", "Gaming Set (Playing Cards)", "Gaming Set (Three-Dragon Ante)",
            "Glassblower's Tools", "Herbalism Kit", "Jeweler's Tools",
            "Leatherworker's Tools", "Mason's Tools",
            "Musical Instrument (Bagpipes)", "Musical Instrument (Drum)", "Musical Instrument (Dulcimer)",
            "Musical Instrument (Flute)", "Musical Instrument (Horn)", "Musical Instrument (Lute)",
            "Musical Instrument (Lyre)", "Musical Instrument (Pan Flute)", "Musical Instrument (Shawm)", "Musical Instrument (Viol)",
            "Navigator's Tools", "Painter's Supplies", "Poisoner's Kit",
            "Potter's Tools", "Smith's Tools", "Thieves' Tools",
            "Tinker's Tools", "Weaver's Tools", "Woodcarver's Tools",
        ]
        self.lbl_csk1 = ttk.Label(self.frm_custom_bg, text="Skill #1:")
        self.lbl_csk1.grid(row=5, column=0, sticky="w")
        self.cb_csk1 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_sk1, values=all_skills_sorted, state="readonly", width=22)
        self.cb_csk1.grid(row=5, column=1, sticky="w", padx=4, pady=1)
        self.cb_csk1.bind("<<ComboboxSelected>>", lambda e: self.on_custom_bg_skills_change())

        self.lbl_csk2 = ttk.Label(self.frm_custom_bg, text="Skill #2:")
        self.lbl_csk2.grid(row=6, column=0, sticky="w")
        self.cb_csk2 = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_sk2, values=all_skills_sorted, state="readonly", width=22)
        self.cb_csk2.grid(row=6, column=1, sticky="w", padx=4, pady=1)
        self.cb_csk2.bind("<<ComboboxSelected>>", lambda e: self.on_custom_bg_skills_change())

        self.lbl_ctool = ttk.Label(self.frm_custom_bg, text="Tool Prof:")
        self.lbl_ctool.grid(row=7, column=0, sticky="w")
        self._all_custom_tools = list(tools_2024)
        self.cb_ctool = ttk.Combobox(self.frm_custom_bg, textvariable=self.var_custom_tool, values=tools_2024, state="readonly", width=22)
        self.cb_ctool.grid(row=7, column=1, sticky="w", padx=4, pady=1)
        self.cb_ctool.bind("<<ComboboxSelected>>", lambda e: (self._refresh_skill_dropdown_exclusions(), self.refresh_reference_pane()))
        self.frm_bg_profs = ttk.Frame(self.frm_custom_bg)
        self.frm_bg_profs.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(2, 0))





        ttk.Label(col2, text="Class:").grid(row=0, column=0, sticky="w", pady=3)





        self.cb_class = ttk.Combobox(col2, textvariable=self.var_class, values=self.db.classes, state="readonly", width=26)





        self.cb_class.grid(row=0, column=1, sticky="w", pady=3)





        self.cb_class.bind("<<ComboboxSelected>>", lambda e: self.on_core_change(reset_choices=True))





        ttk.Label(col2, text="Subclass:").grid(row=1, column=0, sticky="w", pady=3)





        self.cb_subclass = ttk.Combobox(col2, textvariable=self.var_subclass, state="readonly", width=26)





        self.cb_subclass.grid(row=1, column=1, sticky="w", pady=3)





        self.cb_subclass.bind("<<ComboboxSelected>>", lambda e: self.on_core_change())











        col2.rowconfigure(2, weight=1)
        col2.columnconfigure(1, weight=1)
        ch_box = ttk.LabelFrame(col2, text="Class & Subclass Feature Choices (Ordered by Level 1-20)", padding=6)
        ch_box.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(8, 0))
        ch_canvas = tk.Canvas(ch_box, height=160, highlightthickness=0)
        ch_scroll = ttk.Scrollbar(ch_box, orient="vertical", command=ch_canvas.yview)
        self.frm_dynamic_choices = ttk.Frame(ch_canvas)
        self.frm_class_profs = ttk.Frame(self.frm_dynamic_choices)
        self.frm_class_profs.grid(row=99, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        self.frm_class_subchoices = ttk.Frame(self.frm_dynamic_choices)
        self.frm_dynamic_choices.bind("<Configure>", lambda e: ch_canvas.configure(scrollregion=ch_canvas.bbox("all")))
        ch_canvas.create_window((0, 0), window=self.frm_dynamic_choices, anchor="nw")
        ch_canvas.configure(yscrollcommand=ch_scroll.set)
        ch_canvas.pack(side="left", fill="both", expand=True)
        ch_scroll.pack(side="right", fill="y")

        img_strip = ttk.LabelFrame(left, text="Selected Artwork (Species / Background / Class / Subclass)", padding=6, height=265)
        img_strip.pack(fill="both", expand=True, pady=(6, 0))
        img_strip.pack_propagate(False)
        self.core_img_labels = {}
        for idx_i, (k_i, title_i) in enumerate([("species", "Species"), ("background", "Background"), ("class", "Class"), ("subclass", "Subclass")]):
            card = ttk.Frame(img_strip)
            card.grid(row=0, column=idx_i, padx=4, pady=2, sticky="nsew")
            img_strip.columnconfigure(idx_i, weight=1)
            ttk.Label(card, text=title_i, font=("Segoe UI", 8, "bold")).pack()
            lbl_im = ttk.Label(card, text="No Image", anchor="center")
            lbl_im.pack(pady=2)
            self.core_img_labels[k_i] = lbl_im











    def _build_tab2(self):


        frm = ttk.Frame(self.tabs[2], padding=10)


        frm.pack(fill="both", expand=True)


        ab_box = ttk.LabelFrame(frm, text="Ability Scores & Vitals", padding=8)


        ab_box.pack(fill="x", pady=4)


        mode_row = ttk.Frame(ab_box)


        mode_row.pack(fill="x", pady=2)


        for m in ("Direct", "Point Buy (27)", "Standard Array", "4d6 Drop Low"):


            ttk.Radiobutton(mode_row, text=m, variable=self.var_score_mode, value=m, command=self.on_score_mode_change).pack(side="left", padx=6)


        self.btn_roll_pool = ttk.Button(mode_row, text="Roll 4d6 Drop Lowest", command=self.roll_4d6_pool)


        self.lbl_pb = ttk.Label(ab_box, text="Direct Entry: Enter base scores (3-20) directly.")


        self.lbl_pb.pack(anchor="w", pady=(2, 2))


        self.rolled_pool = list((15, 14, 13, 12, 10, 8))


        self.assign_vars = {ab: tk.StringVar(value="") for ab in ABILITY_INDEX}


        self.score_spins, self.assign_combos, self.final_score_lbls = {}, {}, {}


        grid_ab = ttk.Frame(ab_box)


        grid_ab.pack(fill="x", pady=4)


        for idx, ab in enumerate(ABILITY_INDEX):


            ttk.Label(grid_ab, text=ab[:3].upper()).grid(row=0, column=idx, padx=10)


            sp = ttk.Spinbox(grid_ab, from_=3, to=20, textvariable=self.score_vars[ab], width=6, command=self.on_direct_or_pb_spin)


            sp.grid(row=1, column=idx, padx=10)


            sp.bind("<FocusOut>", lambda e: self.on_direct_or_pb_spin())


            sp.bind("<Return>", lambda e: self.on_direct_or_pb_spin())


            self.score_spins[ab] = sp


            cb = ttk.Combobox(grid_ab, textvariable=self.assign_vars[ab], state="readonly", width=7)


            cb.grid(row=2, column=idx, padx=10, pady=(3, 0))


            cb.bind("<<ComboboxSelected>>", lambda e, a=ab: self.on_pool_assign(a))


            cb.grid_remove()


            cb._no_search = True


            self.assign_combos[ab] = cb


            flbl = ttk.Label(grid_ab, text="Final: 10 (+0)", font=("Segoe UI", 8, "bold"))


            flbl.grid(row=3, column=idx, padx=10, pady=(4, 0))


            self.final_score_lbls[ab] = flbl


        vit = ttk.Frame(ab_box)


        vit.pack(fill="x", pady=4)


        ttk.Label(vit, text="Max HP:").pack(side="left")


        ttk.Spinbox(vit, from_=1, to=999, textvariable=self.var_hp, width=6).pack(side="left", padx=4)


        ttk.Button(vit, text="Roll Hit Dice HP", command=self.roll_hit_die_hp).pack(side="left", padx=4)


        ttk.Button(vit, text="Avg HP", command=self.avg_hit_die_hp).pack(side="left", padx=2)


        ttk.Label(vit, text="AC Override:").pack(side="left", padx=(14, 0))


        ttk.Entry(vit, textvariable=self.var_ac, width=5).pack(side="left", padx=4)


        ttk.Checkbutton(vit, text="Shield (+2)", variable=self.var_shield).pack(side="left", padx=6)


        sk_frame = ttk.LabelFrame(frm, text="Saving Throws (Class-Locked) & Skills (Sorted by Ability + Expertise)", padding=8)
        sk_frame.pack(fill="both", expand=True, pady=6)
        self.lbl_skill_rules = ttk.Label(sk_frame, text="Select Class & Background to highlight allowed skills.", font=("Segoe UI", 8, "italic"))
        self.lbl_skill_rules.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))
        self.exp_vars = {cb: tk.BooleanVar(value=False) for _, (_, cb) in SKILL_DEFS.items() if cb not in SAVE_CBS}
        self.exp_checks = {}
        saves_list = [(k, cb) for k, (_, cb) in SKILL_DEFS.items() if cb in SAVE_CBS]
        ab_ord = {a: i for i, a in enumerate(("Str", "Dex", "Con", "Int", "Wis", "Cha"))}
        skills_list = sorted([(k, cb) for k, (_, cb) in SKILL_DEFS.items() if cb not in SAVE_CBS], key=lambda item: (ab_ord.get(SKILL_LABELS[next(iter(item))].split("(")[-1].rstrip(")"), 9), SKILL_LABELS[next(iter(item))]))
        for r_i, (sk_key, cb_name) in enumerate(saves_list):
            chk = ttk.Checkbutton(sk_frame, text=SKILL_LABELS[sk_key], variable=self.prof_vars[cb_name], state="disabled")
            chk.grid(row=r_i + 1, column=0, sticky="w", padx=(8, 16), pady=2)
            self.prof_checks[cb_name] = chk
        for idx, (sk_key, cb_name) in enumerate(skills_list):
            c_idx, r_i = divmod(idx, 6)
            cell = ttk.Frame(sk_frame)
            cell.grid(row=r_i + 1, column=c_idx + 1, sticky="w", padx=8, pady=2)
            chk = ttk.Checkbutton(cell, text=SKILL_LABELS[sk_key], variable=self.prof_vars[cb_name], command=self._rebuild_expertise_dropdowns)
            chk.pack(side="left")
            echk = ttk.Checkbutton(cell, text="Exp", variable=self.exp_vars[cb_name], state="disabled")
            echk.pack(side="left", padx=(4, 0))
            self.prof_checks[cb_name] = chk
            self.exp_checks[cb_name] = echk





    def _build_tab3(self):
        t3 = next(it for idx, it in enumerate(self.tabs) if idx == 3)
        left, right = ttk.Frame(t3, padding=8), ttk.LabelFrame(t3, text="Feat Description", padding=8)
        left.pack(side="left", fill="both", expand=True)
        right.pack(side="right", fill="both", expand=True, padx=6, pady=6)
        self.txt_feat_desc = scrolledtext.ScrolledText(right, wrap="word", font=("Segoe UI", 9))
        self.txt_feat_desc.pack(fill="both", expand=True)
        self.ft_frame = ttk.LabelFrame(left, text="Add Feats by Tier & Unlock Progression", padding=8)
        self.ft_frame.pack(fill="x", pady=4)
        self.feat_vars, self.feat_combos, self.feat_btns, self.feat_tier_lbls = {}, {}, {}, {}
        self.selected_feats, self.feat_choice_vars, self._feat_skill_combos = [], {}, []
        for r_idx, tier in enumerate(("Origin Feat", "General Feat", "Fighting Style Feat", "Epic Boon Feat")):
            lbl = ttk.Label(self.ft_frame, text=f"{tier}:", width=30)
            lbl.grid(row=r_idx, column=0, sticky="w", pady=3)
            v = tk.StringVar()
            self.feat_tier_lbls[tier], self.feat_vars[tier] = lbl, v
            cb = ttk.Combobox(self.ft_frame, textvariable=v, values=[""], state="readonly", width=28)
            cb.grid(row=r_idx, column=1, sticky="w", padx=4, pady=3)
            cb.bind("<<ComboboxSelected>>", lambda e, t=tier: self.show_feat_desc(self.feat_vars[t].get()))
            btn = ttk.Button(self.ft_frame, text="+ Add", width=7, command=lambda t=tier: self.add_feat(t))
            btn.grid(row=r_idx, column=2, padx=2, pady=3)
            self.feat_combos[tier], self.feat_btns[tier] = cb, btn
        sel_box = ttk.LabelFrame(left, text="Selected & Granted Feats", padding=6)
        sel_box.pack(fill="x", pady=4)
        self.lst_feats = tk.Listbox(sel_box, height=5)
        self.lst_feats.pack(fill="x", expand=True)
        self.lst_feats.bind("<<ListboxSelect>>", lambda e: self.on_feat_list_select())
        ttk.Button(sel_box, text="Remove Selected Feat", command=self.remove_feat).pack(anchor="e", pady=(4, 0))
        self.frm_feat_choices = ttk.LabelFrame(left, text="Feat Choices (Ability Increases, Spells & Skills)", padding=8)
        self.frm_feat_choices.pack(fill="both", expand=True, pady=4)





    def _build_tab4(self):





        left, right = ttk.Frame(self.tabs[4], padding=8), ttk.Frame(self.tabs[4], padding=8)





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





        cat_box = ttk.LabelFrame(left, text="Add Equipment by Category", padding=6)





        cat_box.pack(fill="x", pady=4)





        self.eq_combos = {}





        for r_idx, cat in enumerate(["Armor", "Weapons", "Ammunition", "Wondrous Items", "Adventuring Gear"]):





            ttk.Label(cat_box, text=f"{cat}:").grid(row=r_idx, column=0, sticky="w", pady=3)





            cb = ttk.Combobox(cat_box, state="readonly", width=34)





            cb.grid(row=r_idx, column=1, padx=4, pady=3)





            cb.bind("<<ComboboxSelected>>", lambda e, c=cat: self.on_eq_select(c))





            self.eq_combos[cat] = cb





            ttk.Checkbutton(cat_box, text="Magical", variable=self.magic_toggles[cat], command=lambda c=cat: self.refresh_eq_dropdown(c)).grid(row=r_idx, column=2, padx=4)





            ttk.Button(cat_box, text="Add", width=6, command=lambda c=cat: self.add_equipment(c)).grid(row=r_idx, column=3, padx=2)





            self.refresh_eq_dropdown(cat)





        self.eq_combos["Ammunition"].configure(state="disabled")





        att_box = ttk.LabelFrame(left, text="Attunement Slots (Populated from Equipment List)", padding=6)





        att_box.pack(fill="x", pady=4)





        self.attune_combos = [ttk.Combobox(att_box, textvariable=self.attune_vars[i], state="readonly", width=36) for i in range(3)]





        for i, acb in enumerate(self.attune_combos):





            ttk.Label(att_box, text=f"Slot {i+1}:").grid(row=i, column=0, sticky="w", pady=2)





            acb.grid(row=i, column=1, padx=4, pady=2)
        eq_img_box = ttk.LabelFrame(left, text="Equipment Artwork Preview", padding=6)
        eq_img_box.pack(fill="both", expand=True, pady=(6, 0))
        self.lbl_eq_img = ttk.Label(eq_img_box, text="Select an item to preview artwork", anchor="center")
        self.lbl_eq_img.pack(fill="both", expand=True)





        desc_box, list_box = ttk.LabelFrame(right, text="Item Description", padding=6), ttk.LabelFrame(right, text="Persona Equipment List", padding=6)





        desc_box.pack(fill="both", expand=True, pady=(0, 4))





        list_box.pack(fill="both", expand=True, pady=(4, 0))





        self.txt_eq_desc, self.lst_equip = scrolledtext.ScrolledText(desc_box, height=11, wrap="word", font=("Segoe UI", 9)), tk.Listbox(list_box, height=11)





        self.txt_eq_desc.pack(fill="both", expand=True)





        self.lst_equip.pack(fill="both", expand=True)





        ttk.Button(list_box, text="Remove Selected Item", command=self.remove_equipment).pack(anchor="e", pady=4)











    def _build_tab5(self):





        left, right = ttk.Frame(self.tabs[5], padding=8), ttk.LabelFrame(self.tabs[5], text="Spell Description", padding=8)





        left.pack(side="left", fill="both", expand=True)





        right.pack(side="right", fill="both", expand=True, padx=6, pady=6)





        self.lbl_spell_img = ttk.Label(right, text="Select a spell to preview artwork", anchor="center")
        self.lbl_spell_img.pack(fill="x", pady=(0, 6))
        self.txt_spell_desc = scrolledtext.ScrolledText(right, wrap="word", font=("Segoe UI", 9))
        self.txt_spell_desc.pack(fill="both", expand=True)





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











    def _build_tab6(self):





        frm = ttk.Frame(self.tabs[6], padding=10)





        frm.pack(fill="both", expand=True)





        ttk.Label(frm, text="Appearance (Template Box: 184 x 70 pt - ~7 lines)").pack(anchor="w")





        self.txt_appear = tk.Text(frm, width=42, height=6, wrap="word", font=("Consolas", 9))





        self.txt_appear.pack(anchor="w", pady=(2, 8))





        ttk.Label(frm, text="Backstory & Personality (Template Box: 184 x 142 pt - ~15 lines)").pack(anchor="w")





        self.txt_backstory = tk.Text(frm, width=42, height=13, wrap="word", font=("Consolas", 9))





        self.txt_backstory.pack(anchor="w", pady=(2, 8))





        al_row, lg_row = ttk.Frame(frm), ttk.Frame(frm)





        al_row.pack(anchor="w", pady=4)





        lg_row.pack(anchor="w", pady=4)





        ttk.Checkbutton(al_row, text="Alignment Dropdown (Uncheck for Custom Text):", variable=self.var_align_dd, command=self.toggle_bio_inputs).pack(side="left")





        self.cb_align, self.ent_align = ttk.Combobox(al_row, textvariable=self.var_align_choice, values=ALIGNMENTS, state="readonly", width=24), ttk.Entry(al_row, width=32)





        self.cb_align.pack(side="left", padx=6)





        ttk.Checkbutton(lg_row, text="Languages Dropdown (Uncheck for Custom Text):", variable=self.var_lang_dd, command=self.toggle_bio_inputs).pack(side="left")





        self.cb_lang, self.btn_add_lang = ttk.Combobox(lg_row, values=LANGUAGES_2024, state="readonly", width=22), ttk.Button(lg_row, text="Add Language", command=self.add_language)





        self.cb_lang.pack(side="left", padx=6)





        self.btn_add_lang.pack(side="left")





        self.txt_langs = tk.Text(frm, width=42, height=3, wrap="word", font=("Consolas", 9))





        self.txt_langs.insert("1.0", "Common")





        self.txt_langs.pack(anchor="w", pady=4)





    def _build_tab7(self):





        top = ttk.Frame(self.tabs[7], padding=6)





        top.pack(fill="x")





        ttk.Button(top, text="Render Preview", command=self.refresh_preview).pack(side="left", padx=4)





        ttk.Button(top, text="Pop Out Preview Window", command=self.popout_preview).pack(side="left", padx=4)





        self.preview_canvas = tk.Canvas(self.tabs[7], bg="#2b2b2b")





        self.preview_canvas.pack(fill="both", expand=True, padx=8, pady=8)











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
                sb = self.db.format_wildshape_statblock(fvar.get().strip(), cls_name, sub_name, lvl, d_scores, d_skills, pb, druid_hp=int(self.var_hp.get()))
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

    def _do_refresh_reference_pane(self):
        self._ref_after_id = None


        cls_name, lvl, cmode = self.var_class.get(), self.var_level.get(), self.var_condense.get()
        if hasattr(self, "core_img_labels"):
            self._set_preview_image(self.core_img_labels["species"], "species", self.var_species.get(), 195, 220, "No Species Art")
            self._set_preview_image(self.core_img_labels["background"], "background", self.var_bg.get(), 195, 220, "No Bg Art")
            self._set_preview_image(self.core_img_labels["class"], "class", cls_name, 195, 220, "No Class Art")
            self._set_preview_image(self.core_img_labels["subclass"], "subclass", self.var_subclass.get() if lvl >= 3 else "", 195, 220, "No Subclass Art")


        sp, bg = self.var_species.get(), self.var_bg.get()


        ref_parts = [


            f"=== {lbl}: {key} ===\n{format_reference_text(r, cmode)}\n"


            for lbl, key in [("Species", sp)] + ([] if bg == "Custom Background (2024 DMG)" else [("Background", bg)])


            for r in self.db.sb_cond


            if r.get("Name", "").strip().lower() == key.lower()


        ]


        if bg == "Custom Background (2024 DMG)":
            asi_str = f"{self.var_custom_asi1.get()} +1, {self.var_custom_asi2.get()} +1, {self.var_custom_asi3.get()} +1" if self.var_custom_asi_mode.get() == "+1 / +1 / +1" else f"{self.var_custom_asi1.get()} +2, {self.var_custom_asi2.get()} +1"
            ref_parts.append(f"=== Background: Custom Background (2024 DMG) ===\nAbility Scores: {asi_str}\nFeat: {self.var_custom_feat.get() or 'None'}\nSkill Proficiencies: {self.var_custom_sk1.get()}, {self.var_custom_sk2.get()}\nTool Proficiency: {self.var_custom_tool.get()}\nEquipment: 50 GP\n")
        chosen_by_feat = {}


        for lbl, var in self.dynamic_choice_vars.items():


            val = var.get().strip()


            if val:


                base_feat = lbl.split("] ", 1).pop(-1).split(" (#", 1).pop(0).strip().lower()


                chosen_by_feat.setdefault(base_feat, []).append(val)


        clean_cls = re.sub(r"\s*\[[^\]]+\]$", "", cls_name).strip()
        cmeta_ref = self.db.class_meta.get(cls_name) or self.db.class_meta.get(clean_cls, {})
        if cmeta_ref.get("core_traits"):
            ref_parts.append(f"=== Class: {cls_name} (Core Traits) ===\n{cmeta_ref['core_traits']}\n")
        matched_keys = set()


        for r in self.db.get_auto_class_features(cls_name, self.var_subclass.get(), lvl):


            fname = r["Name"].strip()


            fkey = fname.lower()


            if fkey in chosen_by_feat:


                matched_keys.add(fkey)


                picks = chosen_by_feat[fkey]


                blocks = []


                for p in picks:


                    prow = self.db.get_choice_row(p)


                    pbody = format_reference_text(prow, cmode) if prow else ""


                    blocks.append(f"{p}: {pbody}" if len(picks) > 1 else pbody)


                header = f"[{r.get('Level', '')}] {fname} - {', '.join(picks)}"


                ref_parts.append(f"{header}\n" + "\n".join(blocks) + "\n")


            else:


                ref_parts.append(f"[{r.get('Level', '')}] {fname}\n{format_reference_text(r, cmode)}\n")


        for lbl, var in self.dynamic_choice_vars.items():


            val = var.get().strip()


            base_feat = lbl.split("] ", 1).pop(-1).split(" (#", 1).pop(0).strip().lower()


            if val and base_feat not in matched_keys:


                prow = self.db.get_choice_row(val)


                pbody = format_reference_text(prow, cmode) if prow else ""


                ref_parts.append(f"=== {lbl}: {val} ===\n{pbody}\n")


        for _, fn, _, fsrc, _ in self._all_active_feat_entries():
            frow = self.db.get_choice_row(fn)
            if frow:
                ref_parts.append(f"=== Feat ({fsrc}): {fn} ===\n{format_reference_text(frow, cmode)}\n")
        for ws_sb in self.get_wildshape_statblocks():
            ref_parts.append(ws_sb)
        self.txt_ref.delete("1.0", "end")


        self.txt_ref.insert("1.0", "\n".join(ref_parts))





    def rebuild_class_subchoices(self):
        if not hasattr(self, "frm_dynamic_choices"):
            return
        prev = {k: v.get() for k, v in getattr(self, "class_subchoice_vars", {}).items()}
        for w in list(self.frm_dynamic_choices.winfo_children()):
            if getattr(w, "_is_subchoice", False):
                w.destroy()
        self.class_subchoice_vars = {}

        parent_rows = {}
        for w in self.frm_dynamic_choices.winfo_children():
            r = int(w.grid_info().get("row", 0))
            parent_rows.setdefault(r, []).append(w)

        ordered_parents = sorted(parent_rows.items(), key=lambda x: x[0])
        parent_items = list(self.dynamic_choice_vars.items())
        cur_row = 0
        for idx, (_, widgets) in enumerate(ordered_parents):
            for w in widgets:
                w.grid_configure(row=cur_row)
            cur_row += 1
            if idx < len(parent_items):
                parent_lbl, pvar = parent_items[idx]
                pval = pvar.get().strip()
                for sub in self.db.get_class_subchoices(pval):
                    fk = f"{parent_lbl}::{sub['key']}"
                    opts = [""] + sub["options"]
                    v = tk.StringVar(value=prev.get(fk, "") if prev.get(fk, "") in opts else "")
                    self.class_subchoice_vars[fk] = v
                    l = ttk.Label(self.frm_dynamic_choices, text=f"   -> {sub['label']}")
                    l._is_subchoice = True
                    l.grid(row=cur_row, column=0, sticky="w", pady=2, padx=(8, 8))
                    cb = ttk.Combobox(self.frm_dynamic_choices, textvariable=v, values=opts, state="readonly", width=26)
                    cb._is_subchoice = True
                    cb.grid(row=cur_row, column=1, sticky="w", pady=2)
                    cb.bind("<<ComboboxSelected>>", lambda e: self.on_class_subchoice_changed())
                    cur_row += 1

        if hasattr(self.db, "get_wildshape_options") and not any(k.startswith("Wild Shape Form #") for k in self.class_subchoice_vars):
            ws_slots, ws_opts = self.db.get_wildshape_options(self.var_class.get(), self.var_subclass.get(), self.var_level.get())
            if ws_slots > 0 and ws_opts:
                for wi in range(1, ws_slots + 1):
                    wkey = f"Wild Shape Form #{wi}"
                    wv = tk.StringVar(value=prev.get(wkey, ""))
                    self.class_subchoice_vars[wkey] = wv
                    wl = ttk.Label(self.frm_dynamic_choices, text=f"-> {wkey}:")
                    wl._is_subchoice = True
                    wl.grid(row=cur_row, column=0, sticky="w", pady=2, padx=(2, 4))
                    wcb = ttk.Combobox(self.frm_dynamic_choices, textvariable=wv, values=[""] + ws_opts, state="readonly", width=30)
                    wcb._is_subchoice = True
                    wcb.grid(row=cur_row, column=1, sticky="w", pady=2)
                    wcb.bind("<<ComboboxSelected>>", lambda e: self.on_class_subchoice_changed())
                    cur_row += 1
        self.on_class_subchoice_changed()


    def on_class_subchoice_changed(self):


        for fk, var in getattr(self, "class_subchoice_vars", {}).items():


            val = var.get().strip()


            if "::scholar_exp" in fk and val.lower() in SKILL_NAME_TO_CB:


                self.prof_vars[SKILL_NAME_TO_CB[val.lower()]].set(True)


        for cat in ("Armor", "Weapons"):


            if hasattr(self, "eq_combos") and cat in self.eq_combos:


                self.refresh_eq_dropdown(cat)


        self.refresh_spell_list_ui()


        self._rebuild_species_bg_prof_widgets()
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


        if "medium" in arm_raw or "moderately armored" in feats or "warden" in choices or any(k in sub for k in ("valor", "hexblade", "battlesmith", "armorer")):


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
        if "martial" in uncond_wep or "weapon master" in feats or "protector" in choices or "warden" in choices or any(k in sub for k in ("valor", "swords", "war domain", "bladesinger")):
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





    def refresh_final_scores(self):


        if not hasattr(self, "final_score_lbls"):


            return


        asi_b = {ab: self._custom_bg_asi_bonuses().get(ab, 0) + self._feat_asi_bonuses().get(ab, 0) for ab in ABILITY_INDEX}


        for ab in ABILITY_INDEX:


            try:


                base = int(self.score_vars[ab].get())


            except Exception:


                base = 10


            bonus = asi_b.get(ab, 0)


            has_eb_asi = any(fk.startswith("sel_") and next((t for sid, _, t, _, _ in self._all_active_feat_entries() if sid == fk.split("::", 1)[0]), "") == "Epic Boon Feat" and "::asi_" in fk and v.get() == ab for fk, v in getattr(self, "feat_choice_vars", {}).items())
            final = min(30 if has_eb_asi else 20, base + bonus)


            mod = (final - 10) // 2


            mstr = f"+{mod}" if mod >= 0 else str(mod)


            bstr = f" (+{bonus} BG)" if bonus else ""


            self.final_score_lbls[ab].configure(text=f"Final: {final} ({mstr}){bstr}", foreground="#0b57d0" if bonus else "")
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

    def roll_hit_die_hp(self):
        hd, lvl, con_mod, bpl = self._calc_hp_params()
        total = (hd + con_mod + bpl) + sum(max(1, random.randint(1, hd) + con_mod) + bpl for _ in range(lvl - 1))
        self.var_hp.set(max(1, total))

    def avg_hit_die_hp(self):
        hd, lvl, con_mod, bpl = self._calc_hp_params()
        total = (hd + con_mod + bpl) + max(0, lvl - 1) * (max(1, (hd // 2) + 1 + con_mod) + bpl)
        self.var_hp.set(max(1, total))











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
        for w in self.frm_species_profs.winfo_children():
            w.destroy()
        self.species_prof_vars = {}
        smeta = self._get_species_meta(self.var_species.get())
        for sk in smeta.get("skills", []):
            if sk.lower() in SKILL_NAME_TO_CB:
                self.prof_vars[SKILL_NAME_TO_CB[sk.lower()]].set(True)
        sp_choices = [("sp_sk_" + str(i), c) for i, c in enumerate(smeta.get("skill_choices", []))] + [("sp_tl_" + str(i), c) for i, c in enumerate(smeta.get("tool_choices", []))]
        if sp_choices:
            self.frm_species_profs.grid()
        else:
            self.frm_species_profs.grid_remove()
        for r_i, (k, ch) in enumerate(sp_choices):
            opts = [""] + ch["options"]
            v = tk.StringVar(value=prev_sp.get(k, "") if prev_sp.get(k, "") in opts else "")
            self.species_prof_vars[k] = v
            ttk.Label(self.frm_species_profs, text=f"{ch['label']}:").grid(row=r_i, column=0, sticky="w", pady=2)
            cb = ttk.Combobox(self.frm_species_profs, textvariable=v, values=opts, state="readonly", width=22)
            cb.grid(row=r_i, column=1, sticky="w", padx=4, pady=2)
            cb.bind("<<ComboboxSelected>>", lambda e: self._on_species_bg_prof_selected())
            if k.startswith(("sp_sk_", "bg_sk_", "cl_sk_")): self._skill_choice_combos.append((cb, v, ch["options"]))
            elif k.startswith(("sp_tl_", "bg_tl_", "cl_tl_")): self._tool_choice_combos.append((cb, v, ch["options"]))

        prev_bg = {k: v.get() for k, v in self.bg_prof_vars.items()}
        for w in self.frm_bg_profs.winfo_children():
            w.destroy()
        self.bg_prof_vars = {}
        bg_cur = self.var_bg.get()
        if bg_cur and bg_cur != "Custom Background (2024 DMG)":
            bmeta = self.db.bg_meta.get(bg_cur) or self.db.bg_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", bg_cur).strip(), {})
            bg_choices = [("bg_sk_" + str(i), c) for i, c in enumerate(bmeta.get("skill_choices", []))] + [("bg_tl_" + str(i), c) for i, c in enumerate(bmeta.get("tool_choices", []))]
            if bg_choices:
                self.frm_bg_profs.grid()
            else:
                self.frm_bg_profs.grid_remove()
            for r_i, (k, ch) in enumerate(bg_choices):
                opts = [""] + ch["options"]
                v = tk.StringVar(value=prev_bg.get(k, "") if prev_bg.get(k, "") in opts else "")
                self.bg_prof_vars[k] = v
                ttk.Label(self.frm_bg_profs, text=f"{ch['label']}:").grid(row=r_i, column=0, sticky="w", pady=2)
                cb = ttk.Combobox(self.frm_bg_profs, textvariable=v, values=opts, state="readonly", width=22)
                cb.grid(row=r_i, column=1, sticky="w", padx=4, pady=2)
                cb.bind("<<ComboboxSelected>>", lambda e: self._on_species_bg_prof_selected())
                if k.startswith(("sp_sk_", "bg_sk_", "cl_sk_")): self._skill_choice_combos.append((cb, v, ch["options"]))
                elif k.startswith(("sp_tl_", "bg_tl_", "cl_tl_")): self._tool_choice_combos.append((cb, v, ch["options"]))
        else:
            self.frm_bg_profs.grid_remove()
        prev_cl = {k: v.get() for k, v in self.class_prof_vars.items()}
        if not getattr(self, "frm_class_profs", None) or not self.frm_class_profs.winfo_exists():
            self.frm_class_profs = ttk.Frame(self.frm_dynamic_choices)
            self.frm_class_profs.grid(row=99, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        for w in self.frm_class_profs.winfo_children():
            w.destroy()
        self.class_prof_vars = {}
        cmeta = self.db.class_meta.get(self.var_class.get(), {})
        for sk in cmeta.get("fixed_skills", []):
            if sk.lower() in SKILL_NAME_TO_CB:
                self.prof_vars[SKILL_NAME_TO_CB[sk.lower()]].set(True)
        cl_choices = [("cl_sk_" + str(i), c) for i, c in enumerate(cmeta.get("skill_choices", []))] + [("cl_tl_" + str(i), c) for i, c in enumerate(cmeta.get("tool_choices", []))]
        for r_i, (k, ch) in enumerate(cl_choices):
            opts = [""] + ch["options"]
            v = tk.StringVar(value=prev_cl.get(k, "") if prev_cl.get(k, "") in opts else "")
            self.class_prof_vars[k] = v
            lbl = ch["label"].replace("Skill Choice", "Class Skill")
            ttk.Label(self.frm_class_profs, text=f"{lbl}:").grid(row=r_i, column=0, sticky="w", pady=2)
            cb = ttk.Combobox(self.frm_class_profs, textvariable=v, values=opts, state="readonly", width=22)
            cb.grid(row=r_i, column=1, sticky="w", padx=4, pady=2)
            cb.bind("<<ComboboxSelected>>", lambda e: self._on_species_bg_prof_selected())
            if k.startswith(("sp_sk_", "bg_sk_", "cl_sk_")): self._skill_choice_combos.append((cb, v, ch["options"]))
            elif k.startswith(("sp_tl_", "bg_tl_", "cl_tl_")): self._tool_choice_combos.append((cb, v, ch["options"]))
        self._on_species_bg_prof_selected()

    def on_core_change(self, reset_choices=False):
        if not hasattr(self, "cb_subclass"):
            return





        cls_name, lvl, cmode = self.var_class.get(), self.var_level.get(), self.var_condense.get()





        if lvl < 3:


            self.cb_subclass.configure(values=[], state="disabled")


            self.var_subclass.set("")


        else:


            subs = sorted(self.db.subclasses_by_class.get(cls_name, []))


            self.cb_subclass.configure(values=subs, state="readonly")


            if self.var_subclass.get() not in subs:


                self.var_subclass.set(subs[0] if subs else "")





        cmeta, bmeta = self.db.class_meta.get(cls_name, {}), self.db.bg_meta.get(self.var_bg.get(), {})





        locked_saves = {SAVE_TO_CB[s] for s in cmeta.get("saves", []) if s in SAVE_TO_CB}





        for cb_name in SAVE_CBS:





            self.prof_vars[cb_name].set(cb_name in locked_saves)





        for sk in bmeta.get("skills", []):





            if sk.lower() in SKILL_NAME_TO_CB:





                self.prof_vars[SKILL_NAME_TO_CB[sk.lower()]].set(True)





        bg_sk_txt = f"{self.var_custom_sk1.get()}, {self.var_custom_sk2.get()}" if self.var_bg.get() == "Custom Background (2024 DMG)" else (", ".join(bmeta.get("skills", [])) or "None")
        self._base_skill_rule_txt = f"Choose {cmeta.get('skill_count', 2)} from: {', '.join(cmeta.get('skill_pool', [])) or 'Any'} | BG Skills: {bg_sk_txt}"
        self._rebuild_expertise_dropdowns()





        self._rebuild_feat_slots()





        for w in getattr(self, "species_sub_widgets", []):
            w.destroy()
        self.species_sub_widgets = []
        sp = re.sub(r"\s*\[[^\]]+\]$", "", self.var_species.get()).strip()
        if sp in SPECIES_SUBCHOICES:
            lbl_txt, opts = SPECIES_SUBCHOICES[sp]
            col1_parent = self.cb_species.master
            lbl_s = ttk.Label(col1_parent, text=f"{lbl_txt}:")
            lbl_s.grid(row=3, column=0, sticky="w", pady=3)
            cb_sub = ttk.Combobox(col1_parent, textvariable=self.var_species_sub, values=opts or sorted(r["Name"] for r in self.db.feats_by_tier["Origin Feat"]), state="readonly", width=24)
            cb_sub.grid(row=3, column=1, sticky="w", pady=3)
            cb_sub.bind("<<ComboboxSelected>>", lambda e: (self._rebuild_feat_slots(), self.refresh_reference_pane()))
            self.species_sub_widgets = [lbl_s, cb_sub]





        bg_cur = self.var_bg.get()
        is_custom_bg = (bg_cur == "Custom Background (2024 DMG)")
        bg_abs_raw = (self.db.bg_meta.get(bg_cur) or self.db.bg_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", bg_cur).strip(), {})).get("abilities", [])
        ab_short_map = {"str": "Strength", "dex": "Dexterity", "con": "Constitution", "int": "Intelligence", "wis": "Wisdom", "cha": "Charisma"}
        allowed_abs = []
        def _collect_ab_tokens(node):
            if isinstance(node, str):
                if node.lower() == "any":
                    for a in ABILITY_INDEX:
                        if a not in allowed_abs:
                            allowed_abs.append(a)
                else:
                    full_k = ab_short_map.get(node.lower(), node.title())
                    if full_k in ABILITY_INDEX and full_k not in allowed_abs:
                        allowed_abs.append(full_k)
            elif isinstance(node, list):
                for item in node:
                    _collect_ab_tokens(item)
            elif isinstance(node, dict):
                for k, v in node.items():
                    if k.lower() in ab_short_map or k.title() in ABILITY_INDEX:
                        _collect_ab_tokens(k)
                    elif k in ("choose", "weighted", "from"):
                        _collect_ab_tokens(v)
        _collect_ab_tokens(bg_abs_raw)
        if not allowed_abs and bg_cur and not is_custom_bg:
            bg_row = next((r for r in self.db.sb_cond if r.get("Type") == "background" and r.get("Name", "").strip().lower() == bg_cur.lower()), None)
            if bg_row:
                m_ab = re.search(r"Ability Scores?:\s*([^\r\n]+)", bg_row.get("Original", ""), re.IGNORECASE)
                if m_ab:
                    for tok in re.split(r"[,/]|(?:and)", m_ab.group(1), flags=re.IGNORECASE):
                        _collect_ab_tokens(tok.strip())
        if is_custom_bg:
            allowed_abs = list(ABILITY_INDEX)
        if is_custom_bg:
            allowed_abs = list(ABILITY_INDEX)
        has_bg_prof_choices = bool((self.db.bg_meta.get(bg_cur) or self.db.bg_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", bg_cur).strip(), {})).get("skill_choices") or (self.db.bg_meta.get(bg_cur) or self.db.bg_meta.get(re.sub(r"\s*\[[^\]]+\]$", "", bg_cur).strip(), {})).get("tool_choices"))
        if is_custom_bg or allowed_abs or has_bg_prof_choices:
            self.frm_custom_bg.configure(text="Custom Background (2024 DMG)" if is_custom_bg else f"{bg_cur} — Ability Increases")
            self.frm_custom_bg.grid()
            if is_custom_bg:
                for w_bg in (self.lbl_custom_feat, self.cb_custom_feat, self.lbl_csk1, self.cb_csk1, self.lbl_csk2, self.cb_csk2, self.lbl_ctool, self.cb_ctool):
                    w_bg.grid()
                self.on_custom_bg_skills_change()
            else:
                for w_bg in (self.lbl_custom_feat, self.cb_custom_feat, self.lbl_csk1, self.cb_csk1, self.lbl_csk2, self.cb_csk2, self.lbl_ctool, self.cb_ctool):
                    w_bg.grid_remove()
            for cb_a, v_a in ((self.cb_casi1, self.var_custom_asi1), (self.cb_casi2, self.var_custom_asi2), (self.cb_casi3, self.var_custom_asi3)):
                cb_a.configure(values=allowed_abs)
                if v_a.get() not in allowed_abs:
                    v_a.set(allowed_abs[0])
            self.on_custom_asi_change()
        else:
            self.frm_custom_bg.grid_remove()





        self.sync_origin_feat()











        prev_vals = {} if reset_choices else {k: v.get() for k, v in self.dynamic_choice_vars.items()}





        for w in self.frm_dynamic_choices.winfo_children():





            w.destroy()





        self.dynamic_choice_vars, self.class_subchoice_vars = {}, {}





        dyn_choices = self.db.get_dynamic_class_choices(cls_name, self.var_subclass.get(), lvl)





        if not dyn_choices:





            ttk.Label(self.frm_dynamic_choices, text="No multi-option class/subclass choices unlocked at this level.", font=("Segoe UI", 8, "italic")).grid(row=0, column=0, sticky="w", pady=4)





        else:





            for r_idx, ch in enumerate(dyn_choices):





                lbl, opts = ch["label"], [""] + ch["options"]





                ttk.Label(self.frm_dynamic_choices, text=f"{lbl}:").grid(row=r_idx, column=0, sticky="w", pady=3, padx=(2, 8))





                v = tk.StringVar(value=prev_vals.get(lbl, "") if prev_vals.get(lbl, "") in opts else "")





                self.dynamic_choice_vars[lbl] = v





                cb = ttk.Combobox(self.frm_dynamic_choices, textvariable=v, values=opts, state="readonly", width=32)





                cb.grid(row=r_idx, column=1, sticky="w", pady=3)





                cb.bind("<<ComboboxSelected>>", lambda e, var=v: self.on_dynamic_choice_selected(var.get()))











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


                v = int(self.score_vars[ab].get())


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
        scores = {ab: min(30, int(self.score_vars[ab].get() or 10) + self._custom_bg_asi_bonuses().get(ab, 0) + self._feat_asi_bonuses().get(ab, 0)) for ab in ABILITY_INDEX}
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

    def _refresh_feat_listbox(self):
        if not hasattr(self, "lst_feats"): return
        self.lst_feats.delete(0, "end")
        for _, fn, _, src, _ in self._all_active_feat_entries():
            self.lst_feats.insert("end", f"{fn} [{src}]")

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
        if sel: self.show_feat_desc(self.lst_feats.get(next(iter(sel))).split(" [", 1).pop(0).strip())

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
        self.sync_feat_effects()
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


                tier = full_k.split("::", 1).pop(0)


                fname = self.feat_vars[tier].get().strip() or "Feat"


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


        for cat in ("Armor", "Weapons"):


            if hasattr(self, "eq_combos") and cat in self.eq_combos:


                self.refresh_eq_dropdown(cat)





    def show_feat_desc(self, name):





        row = self.db.get_choice_row(name)





        self.txt_feat_desc.delete("1.0", "end")





        if row:





            self.txt_feat_desc.insert("1.0", f"{name}\n\n{format_reference_text(row, self.var_condense.get())}")











    def refresh_eq_dropdown(self, cat):


        want_magic = self.magic_toggles[cat].get()


        armor_rank = {"[H]": 0, "[M]": 1, "[L]": 2, "[Shield]": 3}


        weapon_rank = {"[Simple]": 0, "[Simple, Ranged]": 1, "[Martial]": 2, "[Martial, Ranged]": 3}


        def sort_key(x):


            if cat == "Armor":


                return (armor_rank.get(x["tag"], 9), x["name"])


            if cat == "Weapons":


                return (weapon_rank.get(x["tag"], 9), x["name"])


            if cat == "Wondrous Items":


                return (x["rarity_rank"], x["name"])


            return (x["name"],)


        arm_p, wep_p = self._get_equipment_proficiencies()


        items = [it for it in self.db.equipment_items if it["category"] == cat and it["is_magic"] == want_magic]


        if cat == "Armor" and arm_p:


            items = [it for it in items if it["tag"] in arm_p]


        elif cat == "Weapons" and callable(wep_p):
            items = [it for it in items if wep_p(it)]


        items = sorted(items, key=sort_key)


        self.eq_combos[cat].configure(values=[f"{it['name']} {it['tag']} ({it['cost_gp']:g} gp)" if not it["is_magic"] else f"{it['name']} {it['tag']}" for it in items])





    def _item_from_label(self, label):


        return self.db.equipment_lookup.get(label.split(" [", 1).pop(0))





    def on_eq_select(self, cat):





        it = self._item_from_label(self.eq_combos[cat].get())





        if it:
            if hasattr(self, "lbl_eq_img"):
                self._set_preview_image(self.lbl_eq_img, "item", it.get("name", ""), 220, 190, "No Item Artwork")
            self.txt_eq_desc.delete("1.0", "end")





            self.txt_eq_desc.insert("1.0", f"{it['name']} {it['tag']}\n\n{format_reference_text({'Original': it['original'], 'Condensed': it['condensed']}, self.var_condense.get())}")





            if cat == "Weapons":





                self.eq_combos["Ammunition"].configure(state="readonly" if "Ranged" in it["tag"] else "disabled")





    def _sync_attunement_dropdowns(self):





        vals = [""] + sorted({it["name"] for it in self.equip_cart if it.get("attune") or it.get("is_magic")})





        for cb in self.attune_combos:





            cb.configure(values=vals)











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











    def add_equipment(self, cat):





        it = self._item_from_label(self.eq_combos[cat].get())





        if it:





            self.equip_cart.append(it)





            self.lst_equip.insert("end", f"{it['name']} {it['tag']}")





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
        seen = set()
        for s in cls_spells:
            if s not in seen: seen.add(s); self.lst_spells.insert("end", self._fmt_spell_row(s, self.var_subclass.get() or self.var_class.get()))
        for s in sp_spells:
            if s not in seen: seen.add(s); self.lst_spells.insert("end", self._fmt_spell_row(s, self.var_species.get()))
        for s, fname in ft_sources.items():
            if s not in seen: seen.add(s); self.lst_spells.insert("end", self._fmt_spell_row(s, fname))
        for s in self.selected_spells:
            if s not in seen: seen.add(s); self.lst_spells.insert("end", self._fmt_spell_row(s))
        if hasattr(self, "lbl_auto_spells"):
            base = self.lbl_auto_spells.cget("text").split(" | Auto-Granted:", 1).pop(0).split(" | Feat Spells:", 1).pop(0)
            granted = list(dict.fromkeys(cls_spells + sp_spells + list(ft_sources.keys())))
            self.lbl_auto_spells.configure(text=base + (f" | Auto-Granted: {', '.join(granted)}" if granted else ""))
        if hasattr(self, "spell_lvl_cbs"):
            spell_cls, max_s, cant_cap, prep_cap = self._get_spellcasting_caps()
            cant_used = sum(1 for s in self.selected_spells if str(self.db.spell_lookup.get(s, {}).get("Level", "0")).strip() in ("0", ""))
            prep_used = len(self.selected_spells) - cant_used
            self.lbl_spell_caps.configure(text="No Class Spellcasting at Current Level" if (not spell_cls or (cant_cap == 0 and prep_cap == 0)) else f"Cantrips: {cant_used} / {cant_cap}  |  Prepared Spells (Lvl 1-{max_s}): {prep_used} / {prep_cap}")
            excl_s = auto_excl | set(self.selected_spells)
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
                    cb.configure(values=by_lvl[sl], state="readonly")
                    if cb.get() not in by_lvl[sl]: cb.set("")
                    btn.configure(state="disabled" if at_cap else "normal")

    def show_spell_desc(self, name):
        clean_name = self._parse_spell_row_name(name)
        sp = self.db.spell_lookup.get(clean_name)
        if hasattr(self, "lbl_spell_img"):
            self._set_preview_image(self.lbl_spell_img, "spell", clean_name, 220, 180, "No Spell Artwork")
        self.txt_spell_desc.delete("1.0", "end")
        if sp:
            self.txt_spell_desc.insert("1.0", f"{clean_name} (Lvl {sp.get('Level','')})\n{sp.get('Cast_Time','')} | {sp.get('Range','')} | {sp.get('Duration','')}\n\n{format_reference_text(sp, self.var_condense.get())}")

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





        self.cb_lang.configure(state="readonly" if self.var_lang_dd.get() else "disabled")





        self.btn_add_lang.configure(state="normal" if self.var_lang_dd.get() else "disabled")











    def add_language(self):





        lang, cur = self.cb_lang.get().strip(), self.txt_langs.get("1.0", "end").strip()





        if lang and lang not in cur:





            self.txt_langs.delete("1.0", "end")





            self.txt_langs.insert("1.0", f"{cur}, {lang}" if cur else lang)











    def gather_state(self):





        bg_val = f"Custom ({self.var_custom_feat.get()})" if self.var_bg.get() == "Custom Background (2024 DMG)" else self.var_bg.get()





        return {"condense_mode": self.var_condense.get(), "level": self.var_level.get(), "name": self.var_name.get().strip() or "Unnamed Persona", "class": self.var_class.get(), "subclass": self.var_subclass.get(), "species": (lambda _s: f"{_s} ({self.var_species_sub.get()})" if self.var_species_sub.get() else _s)(re.sub(r"\s*\[[^\]]+\]$", "", self.var_species.get())), "background": bg_val, "scores": {ab: min(30 if any(fk.startswith("sel_") and next((t for sid, _, t, _, _ in self._all_active_feat_entries() if sid == fk.split("::", 1)[0]), "") == "Epic Boon Feat" and "::asi_" in fk and v.get() == ab for fk, v in getattr(self, "feat_choice_vars", {}).items()) else 20, int(self.score_vars[ab].get()) + self._custom_bg_asi_bonuses().get(ab, 0) + self._feat_asi_bonuses().get(ab, 0)) for ab in ABILITY_INDEX}, "max_hp": self.var_hp.get(), "proficiencies": [cb for cb, v in self.prof_vars.items() if v.get()], "expertise": [cb for cb, v in getattr(self, "exp_vars", {}).items() if v.get()], "class_choices": [v.get().strip() for v in self.dynamic_choice_vars.values() if v.get().strip()] + [fn for _, fn, _, _, _ in self._all_active_feat_entries()], "equipment": [it["one_line"] for it in self.equip_cart], "attunement": [v.get().strip() for v in self.attune_vars], "spells": list(dict.fromkeys(self._class_granted_spells() + list(self._class_subchoice_spells().keys()) + self._species_granted_spells() + self._feat_granted_spells() + list(self.selected_spells))), "appearance": self.txt_appear.get("1.0", "end").strip(), "backstory": self.txt_backstory.get("1.0", "end").strip(), "alignment": self.var_align_choice.get() if self.var_align_dd.get() else self.ent_align.get().strip(), "languages": self.txt_langs.get("1.0", "end").strip()}











    def _render_preview_images(self):





        tmp = os.path.join(tempfile.gettempdir(), "persona_preview.pdf")





        render_persona_pdf(self.gather_state(), self.db, tmp)





        doc = pymupdf.open(tmp)





        imgs = [tk.PhotoImage(data=p.get_pixmap(dpi=115).tobytes("ppm")) for p in doc]





        doc.close()





        return imgs











    def refresh_preview(self):





        self._preview_imgs = self._render_preview_images()





        self.preview_canvas.delete("all")





        x_off = 12





        for img in self._preview_imgs:





            self.preview_canvas.create_image(x_off, 12, anchor="nw", image=img)





            x_off += img.width() + 16





        self.nb.select(self.tabs[7])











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

