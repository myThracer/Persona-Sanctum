import json, os, re, shutil, ssl, subprocess, sys, tempfile, threading, urllib.request, zipfile
from urllib.parse import urlunsplit

OWNER = "myThracer"
REPO = "Persona-Sanctum"
BRANCH = "main"

def _opener():
    ctx = ssl._create_unverified_context()
    return urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        urllib.request.HTTPSHandler(context=ctx),
    )

def get_remote_sha():
    refs_url = urlunsplit(("https", "github.com", f"/{OWNER}/{REPO}.git/info/refs", "service=git-upload-pack", ""))
    req = urllib.request.Request(refs_url, headers={"User-Agent": "git/2.40.0"})
    with _opener().open(req, timeout=10) as resp:
        body = resp.read().decode("utf-8", errors="ignore")
    m = re.search(rf"([0-9a-f]{{40}})\s+refs/heads/{re.escape(BRANCH)}\b", body)
    return m.group(1) if m else ""

def download_and_stage(parent_dir, on_done, on_err):
    def _worker():
        tmp_dir = tempfile.mkdtemp(prefix="ps_app_upd_")
        try:
            zip_path = os.path.join(tmp_dir, "repo.zip")
            zip_url = urlunsplit(("https", "github.com", f"/{OWNER}/{REPO}/archive/refs/heads/{BRANCH}.zip", "", ""))
            req = urllib.request.Request(zip_url, headers={"User-Agent": "PersonaSanctum"})
            with _opener().open(req, timeout=30) as resp, open(zip_path, "wb") as out:
                shutil.copyfileobj(resp, out)
            extract_dir = os.path.join(tmp_dir, "extracted")
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(extract_dir)
            sub_dirs = [os.path.join(extract_dir, d) for d in os.listdir(extract_dir) if os.path.isdir(os.path.join(extract_dir, d))]
            src_root = sub_dirs[0] if sub_dirs else extract_dir
            try:
                sha = get_remote_sha()
                cfg_file = os.path.join(parent_dir, "data_source.json")
                cfg = json.load(open(cfg_file, "r", encoding="utf-8")) if os.path.isfile(cfg_file) else {}
                if sha:
                    cfg["app_sha"] = sha
                    json.dump(cfg, open(cfg_file, "w", encoding="utf-8"), indent=2)
            except Exception:
                pass
            is_frozen = bool(getattr(sys, "frozen", False))
            on_done(is_frozen, src_root, tmp_dir)
        except Exception as ex:
            shutil.rmtree(tmp_dir, ignore_errors=True)
            on_err(ex)

    threading.Thread(target=_worker, daemon=True).start()
