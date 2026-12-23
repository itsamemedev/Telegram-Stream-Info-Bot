"""nc.updater — Selbst-Update aus dem GitHub-Repo (bot-frei, stdlib-only).

════════════════════════════════════════════════════════════════════════
WOFUER
════════════════════════════════════════════════════════════════════════
Holt den aktuellen Stand des oeffentlichen Repos, vergleicht ihn Datei fuer
Datei mit dem Bestand auf der Platte und schreibt die Unterschiede — mit
vorherigem Backup und moeglichem Rueckrollen. Bedient wird das aus dem
Dashboard (Uebersicht, ganz vorn) und per Telegram-Kommando.

════════════════════════════════════════════════════════════════════════
DIE VIER REGELN, DIE HIER ALLES TRAGEN
════════════════════════════════════════════════════════════════════════
1. **Betriebsdaten sind unantastbar.** `.env`, Datenbanken, Logs, Aufnahmen,
   das Archiv und die vom News-Agenten geschriebene `website/news.json` werden
   NIE angefasst (`PROTECTED`). Ein Update, das die `.env` mit der
   `.env.example` ueberschreibt, kostet 352 Variablen — genau das verhindert
   die Liste.
2. **Nur hinzufuegen und ersetzen, nie loeschen.** Eine lokale Datei, die im
   Archiv fehlt, bleibt liegen. Andernfalls raeumt ein Update eigene Skripte
   und Notizen weg, und das faellt erst Wochen spaeter auf.
3. **Nichts wird geschrieben, bevor das Backup steht.** Jede Datei, die
   ersetzt wird, liegt vorher im Backup-ZIP. `rollback()` stellt genau diesen
   Stand wieder her — auch ohne laufenden Bot, ueber `tools/zurueck.py`.
4. **Ein Stand, der hier nicht startet, kommt nicht auf die Platte** (v5.33).
   Vor dem Backup laedt `nc/probestart.py` ihn in einem eigenen Ordner. Und
   geschrieben wird in zwei Schritten: erst jede Datei fertig neben ihr Ziel,
   dann alle umbenennen. Eine volle Platte faellt damit im ersten Schritt auf,
   wenn noch nichts ersetzt ist.

════════════════════════════════════════════════════════════════════════
WARUM BOT-FREI
════════════════════════════════════════════════════════════════════════
Wie nc.news/nc.marketing: die Entscheidungslogik — was ist geschuetzt, was
aendert sich, was wandert ins Backup — sind reine Funktionen ueber Namen und
Hashes. Ein Update laesst sich damit trocken durchrechnen (`dry_run`), ohne
dass eine einzige Datei angefasst wird, und die Fallstricke (Zip-Slip,
absolute Pfade) sind ohne laufenden Bot testbar.
"""

import functools
import hashlib
import io
import json
import os
import posixpath
import shutil
import threading
import time
import urllib.error
import urllib.request
import zipfile
from dataclasses import dataclass, field

from nc import sicherpfad as _nc_sicherpfad   # v4.2-W2: ein Riegel fuer alle
from nc import laufstand as _nc_laufstand     # v5.11.4: Marke fuer „teilweise"
from nc import probestart as _nc_probestart   # v5.33: startet der neue Stand hier?

# ───────────────────────────────────────────────────────────────────────
# Vorgaben
# ───────────────────────────────────────────────────────────────────────

REPO_DEFAULT = "itsamemedev/Telegram-Stream-Info-Bot"
BRANCH_DEFAULT = "main"
STATE_FILE = ".nc_update.json"          # zuletzt eingespielter Stand
BACKUP_DIR = "backups"
USER_AGENT = "NIGHTCRAWLER-Updater"

# Deckel gegen ein entartetes Archiv. Ein einzelnes File > 40 MB oder ein
# Archiv > 200 MB entpackt gehoert nicht in dieses Repo — dann stimmt etwas
# nicht, und ein voller Datentraeger legt den Bot lahm.
MAX_FILE_BYTES = 40 * 1024 * 1024
MAX_TOTAL_BYTES = 200 * 1024 * 1024

NEU = ".ncnew"                # fertig geschrieben, noch nicht an seinem Platz


def _t(text):
    """Markiert Benutzertext fuer tools/i18n_extract.py; uebersetzt wird in der
       Route und in Telegram."""
    return text


# Steht hinter jedem Fehler mit `unveraendert`: der Bestand ist noch der alte.
NICHTS = _t("Es wurde nichts geändert.")
CI_ROT_TEXT = _t("Die Prüfungen dieses Stands sind bei GitHub fehlgeschlagen.")
NICHT_DRAN = _t("Dieses Backup gehört nicht zum laufenden Stand. Zurück geht es nur Schritt für Schritt.")

# ───────────────────────────────────────────────────────────────────────
# Was NIE ueberschrieben wird
# ───────────────────────────────────────────────────────────────────────
# Praefixe (Ordner) und exakte Namen. Verglichen wird auf dem normalisierten
# POSIX-Pfad relativ zur Wurzel, klein geschrieben.

PROTECTED_PREFIXES = (
    ".git/", ".venv/", "venv/", "env/", "logs/", "log/",
    "recordings/", "aufnahmen/", "archive/", "archiv/",
    "backups/", "backup/", "data/", "db/", "build/",
    "__pycache__/", ".pytest_cache/", ".mypy_cache/", ".ruff_cache/",
    "node_modules/", "models/", "voices/", "tmp/", "temp/",
)

PROTECTED_NAMES = (
    ".env", ".env.local", ".env.production",
    "config.json", "app_config.json", "cookies.txt", "cookies.json",
    # v5.4-W195: die Datei, die der Bot WIRKLICH liest (bot.py COOKIE_FILE).
    # Geschuetzt war nur „cookies.txt" — ein Name, den nichts schreibt.
    "tiktok_cookies.txt",
    STATE_FILE,
    # Der News-Agent schreibt diese Datei im Betrieb. Kaeme sie aus dem
    # Archiv zurueck, waere die Website schlagartig wieder auf dem Stand
    # des letzten Commits — inklusive verschwundener News.
    "website/news.json",
)

PROTECTED_SUFFIXES = (
    ".db", ".db-wal", ".db-shm", ".sqlite", ".sqlite3",
    ".log", ".session", ".pyc", ".bak", ".pem", ".key",
)


# ───────────────────────────────────────────────────────────────────────
# Konfiguration (Injection statt Modul-Konstanten — .env wird teils erst
# nach den ersten Imports geladen, siehe CLAUDE.md)
# ───────────────────────────────────────────────────────────────────────

@dataclass
class UpdaterConfig:
    root: str = "."
    repo: str = REPO_DEFAULT
    branch: str = BRANCH_DEFAULT
    token: str = ""                 # optionales GitHub-Token (Rate-Limit)
    timeout: float = 30.0
    enabled: bool = True            # Schreiben erlaubt? Pruefen geht immer.
    restart_cmd: str = ""           # z. B. "systemctl restart tiktok-bot"
    keep_backups: int = 10


_CFG = UpdaterConfig()
_LOG = None


def configure(**kw):
    """Konfiguration nachreichen. Unbekannte Schluessel werden ignoriert,
       damit ein aelterer Aufrufer nicht am neuen Feld zerbricht."""
    global _LOG
    if "logger" in kw:
        _LOG = kw.pop("logger")
    for k, v in kw.items():
        if hasattr(_CFG, k) and v is not None:
            setattr(_CFG, k, v)
    return _CFG


def settings():
    """Der aktive Stand — ohne Token, der gehoert nicht in eine API-Antwort."""
    return {"repo": _CFG.repo, "branch": _CFG.branch, "root": _CFG.root,
            "enabled": bool(_CFG.enabled), "has_token": bool(_CFG.token),
            "restart_cmd": _CFG.restart_cmd, "keep_backups": _CFG.keep_backups}


def _log(level, msg, *a, **kw):
    if _LOG is None:
        return
    try:
        getattr(_LOG, level)(msg, *a, **kw)
    except Exception:
        # Der Fehlerkanal selbst bleibt still — Loggen erzeugt hier Rekursion.
        pass


# ───────────────────────────────────────────────────────────────────────
# Reine Helfer — hier steckt die Entscheidungslogik, voll testbar
# ───────────────────────────────────────────────────────────────────────

def strip_archive_root(name: str) -> str:
    """GitHub packt alles unter `<repo>-<branch>/`. Diese eine Ebene faellt weg.

    Liefert "" fuer den Wurzeleintrag selbst — der Aufrufer ueberspringt ihn."""
    name = (name or "").replace("\\", "/").lstrip("/")
    if "/" not in name:
        return ""
    return name.split("/", 1)[1]


def normalize(rel: str) -> str:
    """Auf POSIX normalisieren. Liefert "" fuer alles, was aus der Wurzel
       ausbrechen wuerde — der Zip-Slip-Riegel."""
    rel = (rel or "").replace("\\", "/").strip()
    if not rel or rel.startswith("/") or ":" in rel.split("/", 1)[0]:
        return ""                       # absolut oder Laufwerksbuchstabe
    norm = posixpath.normpath(rel)
    if norm in (".", "..") or norm.startswith("../") or norm.startswith("/"):
        return ""
    return norm


def is_protected(rel: str) -> bool:
    """Gehoert der Pfad zu den Betriebsdaten, die ein Update nie anfasst?"""
    rel = normalize(rel)
    if not rel:
        return True                     # unbrauchbar = auf keinen Fall schreiben
    low = rel.lower()
    if low in PROTECTED_NAMES:
        return True
    if any(low.startswith(p) for p in PROTECTED_PREFIXES):
        return True
    if any(low.endswith(s) for s in PROTECTED_SUFFIXES):
        return True
    # Auch in Unterordnern: .../logs/... , .../__pycache__/...
    parts = low.split("/")
    if any((p + "/") in PROTECTED_PREFIXES for p in parts[:-1]):
        return True
    if parts[-1] in PROTECTED_NAMES:
        return True
    return False


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(262144), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class Plan:
    """Was ein Update tun WUERDE. Getrennt vom Ausfuehren, damit `dry_run`
       exakt dasselbe rechnet wie der Ernstfall."""
    new: list = field(default_factory=list)        # [rel, ...]
    changed: list = field(default_factory=list)    # [rel, ...]
    same: int = 0
    protected: list = field(default_factory=list)  # uebersprungen (Betriebsdaten)
    rejected: list = field(default_factory=list)   # unbrauchbarer Pfad / zu gross
    total_bytes: int = 0

    def touched(self):
        return list(self.new) + list(self.changed)

    def as_dict(self):
        return {"new": self.new, "changed": self.changed, "same": self.same,
                "protected": self.protected, "rejected": self.rejected,
                "bytes": self.total_bytes,
                "count": len(self.new) + len(self.changed)}


def build_plan(entries, local_hash):
    """Aus (rel, size, sha) je Archiv-Datei den Plan bauen.

    `local_hash(rel)` liefert den sha256 der lokalen Datei oder None, wenn es
    sie nicht gibt. Rein — kein Dateisystem, kein Netz, keine Reihenfolge-
    abhaengigkeit."""
    plan = Plan()
    for rel, size, sha in entries:
        norm = normalize(rel)
        if not norm:
            plan.rejected.append(rel or "?")
            continue
        if size > MAX_FILE_BYTES:
            plan.rejected.append(norm)
            continue
        if is_protected(norm):
            plan.protected.append(norm)
            continue
        cur = local_hash(norm)
        if cur is None:
            plan.new.append(norm)
            plan.total_bytes += size
        elif cur != sha:
            plan.changed.append(norm)
            plan.total_bytes += size
        else:
            plan.same += 1
    plan.new.sort()
    plan.changed.sort()
    plan.protected.sort()
    return plan


def short_sha(sha: str) -> str:
    return (sha or "")[:7]


def describe(check: dict) -> str:
    """Einzeiler fuer Telegram/Log. Sagt den Zustand, nicht das Verfahren."""
    if not check.get("ok"):
        return f"Update-Pruefung fehlgeschlagen: {check.get('error') or 'unbekannt'}"
    if check.get("teilweise"):
        fehl = check.get("fehlgeschlagen") or []
        return ("Unvollstaendig eingespielt: %d Datei(en) nicht geschrieben (%s) — "
                "der Bestand ist gemischt. Erneut aktualisieren."
                % (len(fehl), (", ".join(fehl[:3]) + (" …" if len(fehl) > 3 else "")) or "?"))
    if check.get("update_available"):
        r = check.get("remote") or {}
        return (f"Neuer Stand verfuegbar: {short_sha(r.get('sha'))} "
                f"vom {(r.get('date') or '?')[:10]} — {r.get('message') or ''}".strip())
    if not check.get("local_known"):
        return ("Stand unbekannt (noch kein Update ueber diesen Weg eingespielt) — "
                "Vergleich per Trockenlauf moeglich.")
    return "Alles aktuell."


# ───────────────────────────────────────────────────────────────────────
# Pfade
# ───────────────────────────────────────────────────────────────────────

def _root() -> str:
    return os.path.abspath(_CFG.root or ".")


def _abs(rel: str) -> str:
    """Absoluter Zielpfad — mit zweitem Riegel gegen Ausbruch aus der Wurzel.

    Die Pruefung ist bewusst doppelt: `normalize()` faengt `../` im Archiv-
    namen, diese hier faengt zusaetzlich Symlinks und Sonderfaelle des
    Dateisystems. Ein Zip-Slip schreibt sonst nach /etc.

    v4.2-W2: Der Anspruch stand schon im Kommentar, die Umsetzung hielt ihn
    NICHT ein. `os.path.abspath` loest Symlinks nicht auf — steht in der
    Wurzel ein Link `raus -> /etc`, dann ist `abspath(root/raus/passwd)`
    genau `root/raus/passwd`, die startswith-Pruefung sagt "drin", und
    geschrieben wird nach /etc/passwd. Nur `realpath` loest den Link auf.
    Nachgemessen: abspath+startswith = True, realpath+commonpath = False.

    Ausserdem `commonpath` statt `startswith`: `/opt/nc2` beginnt mit
    `/opt/nc`, liegt aber nicht darin.
    """
    root = _root()
    p = os.path.abspath(os.path.join(root, rel))
    if not _nc_sicherpfad.unter(root, p):
        raise ValueError(f"Pfad verlaesst die Wurzel: {rel}")
    return p


def _state_path() -> str:
    return os.path.join(_root(), STATE_FILE)


def local_state() -> dict:
    """Der zuletzt ueber diesen Weg eingespielte Stand. {} wenn noch keiner."""
    try:
        with open(_state_path(), "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _write_state(d: dict):
    tmp = _state_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(tmp, _state_path())


def _git_head() -> str:
    """Falls die Ablage ein Git-Checkout ist, ist der HEAD die ehrlichste
       Quelle fuer den lokalen Stand. Auf dem Server (ZIP-Auslieferung)
       existiert .git nicht — dann greift der State-File."""
    try:
        head = os.path.join(_root(), ".git", "HEAD")
        with open(head, "r", encoding="utf-8") as f:
            line = f.read().strip()
        if line.startswith("ref:"):
            ref = line.split(" ", 1)[1].strip()
            rp = os.path.join(_root(), ".git", *ref.split("/"))
            if os.path.exists(rp):
                with open(rp, "r", encoding="utf-8") as f:
                    return f.read().strip()
            packed = os.path.join(_root(), ".git", "packed-refs")
            with open(packed, "r", encoding="utf-8") as f:
                for ln in f:
                    if ln.strip().endswith(" " + ref):
                        return ln.split(" ", 1)[0].strip()
            return ""
        return line if len(line) == 40 else ""
    except Exception:
        return ""


def local_head() -> tuple:
    """(sha, quelle). quelle ∈ {"update", "teilweise", "git", ""}.

    v5.11.4 (UPD-1): nach einem Update mit Fehlschlaegen traegt der Stand die
    Marke `+teilweise` — der alte Stand plus der Hinweis, dass die Platte
    gemischt ist. Ohne sie meldeten check(), /healthz, /api/version und der
    Laufstand „aktuell" fuer einen Bestand, der weder alt noch neu ist."""
    st = local_state()
    if st.get("teilweise"):
        basis = st.get("sha") or _git_head()
        return basis + _nc_laufstand.TEILWEISE_MARKE, "teilweise"
    if st.get("sha"):
        return st["sha"], "update"
    g = _git_head()
    if g:
        return g, "git"
    return "", ""


# ───────────────────────────────────────────────────────────────────────
# Netz
# ───────────────────────────────────────────────────────────────────────

def _open(url: str, accept: str):
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT, "Accept": accept,
        **({"Authorization": f"Bearer {_CFG.token}"} if _CFG.token else {}),
    })
    return urllib.request.urlopen(req, timeout=_CFG.timeout)


def remote_head() -> dict:
    """Der neueste Commit des Branches. Wirft bei Netz-/HTTP-Fehlern."""
    url = f"https://api.github.com/repos/{_CFG.repo}/commits/{_CFG.branch}"
    with _open(url, "application/vnd.github+json") as r:
        d = json.loads(r.read().decode("utf-8", "replace"))
    commit = d.get("commit") or {}
    author = commit.get("author") or {}
    msg = (commit.get("message") or "").strip().splitlines()
    return {"sha": d.get("sha") or "", "date": author.get("date") or "",
            "message": msg[0] if msg else "", "author": author.get("name") or "",
            "url": d.get("html_url") or ""}


# Der Stand eines Commits aendert sich nicht mehr, sobald alle Pruefungen
# durch sind. Gemerkt, weil das Deck bei jedem Laden fragt und GitHub ohne
# Token 60 Abrufe je Stunde und Adresse erlaubt.
_GEMERKT = {}
CI_GRUEN, CI_ROT, CI_LAEUFT, CI_UNBEKANNT = "gruen", "rot", "laeuft", "unbekannt"
_ROT = ("failure", "timed_out", "startup_failure")
MAX_STAENDE = 20


def ci_lage(sha: str) -> dict:
    """{lage, fehlgeschlagen} — was GitHubs Pruefungen zu diesem Commit sagen.

    Ein Fehler bei der Abfrage ist „unbekannt" und haelt nichts auf: ob das
    Update taugt, entscheidet der Probestart, nicht die Erreichbarkeit einer
    zweiten Schnittstelle."""
    if not sha:
        return {"lage": CI_UNBEKANNT, "fehlgeschlagen": []}
    if ("ci", sha) in _GEMERKT:
        return _GEMERKT[("ci", sha)]
    url = f"https://api.github.com/repos/{_CFG.repo}/commits/{sha}/check-runs?per_page=100"
    try:
        with _open(url, "application/vnd.github+json") as r:
            laeufe = json.loads(r.read().decode("utf-8", "replace")).get("check_runs") or []
    except Exception as e:
        _log("info", "Update: Pruefungen zu %s nicht abfragbar: %s", short_sha(sha), e)
        return {"lage": CI_UNBEKANNT, "fehlgeschlagen": []}
    rot = sorted({str(x.get("name")) for x in laeufe if x.get("conclusion") in _ROT})
    offen = any(x.get("status") != "completed" for x in laeufe)
    lage = CI_ROT if rot else CI_LAEUFT if offen else CI_GRUEN if laeufe else CI_UNBEKANNT
    aus = {"lage": lage, "fehlgeschlagen": rot}
    if laeufe and not offen:
        _GEMERKT[("ci", sha)] = aus
    return aus


def aenderungen(basis: str, kopf: str):
    """[{sha, date, message}, …], das Neueste zuerst: was zwischen dem Stand hier
       und dem im Repo liegt. None, wenn es sich nicht sagen laesst — auch dann,
       wenn `basis` unter den letzten MAX_STAENDE nicht vorkommt."""
    if not basis or not kopf:
        return None
    if ("neu", basis, kopf) in _GEMERKT:
        return _GEMERKT[("neu", basis, kopf)]
    url = f"https://api.github.com/repos/{_CFG.repo}/commits?sha={kopf}&per_page={MAX_STAENDE}"
    try:
        with _open(url, "application/vnd.github+json") as r:
            liste = json.loads(r.read().decode("utf-8", "replace"))
        aus = []
        for c in liste:
            if c["sha"] == basis:
                break
            zeilen = (c["commit"]["message"] or "").strip().splitlines()
            aus.append({"sha": short_sha(c["sha"]), "message": zeilen[0] if zeilen else "",
                        "date": (c["commit"].get("author") or {}).get("date") or ""})
        else:
            aus = None
    except Exception as e:
        _log("info", "Update: Aenderungen seit %s nicht abfragbar: %s", short_sha(basis), e)
        return None
    _GEMERKT[("neu", basis, kopf)] = aus
    return aus


def zip_url() -> str:
    return f"https://codeload.github.com/{_CFG.repo}/zip/refs/heads/{_CFG.branch}"


def repo_url() -> str:
    return f"https://github.com/{_CFG.repo}"


def commit_zip_url(sha: str) -> str:
    """Archiv GENAU dieses Commits. Siehe download_zip()."""
    return f"https://codeload.github.com/{_CFG.repo}/zip/{sha}"


def download_zip(progress=None, sha: str = "") -> bytes:
    """Das Archiv holen. `progress(gelesen, gesamt_oder_None)` optional.

    v4.2-W149: mit `sha` das Archiv GENAU des Commits, den remote_head()
    gemeldet hat. Vorher kam immer der Branch-Kopf: ein Push zwischen
    Abfrage und Download spielte den neueren Stand ein und schrieb den
    aelteren SHA nach .nc_update.json — /healthz, /api/version und
    nc/laufstand.py meldeten danach einen Stand, der nicht auf der Platte
    lag."""
    url = commit_zip_url(sha) if sha else zip_url()
    with _open(url, "application/zip") as r:
        total = int(r.headers.get("Content-Length") or 0) or None
        buf = io.BytesIO()
        read = 0
        while True:
            chunk = r.read(262144)
            if not chunk:
                break
            read += len(chunk)
            if read > MAX_TOTAL_BYTES:
                raise ValueError("Archiv groesser als erlaubt — abgebrochen.")
            buf.write(chunk)
            if progress:
                progress(read, total)
    return buf.getvalue()


# ───────────────────────────────────────────────────────────────────────
# Pruefen
# ───────────────────────────────────────────────────────────────────────

def check() -> dict:
    """Billige Pruefung: ein GitHub-API-Aufruf, kein Download."""
    sha, src = local_head()
    st = local_state()
    teilweise = src == "teilweise"
    if teilweise:
        sha = sha[:-len(_nc_laufstand.TEILWEISE_MARKE)]
    out = {"ok": True, "repo": _CFG.repo, "branch": _CFG.branch,
           "repo_url": repo_url(), "zip_url": zip_url(),
           "enabled": bool(_CFG.enabled),
           "local": {"sha": sha, "short": short_sha(sha), "source": src},
           "local_known": bool(sha) or teilweise, "last_update": st or None,
           "teilweise": teilweise,
           "fehlgeschlagen": list(st.get("fehlgeschlagen") or []) if teilweise else []}
    try:
        rem = remote_head()
    except urllib.error.HTTPError as e:
        out.update(ok=False, error=f"GitHub antwortete {e.code} — "
                   f"{'Rate-Limit, spaeter erneut' if e.code in (403, 429) else 'Repo/Branch pruefen'}")
        out["summary"] = describe(out)
        return out
    except Exception as e:
        out.update(ok=False, error=f"GitHub nicht erreichbar: {e}")
        out["summary"] = describe(out)
        return out
    rem["short"] = short_sha(rem.get("sha"))
    out["remote"] = rem
    # Ehrlich bleiben: ohne bekannten lokalen Stand ist "es gibt ein Update"
    # eine Behauptung, kein Befund. Dann sagt der Trockenlauf die Wahrheit.
    # Teilweise eingespielt heisst: es gibt etwas einzuspielen, auch wenn der
    # Ziel-SHA schon der aktuelle ist — die fehlenden Dateien.
    out["update_available"] = bool(teilweise or (sha and rem.get("sha") and sha != rem["sha"]))
    if out["update_available"]:
        out["ci"] = ci_lage(rem.get("sha") or "")
        out["neu"] = aenderungen(sha, rem.get("sha") or "")
    out["summary"] = describe(out)
    return out


# ───────────────────────────────────────────────────────────────────────
# Anwenden
# ───────────────────────────────────────────────────────────────────────

def _read_archive(data: bytes):
    """(zipfile, [(rel, size, sha), ...]) — Verzeichnisse und die Wurzel raus."""
    zf = zipfile.ZipFile(io.BytesIO(data))
    entries = []
    for info in zf.infolist():
        if info.is_dir():
            continue
        rel = strip_archive_root(info.filename)
        if not rel:
            continue
        entries.append((rel, info.file_size, None, info))
    return zf, entries


def _entries_with_hash(zf, entries):
    out = []
    for rel, size, _sha, info in entries:
        if size > MAX_FILE_BYTES:
            out.append((rel, size, ""))
            continue
        try:
            out.append((rel, size, sha256_bytes(zf.read(info))))
        except Exception:
            out.append((rel, size, ""))
    return out


def _local_hash_fn():
    def fn(rel):
        try:
            p = _abs(rel)
        except ValueError:
            return None
        if not os.path.isfile(p):
            return None
        try:
            return sha256_file(p)
        except Exception:
            return None
    return fn


def _backup(paths, tag: str, neu=(), vorstand=None) -> str:
    """Alle zu ersetzenden Dateien in ein ZIP legen. Liefert den Dateinamen.

    Laeuft VOR dem ersten Schreibvorgang. Ohne diesen Schritt ist ein Update
    nicht rueckrollbar, und Deploy laeuft hier direkt gegen Produktion."""
    bdir = os.path.join(_root(), BACKUP_DIR)
    os.makedirs(bdir, exist_ok=True)
    name = f"nc_update_{tag}.zip"
    # v5.33: erst fertig, dann unter dem Namen, den list_backups() sieht. Ein
    # bei voller Platte abgebrochenes Backup war sonst das neueste — ein
    # gueltiges ZIP mit einer von 22 Dateien und ohne Manifest —, und
    # „Zurueckrollen" spielte genau das ein und meldete Erfolg.
    path = os.path.join(bdir, name)
    halb = path + NEU
    try:
        _backup_schreiben(halb, paths, neu, vorstand)
        os.replace(halb, path)
    except BaseException:
        _entfernen(halb)
        raise
    _prune_backups()
    return name


def _backup_schreiben(ziel, paths, neu, vorstand):
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        saved = []
        for rel in paths:
            try:
                p = _abs(rel)
            except ValueError:
                continue
            if os.path.isfile(p):
                z.write(p, rel)
                saved.append(rel)
        # v5.11.4 (UPD-2): der Rollback braucht zwei Dinge, die nicht als
        # Datei im ZIP liegen koennen — welche Dateien das Update NEU anlegt
        # (sie gibt es vorher nicht, also auch kein Backup davon) und welchen
        # Stand .nc_update.json vorher trug. `vorstand` None heisst: es gab
        # keine Datei.
        z.writestr("_manifest.json", json.dumps(
            {"created": time.time(), "files": saved, "root": _root(),
             "neu": list(neu), "vorstand": vorstand},
            ensure_ascii=False, indent=2))


def _entfernen(p):
    try:
        os.remove(p)
    except FileNotFoundError as e:
        _log("debug", "Update: nichts wegzuraeumen: %s", e)
    except OSError as e:
        _log("warning", "Update: %s bleibt liegen: %s", p, e)


def _prune_backups():
    """Alte Backups abraeumen — sonst laeuft die Platte des Servers voll."""
    keep = max(1, int(_CFG.keep_backups or 10))
    bdir = os.path.join(_root(), BACKUP_DIR)
    try:
        files = sorted((f for f in os.listdir(bdir)
                        if f.startswith("nc_update_") and f.endswith(".zip")))
        for f in files[:-keep]:
            os.remove(os.path.join(bdir, f))
    except Exception as e:
        _log("warning", "Backup-Abraeumen fehlgeschlagen: %s", e)


def list_backups() -> list:
    bdir = os.path.join(_root(), BACKUP_DIR)
    out = []
    try:
        for f in sorted(os.listdir(bdir), reverse=True):
            if not (f.startswith("nc_update_") and f.endswith(".zip")):
                continue
            p = os.path.join(bdir, f)
            n, vor = 0, None
            try:
                with zipfile.ZipFile(p) as z:
                    n = len([i for i in z.infolist()
                             if not i.is_dir() and i.filename != "_manifest.json"])
                    vor = json.loads(z.read("_manifest.json")).get("vorstand")
            except Exception as e:
                _log("warning", "Update: Backup %s nicht vollstaendig lesbar: %s", f, e)
            vor = vor if isinstance(vor, dict) else {}
            # `stand`: wohin dieses Backup zurueckfuehrt — steht in der Rueckfrage.
            out.append({"name": f, "size": os.path.getsize(p),
                        "mtime": os.path.getmtime(p), "files": n,
                        "stand": {"short": short_sha(vor.get("sha")),
                                  "message": vor.get("message") or "",
                                  "date": vor.get("date") or ""}})
    except Exception:
        pass
    return out


def rueckweg(sicherungen=None) -> str:
    """Das Backup, das vom LAUFENDEN Stand einen Schritt zurueckfuehrt, sonst "".

    Bis v5.32 nahm „Zurueckrollen" immer das neueste. Ein Backup enthaelt nur,
    was sein Update ersetzt hat: zweimal geklickt kam zweimal dasselbe, und ein
    aelteres direkt einzuspielen haette zwei Staende gemischt. Jeder Stand
    merkt sich deshalb sein eigenes (`backup` in .nc_update.json)."""
    st = local_state()
    # neuestes zuerst
    namen = [b["name"] for b in (list_backups() if sicherungen is None else sicherungen)]
    if st.get("backup"):
        return st["backup"] if st["backup"] in namen else ""
    if not os.path.isfile(_state_path()):
        return ""                 # nie aktualisiert oder schon ganz zurueck
    # Staende von vor v5.33 ohne diesen Eintrag: das neueste, das nicht gerade
    # erst zurueckgespielt wurde.
    schon = st.get("zurueckgespielt") or ""
    return next((n for n in namen if not schon or n < schon), "")


def ausfuehrbar_im_archiv(info) -> bool:
    """Traegt der ZIP-Eintrag ein Ausfuehrungsrecht? GitHub legt den
    Unix-Modus aus dem Git-Baum in die oberen 16 Bit von external_attr."""
    return bool(((getattr(info, "external_attr", 0) or 0) >> 16) & 0o111)


def _bereitlegen(rel: str, data: bytes, ausfuehrbar=None):
    """Fertig neben das Ziel schreiben — und das Ausfuehrungsrecht NICHT
    verlieren. -> (bereitgelegte Datei, Ziel); ersetzt wird hier noch nichts.

    v4.2-W148. Bis hierher entstand jede Datei mit den Vorgaberechten (644):
    nach dem ersten Update ueber das Deck waren installer.sh und
    observability.sh nicht mehr ausfuehrbar, und `sudo ./update.sh` endete in
    „Permission denied (os error 13)" — gemeldet auf Ubuntu 26.04.
    `ausfuehrbar`: True/False aus dem Archiv; None = wie die bisherige Datei."""
    p = os.path.normpath(_abs(rel))
    # Zweiter Riegel, sichtbar fuer CodeQL (W98: `sicherpfad.unter()` ist
    # dicht, aber die Datenflussanalyse sieht ihn nicht). Hier ist er nicht
    # redundant: os.stat/os.chmod sind neue Senken, und ein Riegel, den die
    # Analyse nicht sieht, laesst jede kuenftige Senke unbemerkt durch.
    if not p.startswith(_root() + os.sep):
        raise ValueError("Pfad verlaesst die Wurzel: %s" % rel)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    alt = os.stat(p).st_mode if os.path.exists(p) else None
    tmp = p + NEU
    try:
        with open(tmp, "wb") as f:
            f.write(data)
            f.flush()
            # Sonst steht nach einem Stromausfall hinter dem Umbenennen eine
            # leere Datei: der Name ist dann schneller auf der Platte als der
            # Inhalt.
            os.fsync(f.fileno())
    except BaseException:
        _entfernen(tmp)
        raise
    if ausfuehrbar is None:
        ausfuehrbar = bool(alt is not None and alt & 0o111)
    modus = (alt & 0o777) if alt is not None else (0o666 & ~_umask())
    modus = (modus | ((modus & 0o444) >> 2)) if ausfuehrbar else (modus & ~0o111)
    os.chmod(tmp, modus)
    return tmp, p


def _einsetzen(tmp: str, p: str):
    os.replace(tmp, p)                  # atomar: nie eine halbe .py auf Platte


def _write_file(rel: str, data: bytes, ausfuehrbar=None):
    """Eine einzelne Datei schreiben. Mehrere gehoeren durch _alle_schreiben()."""
    _einsetzen(*_bereitlegen(rel, data, ausfuehrbar))


class NichtBereit(Exception):
    """Eine Datei liess sich nicht bereitlegen. Ersetzt ist noch nichts."""


def _alle_schreiben(dateien, merken, note=None):
    """[(rel, lesen, ausfuehrbar)] -> (geschrieben, [(rel, grund)]).

    Erst alles fertig neben sein Ziel, dann umbenennen. Eine volle Platte oder
    ein fehlendes Recht zeigt sich im ersten Schritt; der raeumt hinter sich auf
    und wirft NichtBereit, und der alte Stand ist unberuehrt. Vorher endete
    dieselbe Lage in einem Gemisch aus altem und neuem Stand (gemessen: 2 von 22
    geschrieben, 20 angefangene Dateien blieben liegen).

    `merken()` laeuft dazwischen und haelt fest, dass der Bestand ab jetzt
    gemischt ist. Stirbt der Prozess beim Umbenennen, steht der Rueckweg damit
    schon in .nc_update.json."""
    bereit = []
    rel = STATE_FILE
    try:
        for i, (rel, lesen, ausfuehrbar) in enumerate(dateien):
            bereit.append((rel, *_bereitlegen(rel, lesen(), ausfuehrbar)))
            if note:
                note(i + 1, len(dateien))
        rel = STATE_FILE
        merken()
    except Exception as e:
        for _rel, tmp, _p in bereit:
            _entfernen(tmp)
        raise NichtBereit(f"{rel}: {e}") from e
    geschrieben, fehl = [], []
    for rel, tmp, p in bereit:
        try:
            _einsetzen(tmp, p)
            geschrieben.append(rel)
        except OSError as e:
            # Laut werden: ein stiller Fehlschlag hier hinterlaesst einen halb
            # aktualisierten Baum, und genau das faellt erst beim naechsten
            # Start als ImportError auf.
            _log("error", "Update: %s nicht geschrieben: %s", rel, e)
            _entfernen(tmp)
            fehl.append((rel, str(e)))
    return geschrieben, fehl


def _umask() -> int:
    m = os.umask(0)
    os.umask(m)
    return m


def rechte_angleichen(raw) -> list:
    """Ausfuehrungsrechte nach dem Archiv setzen — auch fuer Dateien, deren
    INHALT gleich ist. Der Plan vergleicht nur SHA-256: eine Datei, an der
    sich nur das Recht geaendert hat (tools/update.sh in W148), waere nie
    geschrieben worden und bliebe fuer immer 644. -> [rel, …] angeglichen"""
    aus = []
    for rel, _size, _sha, info in raw:
        n = normalize(rel)
        if not n or is_protected(n) or not ausfuehrbar_im_archiv(info):
            continue
        try:
            p = os.path.normpath(_abs(n))
            if not p.startswith(_root() + os.sep):
                raise ValueError("ausserhalb von %s" % _root())
        except ValueError as e:
            # Ein Archivname, der aus der Wurzel fuehrt — der Plan verwirft ihn
            # genauso; hier nur sagen, dass er auch kein Recht bekommt.
            _log("warning", "Update: %s liegt ausserhalb der Wurzel, Recht nicht gesetzt (%s)", n, e)
            continue
        if os.path.isfile(p) and not os.stat(p).st_mode & 0o100:
            m = os.stat(p).st_mode & 0o777
            os.chmod(p, m | ((m & 0o444) >> 2))
            aus.append(n)
    if aus:
        _log("info", "Update: Ausfuehrungsrecht gesetzt fuer %s", ", ".join(aus[:10]))
    return aus


def _probe(zf, raw, plan):
    """Den neuen Stand neben dem laufenden starten (nc/probestart.py)."""
    if not _nc_probestart.noetig(plan.touched()):
        return {"lage": _nc_probestart.ENTFAELLT, "text": "", "detail": "",
                "abhilfe": "", "pakete": None}

    def ziel(ordner, rel):
        p = os.path.normpath(os.path.join(ordner, rel))
        if not p.startswith(ordner + os.sep):
            raise ValueError("Pfad verlaesst den Ordner: %s" % rel)
        return p

    def entpacken(ordner):
        for rel, size, _sha, info in raw:
            n = normalize(rel)
            if not n or size > MAX_FILE_BYTES:
                continue
            p = ziel(ordner, n)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(zf.read(info))

    def zuruecksetzen(ordner):
        for rel in plan.changed:
            shutil.copyfile(_abs(rel), ziel(ordner, rel))
        for rel in plan.new:
            _entfernen(ziel(ordner, rel))

    return _nc_probestart.pruefen(entpacken, zuruecksetzen,
                                  os.path.join(_root(), "requirements.txt"))


def _sperre(ci: dict, probe: dict):
    """Was gegen das Einspielen spricht: {art, text, detail, abhilfe} oder None.

    Nur ein Beweis haelt auf. Eine Pruefung, die nicht ging, tut es nicht."""
    if probe["lage"] == _nc_probestart.GESCHEITERT:
        return {"art": "probe", "text": probe["text"], "detail": probe["detail"],
                "abhilfe": probe["abhilfe"]}
    if ci["lage"] == CI_ROT:
        return {"art": "ci", "text": CI_ROT_TEXT,
                "detail": ", ".join(ci["fehlgeschlagen"]), "abhilfe": ""}
    return None


def _holen(note):
    """-> (remote, zipfile, eintraege). Wirft ValueError mit dem Grund."""
    note("check", 2, _t("Stand bei GitHub wird abgefragt …"))
    try:
        rem = remote_head()
    except Exception as e:
        raise ValueError(f"GitHub nicht erreichbar: {e}") from e
    note("download", 8, _t("Archiv wird geladen …"))
    try:
        data = download_zip(lambda got, tot: note(
            "download", 8 + (44 * got / tot if tot else 20),
            _t("Archiv wird geladen …")), sha=rem.get("sha") or "")
    except Exception as e:
        raise ValueError(f"Download fehlgeschlagen: {e}") from e
    note("compare", 53, _t("Dateien werden verglichen …"))
    try:
        zf, raw = _read_archive(data)
    except Exception as e:
        raise ValueError(f"Archiv unlesbar: {e}") from e
    if sum(size for _rel, size, _sha, _info in raw) > MAX_TOTAL_BYTES:
        raise ValueError("Archiv entpackt groesser als erlaubt — abgebrochen.")
    return rem, zf, raw


def _einspielen(zf, raw, plan, rem, note) -> dict:
    """Backup, schreiben, Stand merken. -> die Felder fuers Ergebnis."""
    note("backup", 70, _t("Backup wird angelegt …"))
    try:
        backup = _backup(plan.changed, time.strftime("%Y%m%d-%H%M%S"), neu=plan.new,
                         vorstand=local_state() if os.path.isfile(_state_path()) else None)
    except Exception as e:
        # Ohne Backup wird NICHT geschrieben — sonst gibt es keinen Weg zurueck.
        return {"ok": False, "error": f"Backup fehlgeschlagen, Update abgebrochen: {e}",
                "unveraendert": True}
    by_name = {normalize(rel): info for rel, _size, _sha, info in raw}
    dateien = [(rel, functools.partial(zf.read, by_name[rel]),
                ausfuehrbar_im_archiv(by_name[rel])) for rel in plan.touched()]
    for rel in by_name:                 # Reste eines abgebrochenen Laufs
        rest = _abs(rel) + NEU if rel and not is_protected(rel) else ""
        if rest and os.path.isfile(rest):
            _entfernen(rest)
    try:
        written, failed = _alle_schreiben(
            dateien, lambda: _gemischt(backup, plan.touched(), rem.get("sha") or ""),
            lambda i, n: note("write", 74 + 24 * i / n, _t("Dateien werden geschrieben …")))
    except NichtBereit as e:
        # Das Backup fuehrt zu einem Stand, der gar nicht verlassen wurde.
        _entfernen(os.path.join(_root(), BACKUP_DIR, backup))
        _log("error", "Update abgebrochen, der alte Stand ist unveraendert: %s", e)
        return {"ok": False, "error": str(e), "unveraendert": True}
    _remember(rem, written, backup, failed=[f for f, _e in failed])
    _log("info", "Update eingespielt: %s (%d Dateien)", short_sha(rem.get("sha")), len(written))
    return {"ok": not failed, "backup": backup, "written": len(written),
            "failed": [{"file": f, "error": e} for f, e in failed],
            "restart_needed": bool(written),
            "summary": f"{len(written)} Datei(en) eingespielt"
                       + (f", {len(failed)} fehlgeschlagen" if failed else "")
                       + f" — Backup {backup}. Neustart noetig."}


def run_update(dry_run: bool = False, progress=None, trotzdem: str = "") -> dict:
    """Ein kompletter Durchlauf. Blockiert — der Aufrufer entscheidet ueber
       den Thread. `progress(phase, prozent, text)` optional.

    `trotzdem` ist der SHA eines Stands, der eingespielt wird, obwohl der
    Probestart oder die CI dagegen spricht. Ohne diesen Ausweg koennte ein
    Fehler in der Probe selbst nie mehr per Update behoben werden. Ein SHA und
    kein Ja/Nein: bestaetigt ist der Stand, dessen Befund der Betreiber gesehen
    hat, nicht einer, der inzwischen nachkam."""
    def note(phase, pct, text=""):
        if progress:
            try:
                progress(phase, pct, text)
            except Exception:
                pass

    if not dry_run and not _CFG.enabled:
        return {"ok": False, "error": "Update-Schreiben ist abgeschaltet "
                                      "(UPDATE_ENABLED=0)."}
    started = time.time()
    try:
        rem, zf, raw = _holen(note)
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    plan = build_plan(_entries_with_hash(zf, raw), _local_hash_fn())

    result = {"ok": True, "dry_run": bool(dry_run), "remote": rem,
              "remote_short": short_sha(rem.get("sha")),
              "plan": plan.as_dict(), "backup": None, "written": 0,
              "restart_needed": False, "restart_cmd": _CFG.restart_cmd,
              "probe": None, "ci": None, "sperre": None, "duration_s": 0.0}

    def fertig():
        result["duration_s"] = round(time.time() - started, 1)
        note("done", 100, result.get("summary") or result.get("error") or "")
        return result

    def rechte():
        try:
            result["rechte"] = rechte_angleichen(raw)
        except OSError as e:
            _log("warning", "Update: Ausfuehrungsrechte nicht angeglichen: %s", e)

    if not plan.touched():
        if not dry_run:
            rechte()
            _remember(rem, [], None)
        result["summary"] = "Alles aktuell — keine Datei zu ersetzen."
        if result.get("rechte"):
            result["summary"] += " Ausfuehrungsrecht gesetzt: %s." % ", ".join(result["rechte"])
        return fertig()

    note("probe", 56, _t("Probestart des neuen Stands …"))
    result["ci"] = ci_lage(rem.get("sha") or "")
    result["probe"] = _probe(zf, raw, plan)
    result["sperre"] = sperre = _sperre(result["ci"], result["probe"])

    if dry_run:
        result["summary"] = (f"Trockenlauf: {len(plan.new)} neu, "
                             f"{len(plan.changed)} geaendert — nichts geschrieben.")
        return fertig()

    if sperre and trotzdem != rem.get("sha"):
        _log("warning", "Update auf %s nicht eingespielt: %s %s",
             short_sha(rem.get("sha")), sperre["text"], sperre["detail"])
        result.update(ok=False, error=sperre["text"], unveraendert=True)
        return fertig()

    result.update(_einspielen(zf, raw, plan, rem, note))
    if result["written"]:
        rechte()
    return fertig()


def _gemischt(backup, dateien, ziel=""):
    """Festhalten: der Bestand ist ab jetzt weder der alte noch der neue."""
    alt = local_state()
    _write_state({**alt, "sha": alt.get("sha") or "", "teilweise": True, "ziel_sha": ziel,
                  "fehlgeschlagen": list(dateien)[:200], "backup": backup})


def _remember(rem: dict, written, backup, failed=()):
    """Den eingespielten Stand merken.

    v5.11.4 (UPD-1): bei Fehlschlaegen NICHT den neuen SHA. Bis dahin stand
    er auch nach ENOSPC mitten im Lauf in .nc_update.json — check() sagte
    „Alles aktuell.", das Deck „entspricht dem Repo", /healthz den neuen
    Commit, und ein zweiter Versuch fand nichts mehr zu tun, obwohl die
    Haelfte fehlte. Jetzt: alter Stand, `teilweise` und die Liste."""
    d = {"sha": rem.get("sha") or "", "date": rem.get("date") or "",
         "message": rem.get("message") or "",
         "applied_at": time.time(), "files": list(written)[:500],
         "file_count": len(written), "backup": backup,
         "repo": _CFG.repo, "branch": _CFG.branch}
    if not written and not failed:
        # Ein Lauf ohne Aenderung legt kein Backup an. Wann zuletzt wirklich
        # eingespielt wurde und wohin es zurueckgeht, bleibt das Bisherige.
        d.update({k: v for k, v in local_state().items()
                  if k in ("applied_at", "files", "file_count", "backup")})
    if failed:
        alt = local_state()
        d.update(sha=alt.get("sha") or "", date=alt.get("date") or "",
                 message=alt.get("message") or "", teilweise=True,
                 ziel_sha=rem.get("sha") or "", fehlgeschlagen=list(failed)[:200])
    try:
        _write_state(d)
    except Exception as e:
        _log("warning", "Update-Stand nicht gespeichert: %s", e)


def rollback(name: str) -> dict:
    """Ein Backup zurueckspielen. Nur Dateien aus genau diesem ZIP.

    v4.2-W152: nie neben einem laufenden Update. Beide schreiben Datei fuer
    Datei in denselben Baum; nebeneinander entsteht ein Stand, der weder der
    alte noch der neue ist — und das Backup des Updates enthielte schon
    halb zurueckgespielte Dateien. Der Job-Merker gilt fuer beide."""
    if not _CFG.enabled:
        return {"ok": False, "error": "Update-Schreiben ist abgeschaltet."}
    with _JOB_LOCK:
        if _JOB["running"]:
            _log("warning", "Rollback %s abgelehnt: es laeuft gerade ein Update", name)
            return {"ok": False, "error": "Es laeuft gerade ein Update — erst danach "
                                          "zurueckspielen."}
        vorher = dict(_JOB)
        _JOB.update(running=True, phase="rollback", text="Backup wird zurueckgespielt …")
    try:
        res = _zurueckspielen(name)
        if res["ok"]:
            # Sonst zeigte das Deck beim naechsten Laden „eingespielt" fuer das
            # Update, das eben zurueckgenommen wurde.
            vorher.update(result=None, finished=0.0)
        return res
    finally:
        with _JOB_LOCK:
            # Das Ergebnis des letzten Laufs bleibt fuer das Deck lesbar.
            _JOB.update(vorher)


def _zurueckspielen(name: str) -> dict:
    """Der eigentliche Rueckspiel-Lauf — nur ueber rollback() aufrufen."""
    # v4.2-W2: derselbe Riegel wie ueberall. Die Praefix-/Suffix-Pruefung
    # bleibt — sie sagt "nur ein Backup, kein beliebiges ZIP" und ist damit
    # eine fachliche Regel, keine Pfad-Pruefung. Die Pfad-Pruefung macht
    # sicher_join, und zwar mit realpath: ein Symlink im Backup-Ordner
    # ueberlebt jede reine Namenspruefung.
    safe = _nc_sicherpfad.sicherer_name(name or "", vorgabe="")
    if not (safe.startswith("nc_update_") and safe.endswith(".zip")):
        return {"ok": False, "error": "Unbekanntes Backup."}
    # v5.11.4: der Pfad entsteht aus dem VERZEICHNIS, nicht aus der Anfrage —
    # der Name aus /api/update/rollback waehlt nur per Zeichenketten-Vergleich
    # einen vorhandenen Eintrag aus. Die Pruefung oben war dicht, aber CodeQL
    # sieht sie nicht (py/path-injection auf isfile/ZipFile, PR #232); dieselbe
    # Antwort wie beim Ordner-Scan in W98: den Pfad gar nicht erst aus
    # Fremdeingabe bauen. sicher_join bleibt fuer den Symlink-Fall.
    verz = os.path.join(_root(), BACKUP_DIR)
    try:
        vorhanden = os.listdir(verz)
    except OSError as e:
        _log("error", "Rollback %s: Backup-Verzeichnis %s nicht lesbar (%s)", safe, verz, e)
        return {"ok": False, "error": f"Backup {safe} nicht gefunden."}
    eintrag = next((e for e in vorhanden if e == safe), None)
    if eintrag is None:
        return {"ok": False, "error": f"Backup {safe} nicht gefunden."}
    try:
        path = _nc_sicherpfad.sicher_join(verz, eintrag)
    except ValueError:
        return {"ok": False, "error": "Unbekanntes Backup."}
    if not os.path.isfile(path):
        return {"ok": False, "error": f"Backup {safe} nicht gefunden."}
    if safe != rueckweg():
        _log("warning", "Rollback %s abgelehnt: vom laufenden Stand fuehrt %s zurueck",
             safe, rueckweg() or "kein Backup")
        return {"ok": False, "error": NICHT_DRAN}
    restored, failed, entfernt = [], [], []
    manifest = {}
    try:
        with zipfile.ZipFile(path) as z:
            try:
                manifest = json.loads(z.read("_manifest.json"))
            except (KeyError, ValueError) as e:
                _log("warning", "Rollback %s: kein lesbares Manifest (%s) — neu "
                     "angelegte Dateien und der Vorstand bleiben unberuehrt.", safe, e)
            dateien = []
            for info in z.infolist():
                rel = normalize(info.filename)
                if info.is_dir() or rel == "_manifest.json" or not rel or is_protected(rel):
                    continue
                dateien.append((rel, functools.partial(z.read, info),
                                ausfuehrbar_im_archiv(info)))
            restored, fehl = _alle_schreiben(
                dateien, lambda: _gemischt(safe, [rel for rel, _l, _a in dateien]))
            failed = [rel for rel, _grund in fehl]
    except NichtBereit as e:
        _log("error", "Rollback %s abgebrochen, der Stand ist unveraendert: %s", safe, e)
        return {"ok": False, "error": str(e), "unveraendert": True}
    except Exception as e:
        return {"ok": False, "error": f"Backup unlesbar: {e}"}
    # v5.11.4 (UPD-2): was das Update NEU angelegt hat, gab es vorher nicht —
    # also gehoert es nach dem Rollback auch nicht mehr da. Nur genau diese
    # Liste aus dem Manifest, nie „alles, was nicht im Backup steht".
    for rel in (manifest.get("neu") or []) if isinstance(manifest, dict) else []:
        rel = normalize(rel)
        if not rel or is_protected(rel):
            continue
        try:
            p = _abs(rel)
            if os.path.isfile(p):
                os.remove(p)
                entfernt.append(rel)
        except (OSError, ValueError) as e:
            _log("error", "Rollback: %s nicht entfernt: %s", rel, e)
            failed.append(rel)
    _vorstand_zuruecklegen(manifest, safe, failed)
    return {"ok": not failed, "restored": len(restored), "failed": failed,
            "removed": entfernt, "backup": safe,
            "restart_needed": bool(restored or entfernt),
            "restart_cmd": _CFG.restart_cmd,
            "summary": f"{len(restored)} Datei(en) zurueckgespielt"
                       + (f", {len(entfernt)} neu angelegte entfernt" if entfernt else "")
                       + " — Neustart noetig."}


def _vorstand_zuruecklegen(manifest, backup, failed):
    """.nc_update.json auf den Stand VOR dem Update (v5.11.4, UPD-2).

    Ohne das meldete der Bestand nach dem Rollback weiter den neuen Commit:
    check() „Alles aktuell.", und der naechste Update-Lauf haette nichts
    zurueckgeholt. Ein Backup von vor dieser Fassung kennt den Vorstand
    nicht — dann ist der Stand ehrlich unbekannt, nicht der neue."""
    try:
        if isinstance(manifest, dict) and "vorstand" in manifest:
            vor = manifest.get("vorstand")
            d = dict(vor) if isinstance(vor, dict) else {}
        else:
            d = {"sha": ""}
        if failed:
            # Rollback halb: wieder gemischt, und das soll man sehen (UPD-1).
            # Der naechste Versuch gilt demselben Backup, nicht dem davor.
            d.update(teilweise=True, fehlgeschlagen=list(failed)[:200], backup=backup)
        if not d:
            # Vorher gab es keinen Update-Stand: Datei weg, dann gilt wieder
            # git bzw. AUSLIEFERUNG.json — wie vor dem Update.
            if os.path.isfile(_state_path()):
                os.remove(_state_path())
            return
        d["zurueckgespielt"] = backup
        _write_state(d)
    except (OSError, TypeError, ValueError) as e:
        _log("error", "Rollback %s: Update-Stand nicht zurueckgesetzt (%s) — "
             ".nc_update.json nennt weiter den Stand von NACH dem Update.", backup, e)


# ───────────────────────────────────────────────────────────────────────
# Hintergrundlauf + Fortschritt
# ───────────────────────────────────────────────────────────────────────
# Der Download dauert je nach Leitung zehn Sekunden bis eine Minute. Liefe das
# im Flask-Request, wuerde der Browser in einen Timeout laufen und der Operator
# wuesste nicht, ob das Update noch laeuft. Darum: Thread + Statusabfrage.

_JOB_LOCK = threading.Lock()
_JOB = {"running": False, "phase": "idle", "percent": 0, "text": "",
        "started": 0.0, "finished": 0.0, "result": None, "dry_run": False}


def job_state() -> dict:
    with _JOB_LOCK:
        return dict(_JOB)


def _set(**kw):
    with _JOB_LOCK:
        _JOB.update(kw)


def start_update(dry_run: bool = False, trotzdem: str = "") -> dict:
    """Startet den Lauf im Hintergrund. Zweiter Start waehrend eines Laufs
       wird abgelehnt — zwei Updates gleichzeitig schreiben sich gegenseitig
       kaputt."""
    with _JOB_LOCK:
        if _JOB["running"]:
            return {"ok": False, "error": "Es laeuft bereits ein Update.",
                    "state": dict(_JOB)}
        _JOB.update(running=True, phase="start", percent=0, text="",
                    started=time.time(), finished=0.0, result=None,
                    dry_run=bool(dry_run))

    def worker():
        # v5.28: `running=False` steht im finally. Bis dahin starb der Fehlerpfad
        # selbst: `_log` kannte kein exc_info, der TypeError beendete den Thread
        # im except-Block, und running blieb True — nach EINEM gescheiterten
        # Lauf (Netz weg, Platte voll) hiess jeder weitere Klick bis zum
        # Neustart „Es laeuft bereits ein Update.", ohne eine Logzeile.
        res = {"ok": False, "error": "Abbruch ohne Ergebnis"}
        try:
            res = run_update(dry_run=dry_run, trotzdem=trotzdem,
                             progress=lambda p, pct, t="": _set(
                                 phase=p, percent=int(max(0, min(100, pct))), text=t))
        except Exception as e:
            res = {"ok": False, "error": f"Abbruch: {e}"}
            _log("error", "Update-Lauf abgebrochen: %s", e, exc_info=True)
        finally:
            _set(running=False, phase="done", percent=100,
                 finished=time.time(), result=res,
                 text=(res.get("summary") or res.get("error") or ""))

    threading.Thread(target=worker, name="nc-updater", daemon=True).start()
    return {"ok": True, "started": True, "dry_run": bool(dry_run)}
