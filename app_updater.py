import ssl
﻿import json, os, shutil, ssl, subprocess, sys, tempfile, threading, urllib.request, zipfile
from urllib.parse import urlunsplit

OWNER, REPO = "myThracer", "Persona-Sanctum"

def _opener():
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ssl._create_unverified_context()))

def get_remote_sha():
    api_u = urlunsplit(("https", "://github.com", f"/repos/{OWNER}/{REPO}/commits/main", "", ""))
    req = urllib.request.Request(api_u, headers={"User-Agent": "PersonaSanctum", "Accept": "application/vnd.github+json"})
    with _opener().open(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8")).get("sha", "")

def download_and_stage(parent_dir, on_done, on_err):
    def _work():
        tmp_dir = tempfile.mkdtemp(prefix="ps_app_upd_")
        try:
            remote_sha = get_remote_sha()
            is_frozen = getattr(sys, "frozen", False)
            zip_url = urlunsplit(("https", "github.com", f"/{OWNER}/{REPO}/archive/refs/heads/main.zip", "", ""))
            if is_frozen:
                try:
                    rel_u = urlunsplit(("https", "://github.com", f"/repos/{OWNER}/{REPO}/releases/latest", "", ""))
                    r_req = urllib.request.Request(rel_u, headers={"User-Agent": "PersonaSanctum", "Accept": "application/vnd.github+json"})
                    with _opener().open(r_req, timeout=10) as r_resp:
                        assets = json.loads(r_resp.read().decode("utf-8")).get("assets", [])
                    z_asset = next((a for a in assets if a.get("name", "").lower().endswith(".zip")), None)
                    if z_asset and z_asset.get("browser_download_url"):
                        zip_url = z_asset["browser_download_url"]
                except Exception:
                    pass
            local_zip = os.path.join(tmp_dir, "app_update.zip")
            d_req = urllib.request.Request(zip_url, headers={"User-Agent": "PersonaSanctum"})
            with _opener().open(d_req, timeout=30) as d_resp, open(local_zip, "wb") as d_out:
                shutil.copyfileobj(d_resp, d_out)
            ext_dir = os.path.join(tmp_dir, "extracted")
            with zipfile.ZipFile(local_zip, "r") as zf:
                zf.extractall(ext_dir)
            entries = os.listdir(ext_dir)
            src_root = os.path.join(ext_dir, entries[0]) if len(entries) == 1 and os.path.isdir(os.path.join(ext_dir, entries[0])) else ext_dir
            cfg_file = os.path.join(parent_dir, "data_source.json")
            cfg = json.load(open(cfg_file, "r", encoding="utf-8")) if os.path.isfile(cfg_file) else {}
            if remote_sha:
                cfg["app_sha"] = remote_sha
                json.dump(cfg, open(cfg_file, "w", encoding="utf-8"), indent=2)
            on_done(is_frozen, src_root, tmp_dir)
        except Exception as ex:
            shutil.rmtree(tmp_dir, ignore_errors=True)
            on_err(ex)
    threading.Thread(target=_work, daemon=True).start()
