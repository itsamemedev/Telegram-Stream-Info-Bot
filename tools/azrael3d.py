#!/usr/bin/env python3
"""tools/azrael3d.py — AZRAEL als 3D-Figur: Modell bauen, als VRM 1.0 schreiben,
AUS DER DATEI rendern und die Schleifen fuer den Avatar-Feeder packen.

v5.18. Der Betreiber hatte keine VRM-Datei — also entsteht die Figur hier aus
Code: Kopf mit Steinrissen und Glutaugen, Kapuze, Stachelruestung, Klinge in
der linken Faust (im Bild rechts, wie die 2D-Vorlage). Keine geladene Vorlage,
kein Fremdmodell, kein Fremdpaket ausser numpy und Pillow, und beide nur hier
im Werkzeug — der Bot liest nur fertige Dateien (Begruendung wie in
tools/azrael_frames.py: ein Avatar, der sich zur Laufzeit zeichnet, zoege ein
Bildpaket in den Serverbestand).

WARUM VRM UND NICHT EINFACH BILDER:
Die Datei ist die Figur. Wer AZRAEL in VSeeFace, Warudo oder VMagicMirror
laden will, nimmt assets/azrael3d/azrael.vrm — Skelett in T-Pose, fuenfzehn
Pflichtknochen, die fuenf Mundbilder aa/ih/ou/ee/oh und der Lidschlag als
Morph-Ziele. Die Schleifen hier sind nur EINE Verwendung davon.

WARUM AUS DER DATEI GERENDERT:
rendern() bekommt kein Python-Objekt des Bauers, sondern liest azrael.vrm mit
tools/vrm.py: Knoten, Skin, Gelenkmatrizen, Morph-Ziele, Ausdruecke,
Texturen. Haette der Schreiber einen Fehler, stuende er in jedem Sendebild —
die Schleifen sind damit der Rundweg-Beweis, dass die Datei traegt.

WARUM DIESELBEN DATEINAMEN WIE IN 2D:
ruhe/sprich/afk.webm, alpha.png, mund.png/mund.json — der Feeder in bot.py
kennt nur diese Namen (nc.avatarloop.ZUSTAENDE). AVATAR_FIGUR=3d schaltet nur
den Ordner um (nc/avatarfigur.py). Gleiche Groesse (350x360), gleicher Takt
(10 fps), gleiche Bildzahl je Schleife — sonst passte das Mundblatt nicht.

Aufruf:  python3 tools/azrael3d.py              Modell + Schleifen + Mundblatt
         python3 tools/azrael3d.py --nur-vrm    nur azrael.vrm neu schreiben
         python3 tools/azrael3d.py --vorschau datei.png   ein Standbild (ruhe, t=0)
"""

import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nc.avatarloop import AFK, RUHE, SPRICH, ZUSTAENDE, blinzeln     # noqa: E402
from nc.mundpegel import STUFEN as MUND_STUFEN                       # noqa: E402
from tools import vrm as V                                           # noqa: E402

# numpy und Pillow erst in den rechnenden Funktionen: pose() und die
# Konstanten sollen in der CI pruefbar sein, und dort steht keines von beiden
# zur Verfuegung (Begruendung wie _pil() in tools/azrael_frames.py).
np = None
Image = ImageFilter = None


def _np():
    global np, Image, ImageFilter
    if np is None:
        try:
            import numpy as _n
            from PIL import Image as _I, ImageFilter as _F
        except ImportError as e:
            raise SystemExit("numpy und Pillow noetig: python -m pip install numpy Pillow "
                             "(nur hier, nicht auf dem Server)") from e
        np, Image, ImageFilter = _n, _I, _F


ZIEL = os.path.join("assets", "azrael3d")
VRM_DATEI = "azrael.vrm"
# Fassung der FIGUR, nicht des Bots: sonst aenderte jede Release die Datei,
# ohne dass sich an AZRAEL etwas geaendert haette.
MODELL_FASSUNG = "1.0"
STANDBILD = "standbild.png"
BREITE, HOEHE = 350, 360        # wie die 2D-Schleifen (tools/azrael_frames.py)
UEBERABTASTUNG = 2              # intern doppelt, dann gemittelt: glatte Kanten
FPS = 10
RUHE_S, SPRECH_S, AFK_S = 3.0, 1.6, 6.0
_LAENGE = {RUHE: RUHE_S, SPRICH: SPRECH_S, AFK: AFK_S}
SCHLEIFEN = tuple((z, _LAENGE[z]) for z in ZUSTAENDE)
SILBE_S = 0.4                   # eine Silbe der Sprechschleife (teilt 1.6)
SILBEN = ("aa", "oh", "ee", "aa")   # Vokalfolge einer Sprechschleife

# --- Skelett in T-Pose (Meter, Y oben, Gesicht nach +Z, linke Seite +X) -----
# VRM 1.0 verlangt T-Pose als Ruhelage. Die Haltung im Sendebild (Arm gesenkt,
# Faust vor der Brust, Klinge hoch) entsteht erst im Renderer aus pose().
KNOCHEN = (
    # name, Eltern, Weltposition
    ("hips", None, (0.0, 0.95, 0.0)),
    ("spine", "hips", (0.0, 1.08, 0.0)),
    ("chest", "spine", (0.0, 1.25, 0.0)),
    ("neck", "chest", (0.0, 1.48, -0.005)),
    ("head", "neck", (0.0, 1.56, 0.0)),
    ("leftUpperArm", "chest", (0.19, 1.42, 0.0)),
    ("leftLowerArm", "leftUpperArm", (0.46, 1.42, 0.0)),
    ("leftHand", "leftLowerArm", (0.71, 1.42, 0.0)),
    ("rightUpperArm", "chest", (-0.19, 1.42, 0.0)),
    ("rightLowerArm", "rightUpperArm", (-0.46, 1.42, 0.0)),
    ("rightHand", "rightLowerArm", (-0.71, 1.42, 0.0)),
    ("leftUpperLeg", "hips", (0.10, 0.90, 0.0)),
    ("leftLowerLeg", "leftUpperLeg", (0.10, 0.50, 0.0)),
    ("leftFoot", "leftLowerLeg", (0.10, 0.08, 0.0)),
    ("rightUpperLeg", "hips", (-0.10, 0.90, 0.0)),
    ("rightLowerLeg", "rightUpperLeg", (-0.10, 0.50, 0.0)),
    ("rightFoot", "rightLowerLeg", (-0.10, 0.08, 0.0)),
)
KNOCHEN_NAMEN = tuple(k[0] for k in KNOCHEN)

KOPF_MITTE = (0.0, 1.655, 0.015)
KOPF_R = (0.090, 0.125, 0.102)
MUND_FY = -0.48                 # Mundlinie in Einheitskugel-Hoehe des Kopfes
KIEFER_GRAD = 17.0              # weiteste Oeffnung (Ausdruck aa = 1)

# Kamera: Brustbild, leicht von unten — die Figur soll ueberragen.
KAMERA = (0.0, 1.54, 2.05)
BLICKPUNKT = (0.0, 1.60, 0.0)
SICHTWINKEL = 17.5              # Grad, senkrecht
# Hauptlicht oben links vorn: die Krempe schattet die Augen, die Glut traegt.
HAUPTLICHT = (-0.40, 0.80, 0.85)
SCHATTEN_AUFLOESUNG = 900
# Zwei rote Randlichter von hinten — sie zeichnen die Silhouette wie in 2D.
RANDLICHT_L = (-0.95, 0.30, -0.45)
RANDLICHT_R = (0.95, 0.30, -0.45)

# Mundstufe s (1..STUFEN) -> Gewicht von aa. Stufe STUFEN oeffnet fast ganz;
# ganz offen bleibt der Sprechschleife vorbehalten.
def mund_gewicht(stufe):
    return 0.85 * stufe / MUND_STUFEN


# ---------------------------------------------------------------------------
# Bewegung — rein, ohne numpy, in der CI pruefbar
# ---------------------------------------------------------------------------

def pose(t, zust):
    """Alle Bewegungsgroessen fuer den Zeitpunkt t. -> dict

    Dieselbe Regel wie bewegung() in tools/azrael_frames.py: JEDE Periode
    teilt ihre Schleifenlaenge ganzzahlig, sonst zuckt die Figur an der Naht.
    Unterschiedlich wirken die Glieder ueber PHASEN, nicht ueber krumme
    Perioden.

    Winkel in Grad. kopf = (nicken, drehen, neigen): nicken positiv senkt das
    Kinn. arm/unterarm/klinge sind Abweichungen von der Grundhaltung im
    Renderer. ausdruck traegt VRM-Ausdrucksgewichte 0..1 — dieselben Namen,
    die in der Datei stehen.
    """
    def w(amplitude, periode, phase=0.0):
        return amplitude * math.sin(2 * math.pi * t / periode + phase)

    if zust == AFK:
        # Haltung, kein langsameres Zappeln (Lehre aus W62): Kinn auf der
        # Brust, Klinge gesenkt, Glut halb aus. Halb geschlossene Lider mit
        # einem Lidschlag alle drei Sekunden.
        lid = 0.45 + 0.55 * blinzeln(t, AFK_S / 2, staerke=1.0)
        return {
            "kopf": (13.0 + w(1.6, AFK_S / 2, 1.9), w(2.2, AFK_S), w(0.8, AFK_S, 0.6)),
            "atmen": w(0.010, AFK_S / 2, 0.3),
            "arm": w(0.8, AFK_S, 2.6),
            "unterarm": -9.0 + w(1.2, AFK_S, 0.7),
            "klinge": -7.0 + w(1.5, AFK_S, 1.4),
            "glut": 0.42 + w(0.08, AFK_S / 2),
            "aura": 0.40 + w(0.08, AFK_S),
            "ausdruck": {"blink": lid},
        }
    if zust == SPRICH:
        # Vier Silben je Schleife, jede mit eigenem Vokal. Die Huellkurve ist
        # an jeder Silbengrenze null — der Wechsel des Vokals ist dort
        # unsichtbar, und die Schleife schliesst bei 1.6 s auf geschlossenem
        # Mund wie sie begann.
        k = int(math.floor(t / SILBE_S + 1e-9)) % len(SILBEN)
        auf = 0.5 - 0.5 * math.cos(2 * math.pi * t / SILBE_S)
        return {
            "kopf": (2.0 + w(2.6, 0.8, 0.5), w(4.0, 1.6), w(1.5, 1.6, 2.2)),
            "atmen": w(0.008, 0.8, 0.9),
            "arm": w(2.0, 0.8, 1.1),
            "unterarm": w(2.4, 1.6, 2.0),
            "klinge": w(3.0, 0.8, 0.7),
            "glut": 1.35 + w(0.35, 0.8),
            "aura": 0.95 + w(0.25, 1.6),
            "ausdruck": {SILBEN[k]: 0.92 * auf},
        }
    # Ruhe: ein Lidschlag je Schleife, in der Mitte (blinzeln() ist bei t=0
    # offen, die Schleife beginnt also nie mit geschlossenem Auge).
    return {
        "kopf": (2.0 + w(1.3, RUHE_S / 2, 1.9), w(2.6, RUHE_S), w(1.0, RUHE_S, 0.8)),
        "atmen": w(0.012, RUHE_S / 2, 0.3),
        "arm": w(1.0, RUHE_S, 2.6),
        "unterarm": w(1.5, RUHE_S, 4.2),
        "klinge": w(2.2, RUHE_S / 2, 0.7),
        "glut": 1.0 + w(0.22, RUHE_S / 2),
        "aura": 0.70 + w(0.18, RUHE_S),
        "ausdruck": {"blink": blinzeln(t, RUHE_S, staerke=1.0)},
    }


# ---------------------------------------------------------------------------
# Kleine Rechenhelfer (numpy)
# ---------------------------------------------------------------------------

def _glatt(a, b, x):
    """smoothstep von a nach b (a > b erlaubt: fallend)."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _gauss(dx, dy, sx, sy):
    return np.exp(-(dx / sx) ** 2 - (dy / sy) ** 2)


class Teil:
    """Ein Primitive: Ecken, Dreiecke, UV, Gewichte, Morph-Ziele, Material."""

    def __init__(self, name, pos, dreiecke, uv, material, knochen,
                 gewichte=None, glatt=True, mitte=None):
        self.name, self.material = name, material
        self.pos = np.asarray(pos, dtype=np.float64)
        self.tri = np.asarray(dreiecke, dtype=np.int64)
        self.uv = np.asarray(uv, dtype=np.float64)
        n = len(self.pos)
        # Gewichte: entweder ein Knochen fuer alles, oder (n,4) Indizes/Gewichte
        if gewichte is None:
            self.gelenke = np.zeros((n, 4), dtype=np.int64)
            self.gelenke[:, 0] = KNOCHEN_NAMEN.index(knochen)
            self.gewichte = np.zeros((n, 4))
            self.gewichte[:, 0] = 1.0
        else:
            self.gelenke, self.gewichte = gewichte
        self.ziele = {}
        self._ausrichten(mitte)
        self.nrm = self._normalen() if glatt else self._flach()

    def _ausrichten(self, mitte):
        """Dreiecke so drehen, dass ihre Normale nach aussen zeigt. Der
        Renderer dunkelt Innenseiten ab — eine verdrehte Wicklung liesse die
        Figur von innen beleuchtet aussehen."""
        if mitte is None:
            mitte = self.pos.mean(axis=0)
        a, b, c = (self.pos[self.tri[:, i]] for i in range(3))
        fn = np.cross(b - a, c - a)
        aussen = (a + b + c) / 3.0 - np.asarray(mitte)
        if (np.einsum("ij,ij->i", fn, aussen)).sum() < 0:
            self.tri = self.tri[:, [0, 2, 1]]

    def _normalen(self):
        """Flaechengewichtete Eckennormalen, verschweisst ueber gleiche Lage —
        Naht der UV-Kugel und der Mundspalt bekommen so keine Kante."""
        schluessel = np.round(self.pos * 1e5).astype(np.int64)
        _u, inv = np.unique(schluessel, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        a, b, c = (self.pos[self.tri[:, i]] for i in range(3))
        fn = np.cross(b - a, c - a)
        summe = np.zeros((len(_u), 3))
        for i in range(3):
            np.add.at(summe, inv[self.tri[:, i]], fn)
        n = summe[inv]
        lang = np.linalg.norm(n, axis=1, keepdims=True)
        return n / np.maximum(lang, 1e-12)

    def _flach(self):
        """Jede Ecke gehoert genau einem Dreieck — harte Kanten (Klinge)."""
        a, b, c = (self.pos[self.tri[:, i]] for i in range(3))
        fn = np.cross(b - a, c - a)
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        n = np.zeros_like(self.pos)
        for i in range(3):
            n[self.tri[:, i]] = fn
        return n


def _gitter(nu, nv):
    """Dreiecke eines (nv+1) x (nu+1)-Gitters, zeilenweise."""
    i = np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None, :]
    a, b, c, d = i, i + 1, i + nu + 1, i + nu + 2
    return np.concatenate([np.stack([a, c, b], -1).reshape(-1, 3),
                           np.stack([b, c, d], -1).reshape(-1, 3)])


def _gewichte_nach(werte, stufen):
    """Weiche Uebergaenge zwischen Knochen nach einer Koordinate.
    stufen = [(wert, knochen), ...] aufsteigend. -> (gelenke, gewichte)"""
    n = len(werte)
    gel = np.zeros((n, 4), dtype=np.int64)
    gew = np.zeros((n, 4))
    xs = np.array([s[0] for s in stufen])
    idx = np.clip(np.searchsorted(xs, werte) - 1, 0, len(stufen) - 2)
    t = np.clip((werte - xs[idx]) / (xs[idx + 1] - xs[idx]), 0.0, 1.0)
    t = t * t * (3 - 2 * t)
    namen = np.array([KNOCHEN_NAMEN.index(s[1]) for s in stufen])
    gel[:, 0], gel[:, 1] = namen[idx], namen[idx + 1]
    gew[:, 0], gew[:, 1] = 1.0 - t, t
    # Gleiches Gelenk zweimal zusammenlegen (sauberer fuer Fremdprogramme)
    gleich = gel[:, 0] == gel[:, 1]
    gew[gleich, 0] = 1.0
    gew[gleich, 1] = 0.0
    gel[gleich, 1] = 0
    return gel, gew


def _ellipsoid(mitte, r, nu=24, nv=16, theta_max=math.pi):
    th = np.linspace(0, theta_max, nv + 1)[:, None]
    ph = np.linspace(-math.pi, math.pi, nu + 1)[None, :]
    s = np.stack([np.sin(th) * np.sin(ph), np.cos(th) * np.ones_like(ph),
                  np.sin(th) * np.cos(ph)], -1).reshape(-1, 3)
    uv = np.stack([np.broadcast_to((ph + math.pi) / (2 * math.pi), (nv + 1, nu + 1)),
                   np.broadcast_to(th / math.pi, (nv + 1, nu + 1))], -1).reshape(-1, 2)
    return np.asarray(mitte) + s * np.asarray(r), _gitter(nu, nv), uv


def _drehz(p, mitte, grad):
    a = math.radians(grad)
    c, s = math.cos(a), math.sin(a)
    q = p - mitte
    return np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c, q[:, 2]], -1) + mitte


def _kegel(basis, richtung, laenge, radius, n=8):
    """Stachel: Kegel von basis entlang richtung. -> pos, tri, uv"""
    d = np.asarray(richtung, float)
    d /= np.linalg.norm(d)
    hilf = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    e1 = np.cross(d, hilf)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d, e1)
    w = np.linspace(0, 2 * math.pi, n + 1)
    ring = (np.asarray(basis) + radius * (np.cos(w)[:, None] * e1 + np.sin(w)[:, None] * e2))
    spitze = np.asarray(basis) + d * laenge
    # Zeilen: Ring, halber Ring bei 55 % der Laenge, Spitze
    halb = np.asarray(basis) + d * laenge * 0.55 + 0.45 * radius * (
        np.cos(w)[:, None] * e1 + np.sin(w)[:, None] * e2)
    pos = np.concatenate([ring, halb, np.repeat(spitze[None], n + 1, 0)])
    uv = np.zeros((len(pos), 2)) + 0.5
    return pos, _gitter(n, 2), uv


# ---------------------------------------------------------------------------
# Texturen (prozedural)
# ---------------------------------------------------------------------------

def _wert_rauschen(h, w, zellen_x, zellen_y, rng, ringsum=True):
    g = rng.random((zellen_y + 1, zellen_x + 1))
    if ringsum:
        g[:, -1] = g[:, 0]
    y = np.linspace(0, zellen_y, h, endpoint=False)
    x = np.linspace(0, zellen_x, w, endpoint=False)
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    ty, tx = (y - y0)[:, None], (x - x0)[None, :]
    ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
    a = g[y0][:, x0]
    b = g[y0][:, x0 + 1]
    c = g[y0 + 1][:, x0]
    d = g[y0 + 1][:, x0 + 1]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def _fbm(h, w, rng, oktaven=5, start=4):
    s, amp, summe = np.zeros((h, w)), 1.0, 0.0
    for o in range(oktaven):
        z = start * 2 ** o
        s += amp * _wert_rauschen(h, w, z * 2, z, rng)
        summe += amp
        amp *= 0.5
    return s / summe


def _risse(punkte, keime, breite):
    """Voronoi-Kanten auf der Kugel: Abstand F2-F1, klein = Riss."""
    aus = np.empty(len(punkte))
    for i in range(0, len(punkte), 16384):
        d = punkte[i:i + 16384] @ keime.T
        d.partition(-2, axis=1)
        f1 = np.sqrt(np.maximum(2 - 2 * d[:, -1], 0))
        f2 = np.sqrt(np.maximum(2 - 2 * d[:, -2], 0))
        aus[i:i + 16384] = f2 - f1
    return np.exp(-(aus / breite) ** 2)


def _kugel_keime(n, rng):
    k = rng.normal(size=(n, 3))
    return k / np.linalg.norm(k, axis=1, keepdims=True)


def textur_stein(rng, h=256, w=512):
    """Gesicht: grauer Stein, ein dichtes Netz feiner Risse, in den tiefsten
    glimmt es rot. UV wie der Kopf: u = Laenge (Gesicht bei 0.5), v = Breite."""
    v, u = np.meshgrid((np.arange(h) + 0.5) / h, (np.arange(w) + 0.5) / w, indexing="ij")
    th, ph = v * math.pi, u * 2 * math.pi - math.pi
    p = np.stack([np.sin(th) * np.sin(ph), np.cos(th), np.sin(th) * np.cos(ph)], -1).reshape(-1, 3)
    gross = _risse(p, _kugel_keime(140, rng), 0.012).reshape(h, w)
    fein = _risse(p, _kugel_keime(700, rng), 0.006).reshape(h, w)
    stein = _fbm(h, w, rng)
    hell = 0.20 + 0.13 * stein - 0.15 * gross - 0.08 * fein
    farbe = np.stack([hell * 1.0, hell * 0.98, hell * 0.97], -1)
    glut = np.clip(gross * 1.3 - 0.75, 0, 1) * (0.3 + 0.7 * stein)
    leucht = np.stack([glut, glut * 0.08, glut * 0.025], -1) * 0.35
    return np.clip(farbe, 0, 1), np.clip(leucht, 0, 1)


def textur_ruestung(rng, h=512, w=512):
    """Schwarzer Stahl in breiten Platten, rote Glut nur in den tiefen Fugen,
    Nieten, Kratzer. u laeuft um den Koerper (Brust bei 0.5), v nach oben."""
    v, u = np.meshgrid((np.arange(h)[::-1] + 0.5) / h, (np.arange(w) + 0.5) / w, indexing="ij")
    rausch = _fbm(h, w, rng, oktaven=4, start=8)
    kratzer = _fbm(h, w, rng, oktaven=3, start=48)
    lage = v * 5.0 + 1.7 * np.abs(u - 0.5)
    f = lage - np.floor(lage)
    fuge = np.exp(-((f - 0.015) / 0.02) ** 2) + np.exp(-((f - 1.015) / 0.02) ** 2)
    kante = np.clip(1 - f / 0.10, 0, 1) ** 2
    niete = np.exp(-(((u * 28) % 1 - 0.5) / 0.10) ** 2 - ((f - 0.09) / 0.025) ** 2)
    ornament = np.exp(-((np.sin(u * 60 + v * 8) * 0.5 + 0.5 - f) / 0.03) ** 2) * (f > 0.25) * (f < 0.85)
    hell = (0.045 + 0.03 * rausch + 0.02 * (kratzer > 0.66) + 0.08 * kante + 0.07 * niete
            + 0.03 * ornament - 0.035 * fuge)
    farbe = np.stack([hell * 1.05, hell * 0.98, hell * 0.97], -1)
    g = np.clip(fuge, 0, 1) * (0.35 + 0.65 * rausch) * 0.28
    leucht = np.stack([g * 0.9, g * 0.05, g * 0.02], -1)
    return np.clip(farbe, 0, 1), np.clip(leucht, 0, 1)


def textur_klinge(h=256, w=64):
    """u quer (0 Grat, 1 Schneide), v entlang. Nur die Schneide glueht."""
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    uu, vv = np.meshgrid(u, v)
    hell = 0.035 + 0.035 * (1 - uu) + 0.01 * np.sin(vv * 90)
    hell -= 0.06 * np.exp(-((uu - 0.35) / 0.04) ** 2)        # Hohlkehle
    farbe = np.stack([hell, hell * 0.97, hell * 0.98], -1)
    g = _glatt(0.82, 1.0, uu) * (0.75 + 0.25 * np.sin(vv * 23) ** 2)
    leucht = np.stack([g, g * 0.09, g * 0.03], -1)
    return np.clip(farbe, 0, 1), np.clip(leucht, 0, 1)


def _als_jpeg(feld, qualitaet=88):
    bild = Image.fromarray((np.clip(feld, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))
    puffer = io.BytesIO()
    bild.save(puffer, format="JPEG", quality=qualitaet, optimize=True)
    return puffer.getvalue()


# ---------------------------------------------------------------------------
# Das Modell
# ---------------------------------------------------------------------------

def _kopf():
    """Kopf als verformte UV-Kugel mit MUNDSPALT: die Zeile der Mundlinie ist
    doppelt angelegt, die untere Kopie gehoert zum Kiefer. Faellt der Kiefer,
    oeffnet sich dazwischen ein Spalt, durch den die Mundhoehle sichtbar wird.
    Ohne Spalt wuerde sich nur die Haut dehnen — ein Mund, der aufgeht, aber
    kein Loch hat."""
    c, r = np.array(KOPF_MITTE), np.array(KOPF_R)
    th_m = math.acos(MUND_FY)
    oben = np.linspace(0, th_m, 46)
    unten = np.linspace(th_m, math.pi, 26)
    th = np.concatenate([oben, unten])               # th_m steht zweimal
    zeile_m = len(oben) - 1                          # obere Kopie
    nu = 104
    ph = np.linspace(-math.pi, math.pi, nu + 1)
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    s = np.stack([np.sin(TH) * np.sin(PH), np.cos(TH), np.sin(TH) * np.cos(PH)], -1)
    fx, fy, fz = s[..., 0], s[..., 1], s[..., 2]
    vorn = np.clip(fz, 0, 1)
    ax = np.abs(fx)
    p = s * r
    unterteil = _glatt(0.05, -0.95, fy)
    p[..., 0] *= 1 - 0.24 * unterteil                # schmaler Kiefer
    p[..., 2] += 0.010 * unterteil * vorn            # Kinn nach vorn
    p[..., 2] -= 0.012 * _glatt(0.2, -0.6, fz) * _glatt(-0.2, -0.9, fy)   # Hinterkopf -> Hals
    d = (-0.030 * _gauss(ax - 0.36, fy - 0.13, 0.17, 0.11)          # Augenhoehlen
         + 0.017 * _gauss(ax - 0.30, fy - 0.31, 0.32, 0.055)        # Brauenwulst
         + 0.008 * _gauss(fx, fy - 0.27, 0.09, 0.06)                # Zornfalte
         - 0.018 * _gauss(ax - 0.60, fy + 0.34, 0.17, 0.20)         # eingefallene Wangen
         + 0.013 * _gauss(ax - 0.56, fy + 0.03, 0.16, 0.08)         # Jochbein
         + 0.008 * _gauss(fx, fy + 0.42, 0.24, 0.035)               # Oberlippe
         + 0.009 * _gauss(fx, fy + 0.55, 0.21, 0.040)               # Unterlippe
         + 0.013 * _gauss(fx, fy + 0.80, 0.17, 0.10)                # Kinn
         + 0.006 * _gauss(ax - 0.10, fy + 0.24, 0.05, 0.04))        # Nasenfluegel
    # Nase: Ruecken von der Stirn bis zur Spitze, danach steil zurueck
    profil = np.interp(-fy, [-0.20, -0.12, 0.05, 0.20, 0.27, 0.33],
                       [0.0, 0.006, 0.014, 0.030, 0.012, 0.0])
    d += profil * _gauss(fx, 0, 0.075 + 0.05 * _glatt(-0.1, 0.25, -fy), 1)
    nrm = s / r
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    p += nrm * (d * vorn)[..., None]
    pos = (p + c).reshape(-1, 3)
    uv = np.stack([(PH + math.pi) / (2 * math.pi), TH / math.pi], -1).reshape(-1, 2)

    # --- Morph-Ziele -----------------------------------------------------
    zeilen = np.arange(len(th))[:, None] * np.ones((1, nu + 1))
    unterhalb = zeilen > zeile_m                      # untere Kopie und tiefer
    lippe = _gauss(fx, fy - MUND_FY, 0.36, 0.11) * vorn
    mundbreite = _glatt(0.20, 0.34, ax)               # 0 im Mund, 1 ausserhalb
    kiefer = _glatt(0.66, 0.12, ax) * _glatt(-0.15, 0.45, fz)
    gew_k = np.where(unterhalb, kiefer,
                     kiefer * mundbreite * _glatt(MUND_FY + 0.30, MUND_FY, fy))
    drehpunkt = c + np.array([0.0, -0.022, -0.030])

    def kiefer_delta(anteil):
        a = math.radians(KIEFER_GRAD * anteil) * gew_k.reshape(-1)
        q = pos - drehpunkt
        y = q[:, 1] * np.cos(a) - q[:, 2] * np.sin(a)
        z = q[:, 1] * np.sin(a) + q[:, 2] * np.cos(a)
        return np.stack([np.zeros_like(y), y - q[:, 1], z - q[:, 2]], -1)

    sx = np.sign(fx).reshape(-1)
    lip = lippe.reshape(-1)

    def breit(m):
        return np.stack([sx * m * lip * _glatt(0.05, 0.30, ax).reshape(-1),
                         np.zeros_like(lip), -0.3 * m * lip], -1)

    def spitz(m, vor):
        return np.stack([-sx * m * lip, np.zeros_like(lip), vor * lip], -1)

    ziele = {
        "aa": kiefer_delta(1.0) + np.stack([np.zeros_like(lip), 0.002 * lip * (~unterhalb).reshape(-1), np.zeros_like(lip)], -1),
        "ih": kiefer_delta(0.30) + breit(0.010),
        "ou": kiefer_delta(0.32) + spitz(0.011, 0.008),
        "ee": kiefer_delta(0.22) + breit(0.016),
        "oh": kiefer_delta(0.68) + spitz(0.007, 0.005),
        "blink": np.zeros_like(pos),
    }
    tri = _gitter(nu, len(th) - 1)
    # Die Zeile zwischen den beiden Kopien der Mundlinie hat Hoehe null —
    # ihre Dreiecke wuerden die Lippen zusammennaehen. Weg damit.
    reihe = tri[:, 0] // (nu + 1)
    tri = tri[reihe != zeile_m]
    teil = Teil("Gesicht", pos, tri, uv, "Stein", "head", mitte=c)
    teil.ziele = ziele
    return teil, gew_k


def _augen():
    c = np.array(KOPF_MITTE)
    teile_pos, teile_tri, teile_uv, ziele = [], [], [], []
    off = 0
    for seite in (1, -1):
        m = c + np.array([seite * 0.034, 0.016, 0.074])
        p, t, uv = _ellipsoid(m, (0.017, 0.0072, 0.010), 20, 12)
        p = _drehz(p, m, seite * 14.0)                    # innen tiefer: boese
        zu = p.copy()
        zu[:, 1] = m[1] + (p[:, 1] - m[1]) * 0.07 - 0.0025
        teile_pos.append(p)
        teile_tri.append(t + off)
        teile_uv.append(uv)
        ziele.append(zu - p)
        off += len(p)
    pos = np.concatenate(teile_pos)
    teil = Teil("Augen", pos, np.concatenate(teile_tri), np.concatenate(teile_uv),
                "Glut", "head", mitte=c + np.array([0, 0.016, 0.074]))
    leer = np.zeros_like(pos)
    teil.ziele = {"aa": leer, "ih": leer, "ou": leer, "ee": leer, "oh": leer,
                  "blink": np.concatenate(ziele)}
    return teil


def _mundhoehle():
    c, r = np.array(KOPF_MITTE), np.array(KOPF_R)
    y = c[1] + MUND_FY * r[1]
    p, t, uv = _ellipsoid((0, y - 0.006, c[2] + 0.052), (0.040, 0.024, 0.032), 20, 12)
    hoehle = Teil("Mundhoehle", p, t, uv, "Schlund", "head")
    # Obere Zahnreihe: ein schmales Band hinter der Oberlippe
    w = np.linspace(-0.75, 0.75, 21)
    rad = 0.068
    hoch = np.array([y - 0.0075, y + 0.002])
    zx = np.sin(w) * rad * 0.62
    zz = c[2] + 0.030 + np.cos(w) * rad * 0.62 * 0.85
    pos = np.stack([np.broadcast_to(zx, (2, 21)), np.broadcast_to(hoch[:, None], (2, 21)),
                    np.broadcast_to(zz, (2, 21))], -1).reshape(-1, 3)
    # Zacken: jede zweite Ecke der Unterkante etwas tiefer
    pos[np.arange(21)[::2], 1] -= 0.0025
    zaehne = Teil("Zaehne", pos, _gitter(20, 1), np.zeros((len(pos), 2)) + 0.5, "Zahn",
                  "head", mitte=(0, y, c[2]))
    for teil in (hoehle, zaehne):
        leer = np.zeros_like(teil.pos)
        teil.ziele = {k: leer for k in V.AUSDRUECKE}
    return hoehle, zaehne


def _kapuze():
    """Ein Tuch, das um den Kopf herum laeuft und vorn ein Gesichtsloch
    laesst. Je Zeile ein eigener Winkelbereich — so bleibt das Gitter
    regelmaessig, und die Oeffnung hat trotzdem einen weichen Rand.

    Der Querschnitt ist nach vorn laenger als nach hinten: so steht die
    Krempe VOR dem Gesicht, und die Kapuze wirft ihren Schatten hinein.
    Eine Kapuze, die nur aussen herumlaeuft, sieht aus wie ein Rahmen."""
    nt, na = 52, 104
    tab = np.array([
        # t     y      rx     rz_v   rz_h   zc      oeffnung
        [0.00, 1.880, 0.030, 0.030, 0.030, -0.040, 0.00],
        [0.08, 1.862, 0.095, 0.105, 0.100, -0.025, 0.00],
        [0.18, 1.808, 0.130, 0.175, 0.140, -0.012, 0.00],
        [0.24, 1.775, 0.138, 0.200, 0.150, -0.008, 0.45],
        [0.30, 1.738, 0.142, 0.212, 0.155, -0.005, 0.62],
        [0.42, 1.672, 0.142, 0.214, 0.158, 0.000, 0.70],
        [0.56, 1.592, 0.138, 0.200, 0.155, -0.004, 0.74],
        [0.66, 1.535, 0.145, 0.162, 0.152, -0.010, 0.78],
        [0.76, 1.475, 0.205, 0.172, 0.172, -0.015, 0.95],
        [0.88, 1.405, 0.285, 0.190, 0.192, -0.020, 1.15],
        [1.00, 1.300, 0.335, 0.200, 0.212, -0.025, 1.30],
    ])
    t = np.linspace(0, 1, nt + 1)[:, None]
    spalte = {n: np.interp(t, tab[:, 0], tab[:, i]) for i, n in
              enumerate(("t", "y", "rx", "rzv", "rzh", "zc", "oe")) if i}
    a = np.linspace(0, 1, na + 1)[None, :]
    oe = spalte["oe"]
    ph = oe + a * (2 * math.pi - 2 * oe)
    cz = np.cos(ph)
    rz = np.where(cz > 0, spalte["rzv"], spalte["rzh"])
    falte = 1 + (0.028 * np.sin(ph * 8 + t * 2.5) + 0.012 * np.sin(ph * 19 + 1.3)) \
        * _glatt(0.55, 1.0, t)
    # Gerollter Saum: die Spalten an der Oeffnung stehen etwas nach aussen.
    saum = 1 + 0.06 * (np.exp(-(a / 0.025) ** 2) + np.exp(-((1 - a) / 0.025) ** 2)) \
        * _glatt(0.20, 0.30, t)
    x = spalte["rx"] * np.sin(ph) * falte * saum
    z = spalte["zc"] + rz * cz * falte * saum
    y = np.broadcast_to(spalte["y"], x.shape) - (0.012 * np.exp(-(a / 0.03) ** 2)
                                                  + 0.012 * np.exp(-((1 - a) / 0.03) ** 2)) \
        * _glatt(0.20, 0.30, t)
    pos = np.stack([x, y, z], -1).reshape(-1, 3)
    uv = np.stack([np.broadcast_to(a, x.shape), np.broadcast_to(t, x.shape)], -1).reshape(-1, 2)
    gew = _gewichte_nach(pos[:, 1], [(1.45, "chest"), (1.52, "neck"), (1.60, "head")])
    return Teil("Kapuze", pos, _gitter(na, nt), uv, "Tuch", None, gewichte=gew,
                mitte=(0, 1.64, -0.01))


def _hals():
    nt, na = 6, 24
    t = np.linspace(0, 1, nt + 1)[:, None]
    ph = np.linspace(-math.pi, math.pi, na + 1)[None, :]
    y = 1.43 + 0.19 * t
    pos = np.stack([0.052 * np.sin(ph) * np.ones_like(t), np.broadcast_to(y, (nt + 1, na + 1)),
                    -0.01 + 0.048 * np.cos(ph) * np.ones_like(t)], -1).reshape(-1, 3)
    uv = np.zeros((len(pos), 2)) + 0.5
    gew = _gewichte_nach(pos[:, 1], [(1.47, "neck"), (1.58, "head")])
    return Teil("Hals", pos, _gitter(na, nt), uv, "Stein", None, gewichte=gew,
                mitte=(0, 1.52, -0.01))


def _rumpf(name, profil, material, stufen, falten=0.0, nu=96, grat=0.0, nv=48):
    """Loft aus Superellipsen-Querschnitten. profil = [(y, halbbreite, tiefe, vorwoelbung)]
    `grat` legt einen Mittelgrat auf die Vorderseite (Brustpanzer)."""
    ys = np.array([q[0] for q in profil])
    y = np.linspace(ys[0], ys[-1], nv + 1)[:, None]
    a = np.interp(y, ys, [q[1] for q in profil])
    b = np.interp(y, ys, [q[2] for q in profil])
    vw = np.interp(y, ys, [q[3] for q in profil])
    ph = np.linspace(-math.pi, math.pi, nu + 1)[None, :]
    e = 2.0 / 2.6
    sx, cz = np.sin(ph), np.cos(ph)
    x = a * np.sign(sx) * np.abs(sx) ** e
    z = b * np.sign(cz) * np.abs(cz) ** e + vw * np.clip(cz, 0, 1) ** 3
    if grat:
        z = z + grat * np.exp(-(x / 0.022) ** 2) * np.clip(cz, 0, 1) * _glatt(ys[0], ys[0] + 0.15, y)
    if falten:
        f = 1 + falten * np.sin(ph * 11 + y * 4) * _glatt(ys[-1], ys[0], y)
        x, z = x * f, z * f
    pos = np.stack([x, np.broadcast_to(y, x.shape), z], -1).reshape(-1, 3)
    uv = np.stack([np.broadcast_to((ph + math.pi) / (2 * math.pi), x.shape),
                   np.broadcast_to((y - ys[0]) / (ys[-1] - ys[0]), x.shape)], -1).reshape(-1, 2)
    gew = _gewichte_nach(pos[:, 1], stufen)
    return Teil(name, pos, _gitter(nu, nv), uv, material, None, gewichte=gew,
                mitte=(0, float(ys.mean()), 0))


def _schulter(seite):
    """Drei gestaffelte Schalen und vier Stacheln je Schulter, am Brustkorb
    befestigt: sie bleiben liegen, wenn der Arm faellt (wie echte Pauldrons)."""
    pos, tri, uv, off = [], [], [], 0
    for m, r, neig in (((0.245, 1.445, 0.0), (0.135, 0.090, 0.135), 16),
                       ((0.290, 1.390, 0.005), (0.115, 0.075, 0.120), 26),
                       ((0.322, 1.338, 0.01), (0.092, 0.062, 0.102), 36)):
        mm = np.array([seite * m[0], m[1], m[2]])
        p, t, u = _ellipsoid(mm, r, 32, 12, theta_max=math.pi * 0.58)
        p = _drehz(p, mm, -seite * neig)
        pos.append(p)
        tri.append(t + off)
        uv.append(u)
        off += len(p)
    for basis, richtung, laenge in (((0.20, 1.52, 0.03), (-0.05, 1, 0.1), 0.13),
                                    ((0.27, 1.51, -0.02), (0.45, 1, -0.15), 0.16),
                                    ((0.33, 1.46, 0.04), (0.9, 0.7, 0.15), 0.12),
                                    ((0.37, 1.37, 0.0), (1, 0.25, 0.0), 0.09)):
        p, t, u = _kegel((seite * basis[0], basis[1], basis[2]),
                         (seite * richtung[0], richtung[1], richtung[2]), laenge, 0.022)
        pos.append(p)
        tri.append(t + off)
        uv.append(u)
        off += len(p)
    return Teil("Schulter_" + ("L" if seite > 0 else "R"), np.concatenate(pos),
                np.concatenate(tri), np.concatenate(uv), "Ruestung", "chest",
                mitte=(seite * 0.27, 1.40, 0.0))


def _arm(seite):
    links = seite > 0
    nx, na = 40, 20
    x = np.linspace(0.15, 0.71, nx + 1)[:, None]
    ph = np.linspace(-math.pi, math.pi, na + 1)[None, :]
    r = np.interp(x, [0.15, 0.30, 0.46, 0.60, 0.64, 0.71], [0.078, 0.068, 0.058, 0.056, 0.066, 0.060])
    pos = np.stack([seite * np.broadcast_to(x, (nx + 1, na + 1)),
                    1.42 + r * np.sin(ph), r * np.cos(ph)], -1).reshape(-1, 3)
    uv = np.stack([np.broadcast_to((ph + math.pi) / (2 * math.pi), (nx + 1, na + 1)),
                   np.broadcast_to((x - 0.15) / 0.56, (nx + 1, na + 1))], -1).reshape(-1, 2)
    s = "left" if links else "right"
    gew = _gewichte_nach(np.abs(pos[:, 0]), [(0.17, "chest"), (0.26, s + "UpperArm"),
                                             (0.42, s + "UpperArm"), (0.50, s + "LowerArm"),
                                             (0.67, s + "LowerArm"), (0.71, s + "Hand")])
    arm = Teil("Arm_" + ("L" if links else "R"), pos, _gitter(na, nx), uv, "Ruestung",
               None, gewichte=gew, mitte=(seite * 0.43, 1.42, 0))
    m = np.array([seite * 0.765, 1.42, 0.0])
    p, t, u = _ellipsoid(m, (0.058, 0.052, 0.048), 18, 12)
    # Auf die L4-Kugel gezogen: eine Faust ist eher Kasten als Kugel.
    q = (p - m) / np.array([0.058, 0.052, 0.048])
    q = q / np.maximum((np.abs(q) ** 4).sum(1, keepdims=True) ** 0.25, 1e-9)
    p = m + q * np.array([0.050, 0.046, 0.044])
    pos2, tri2, uv2 = [p], [t], [u]
    off = len(p)
    for dx in (0.75, 0.79):            # Knoechel-Stacheln
        kp, kt, ku = _kegel((seite * dx, 1.455, 0.035), (0.0, 0.5, 1.0), 0.035, 0.010, 6)
        pos2.append(kp)
        tri2.append(kt + off)
        uv2.append(ku)
        off += len(kp)
    faust = Teil("Faust_" + ("L" if links else "R"), np.concatenate(pos2), np.concatenate(tri2),
                 np.concatenate(uv2), "Ruestung", s + "Hand", mitte=m)
    return arm, faust


def _klinge():
    """Klinge in der linken Faust (im Bild rechts). In T-Pose steht sie
    senkrecht durch die Faust; die Haltung im Bild kommt aus pose()."""
    hx, hy = 0.765, 1.42
    teile = []
    # Griff
    nt, na = 6, 10
    t = np.linspace(0, 1, nt + 1)[:, None]
    ph = np.linspace(-math.pi, math.pi, na + 1)[None, :]
    y = hy - 0.12 + 0.24 * t
    p = np.stack([hx + 0.016 * np.sin(ph) * np.ones_like(t), np.broadcast_to(y, (nt + 1, na + 1)),
                  0.016 * np.cos(ph) * np.ones_like(t)], -1).reshape(-1, 3)
    teile.append(Teil("Griff", p, _gitter(na, nt), np.zeros((len(p), 2)) + 0.5, "Leder",
                      "leftHand", mitte=(hx, hy, 0)))
    # Parierstange mit Stacheln
    pos, tri, off = [], [], 0
    gm = np.array([hx, hy + 0.125, 0.0])
    gp, gt, _gu = _ellipsoid(gm, (0.07, 0.018, 0.022), 16, 8)
    pos.append(gp)
    tri.append(gt)
    off = len(gp)
    for richtung in ((1, 0.6, 0), (-1, 0.6, 0), (0.3, -1, 0)):
        kp, kt, _ku = _kegel(gm + np.array(richtung) * np.array([0.05, 0.0, 0]),
                             richtung, 0.07, 0.014, 6)
        pos.append(kp)
        tri.append(kt + off)
        off += len(kp)
    pp = np.concatenate(pos)
    teile.append(Teil("Parier", pp, np.concatenate(tri), np.zeros((len(pp), 2)) + 0.5,
                      "Ruestung", "leftHand", mitte=gm))
    # Blatt: Rautenquerschnitt, Schneide mit Zacken, flach schattiert
    n = 40
    v = np.linspace(0, 1, n + 1)
    breite = 0.030 * (1 - v ** 1.5) + 0.003
    zacken = 0.010 * (np.sin(v * math.pi * 7) > 0.55) * (1 - v)
    breite = breite + zacken
    dicke = 0.011 * (1 - v) + 0.002
    yb = hy + 0.14 + 0.78 * v
    rand = []
    for xs, zs in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        rand.append(np.stack([hx + xs * breite, yb, zs * dicke], -1))
    pos, tri, uv = [], [], []
    for k in range(4):
        a_, b_ = rand[k], rand[(k + 1) % 4]
        ua = 1.0 if k in (0, 2) else 0.0
        ub = 1.0 - ua
        quad_pos = np.concatenate([a_, b_])
        i = np.arange(n)
        t1 = np.stack([i, n + 1 + i, i + 1], -1)
        t2 = np.stack([i + 1, n + 1 + i, n + 2 + i], -1)
        pos.append(quad_pos)
        tri.append(np.concatenate([t1, t2]))
        uv.append(np.concatenate([np.stack([np.full(n + 1, ua), v], -1),
                                  np.stack([np.full(n + 1, ub), v], -1)]))
    # zu einem Teil zusammenlegen, Dreiecke je Flaeche getrennt (flach)
    alle_pos, alle_tri, alle_uv, off = [], [], [], 0
    for p, t, u in zip(pos, tri, uv):
        # fuer flache Schattierung: jede Ecke einmal je Dreieck
        pt = p[t].reshape(-1, 3)
        ut = u[t].reshape(-1, 2)
        alle_pos.append(pt)
        alle_uv.append(ut)
        alle_tri.append(np.arange(len(pt)).reshape(-1, 3) + off)
        off += len(pt)
    teile.append(Teil("Blatt", np.concatenate(alle_pos), np.concatenate(alle_tri),
                      np.concatenate(alle_uv), "Klinge", "leftHand", glatt=False,
                      mitte=(hx, hy + 0.5, 0)))
    # Knaufstachel
    kp, kt, ku = _kegel((hx, hy - 0.12, 0), (0, -1, 0), 0.08, 0.02, 8)
    teile.append(Teil("Knauf", kp, kt, ku, "Ruestung", "leftHand", mitte=(hx, hy - 0.16, 0)))
    return teile


def _stiefel():
    teile = []
    for seite, name in ((1, "leftFoot"), (-1, "rightFoot")):
        p, t, uv = _ellipsoid((seite * 0.10, 0.05, 0.05), (0.06, 0.05, 0.12), 16, 10)
        teile.append(Teil("Stiefel_" + name[0].upper(), p, t, uv, "Ruestung", name,
                          mitte=(seite * 0.10, 0.05, 0.05)))
    return teile


def modell():
    """-> Liste von Teil. Morph-Ziele nur am Kopf (Gesicht, Augen, Mund)."""
    _np()
    kopf, _gew = _kopf()
    augen = _augen()
    hoehle, zaehne = _mundhoehle()
    teile = [kopf, augen, hoehle, zaehne, _hals(), _kapuze(), _kragen()]
    teile.append(_rumpf("Panzer", [(0.93, 0.19, 0.14, 0.0), (1.10, 0.185, 0.135, 0.0),
                                   (1.25, 0.235, 0.16, 0.03), (1.38, 0.24, 0.155, 0.025),
                                   (1.46, 0.18, 0.12, 0.005), (1.53, 0.08, 0.07, 0.0)],
                        "Ruestung", [(1.00, "hips"), (1.12, "spine"), (1.26, "chest")],
                        grat=0.018))
    teile.append(_rumpf("Robe", [(0.03, 0.34, 0.29, 0.0), (0.50, 0.26, 0.21, 0.0),
                                 (0.98, 0.195, 0.145, 0.0)],
                        "Tuch", [(0.0, "hips"), (1.0, "hips")], falten=0.05, nu=48, nv=16))
    for seite in (1, -1):
        teile.append(_schulter(seite))
        teile.extend(_arm(seite))
    teile.extend(_klinge())
    teile.extend(_stiefel())
    teile.extend(_siegel())
    return teile


# ---------------------------------------------------------------------------
# VRM schreiben
# ---------------------------------------------------------------------------

def _gewichte_u8(gew):
    """Gewichte als normierte Bytes, Summe je Ecke GENAU 255: der Rest der
    Rundung geht an das groesste Gewicht. Sonst summiert sich eine Ecke auf
    0.996 und Fremdprogramme schieben sie sichtbar zur Seite."""
    q = np.round(np.asarray(gew) * 255).astype(np.int64)
    rest = 255 - q.sum(axis=1)
    groesst = np.argmax(q, axis=1)
    q[np.arange(len(q)), groesst] += rest
    return q.astype("u1")


def _mat4_spalten(m):
    return [float(v) for v in np.asarray(m).T.reshape(-1)]


def vrm_bauen(ziel=ZIEL, saat=37):
    """Modell als VRM 1.0 schreiben. -> Pfad. Deterministisch (feste Saat):
    zwei Laeufe liefern dieselbe Datei, ein Diff zeigt nur echte Aenderungen."""
    _np()
    rng = np.random.default_rng(saat)
    teile = modell()
    b = V.Bauer("NIGHTCRAWLER tools/azrael3d.py")
    stein_f, stein_l = textur_stein(rng)
    ruest_f, ruest_l = textur_ruestung(rng)
    kling_f, kling_l = textur_klinge()
    tex = {n: b.bild(_als_jpeg(f), "image/jpeg") for n, f in (
        ("stein_f", stein_f), ("stein_l", stein_l), ("ruest_f", ruest_f),
        ("ruest_l", ruest_l), ("kling_f", kling_f), ("kling_l", kling_l))}
    mats = {
        "Stein": b.material("Stein", (1, 1, 1, 1), 0.0, 0.85, (1, 1, 1),
                            tex["stein_f"], tex["stein_l"]),
        "Glut": b.material("Glut", (0.15, 0.0, 0.0, 1), 0.0, 0.4, (1.0, 0.16, 0.04)),
        "Schlund": b.material("Schlund", (0.012, 0.0, 0.0, 1), 0.0, 0.9, (0.07, 0.004, 0.0)),
        "Siegel": b.material("Siegel", (0.10, 0.0, 0.0, 1), 0.0, 0.5, (0.45, 0.045, 0.012)),
        "Zahn": b.material("Zahn", (0.52, 0.48, 0.42, 1), 0.0, 0.6, doppelseitig=True),
        "Tuch": b.material("Tuch", (0.022, 0.018, 0.021, 1), 0.0, 0.95, doppelseitig=True),
        "Ruestung": b.material("Ruestung", (1, 1, 1, 1), 0.85, 0.30, (1, 1, 1),
                               tex["ruest_f"], tex["ruest_l"], doppelseitig=True),
        "Klinge": b.material("Klinge", (1, 1, 1, 1), 0.9, 0.72, (1, 1, 1),
                             tex["kling_f"], tex["kling_l"]),
        "Leder": b.material("Leder", (0.07, 0.045, 0.04, 1), 0.0, 0.8),
    }
    # Knoten: Wurzel, dann Knochen in Hierarchie, dann zwei Mesh-Knoten
    wurzel = b.knoten("AZRAEL")
    index, welt = {}, {}
    for name, eltern, pos in KNOCHEN:
        welt[name] = np.array(pos)
        rel = welt[name] - (welt[eltern] if eltern else np.zeros(3))
        index[name] = b.knoten(name, tuple(float(v) for v in rel))
        ziel_knoten = b.gltf["nodes"][index[eltern]] if eltern else b.gltf["nodes"][wurzel]
        ziel_knoten.setdefault("children", []).append(index[name])
    gelenke = [index[n] for n in KNOCHEN_NAMEN]
    ibm = []
    for n in KNOCHEN_NAMEN:
        m = np.eye(4)
        m[:3, 3] = -welt[n]
        ibm += _mat4_spalten(m)
    b.gltf["skins"] = [{"name": "AZRAEL", "joints": gelenke, "skeleton": index["hips"],
                        "inverseBindMatrices": b.zugriff(ibm, len(gelenke), "MAT4")}]
    meshes = {"Kopf": [], "Koerper": []}
    for teil in teile:
        (meshes["Kopf"] if teil.ziele else meshes["Koerper"]).append(teil)
    ausdruck_ziel = {}
    for mesh_name, liste in meshes.items():
        prims = []
        for teil in liste:
            p32 = teil.pos.astype("<f4")
            attr = {
                "POSITION": b.zugriff(p32.tobytes(), len(p32), "VEC3", V.FLOAT, V.ARRAY_BUFFER,
                                      grenzen=(p32.min(0), p32.max(0))),
                "NORMAL": b.zugriff(teil.nrm.astype("<f4").tobytes(), len(p32), "VEC3",
                                    V.FLOAT, V.ARRAY_BUFFER),
                "TEXCOORD_0": b.zugriff(teil.uv.astype("<f4").tobytes(), len(p32), "VEC2",
                                        V.FLOAT, V.ARRAY_BUFFER),
                "JOINTS_0": b.zugriff(teil.gelenke.astype("u1").tobytes(), len(p32), "VEC4",
                                      V.UBYTE, V.ARRAY_BUFFER),
                "WEIGHTS_0": b.zugriff(_gewichte_u8(teil.gewichte).tobytes(), len(p32), "VEC4",
                                       V.UBYTE, V.ARRAY_BUFFER, normiert=True),
            }
            idx = teil.tri.reshape(-1).astype("<u2")
            prim = {"attributes": attr, "material": mats[teil.material],
                    "indices": b.zugriff(idx.tobytes(), len(idx), "SCALAR", V.USHORT,
                                         V.ELEMENT_ARRAY_BUFFER), "mode": 4}
            if teil.ziele:
                prim["targets"] = []
                for k in V.AUSDRUECKE:
                    d = teil.ziele[k].astype("<f4")
                    wo = np.nonzero(np.abs(d).max(axis=1) > 1e-7)[0]
                    prim["targets"].append({"POSITION": b.zugriff_duenn(
                        wo.tolist(), d[wo].tobytes(), len(d), "VEC3",
                        grenzen=(d.min(0), d.max(0)))})
            prims.append(prim)
        mesh = {"name": mesh_name, "primitives": prims}
        if mesh_name == "Kopf":
            mesh["weights"] = [0.0] * len(V.AUSDRUECKE)
            mesh["extras"] = {"targetNames": list(V.AUSDRUECKE)}
        b.gltf["meshes"].append(mesh)
        knoten = b.knoten("Mesh_" + mesh_name, mesh=len(b.gltf["meshes"]) - 1, skin=0)
        b.gltf["nodes"][wurzel].setdefault("children", []).append(knoten)
        if mesh_name == "Kopf":
            ausdruck_ziel = {k: knoten for k in V.AUSDRUECKE}
    b.gltf["scenes"][0]["nodes"] = [wurzel]
    b.gltf["extensionsUsed"] = ["VRMC_vrm"]
    b.gltf["extensions"] = {"VRMC_vrm": {
        "specVersion": "1.0",
        "meta": {"name": "AZRAEL", "version": MODELL_FASSUNG,
                 "authors": ["NIGHTCRAWLER (tools/azrael3d.py)"],
                 "licenseUrl": V.LIZENZ_URL,
                 "avatarPermission": "onlyAuthor", "commercialUsage": "personalNonProfit",
                 "creditNotation": "required", "allowRedistribution": False,
                 "modification": "allowModification",
                 "allowExcessivelyViolentUsage": False, "allowExcessivelySexualUsage": False,
                 "allowPoliticalOrReligiousUsage": False, "allowAntisocialOrHateUsage": False},
        "humanoid": {"humanBones": {n: {"node": index[n]} for n in KNOCHEN_NAMEN}},
        "expressions": {"preset": {k: {
            "morphTargetBinds": [{"node": ausdruck_ziel[k], "index": i, "weight": 1.0}],
            "isBinary": False, "overrideBlink": "block" if k in V.VISEME else "none",
            "overrideLookAt": "none", "overrideMouth": "none"}
            for i, k in enumerate(V.AUSDRUECKE)}},
    }}
    daten = b.glb()
    befunde = V.pruefen(daten)
    if befunde:
        raise SystemExit("VRM-Pruefung faellt:\n  " + "\n  ".join(befunde))
    os.makedirs(ziel, exist_ok=True)
    pfad = os.path.join(ziel, VRM_DATEI)
    with open(pfad, "wb") as f:
        f.write(daten)
    print("%s: %s" % (VRM_DATEI, V.kurzbefund(daten)))
    return pfad


# ---------------------------------------------------------------------------
# Aus der Datei rendern
# ---------------------------------------------------------------------------

_NP_TYP = {"f": "<f4", "B": "u1", "H": "<u2", "I": "<u4", "b": "i1", "h": "<i2"}


def _feld(gltf, binaer, i):
    roh, n, breite, z = V.zugriff_roh(gltf, binaer, i)
    a = np.frombuffer(roh, dtype=_NP_TYP[z]).astype(np.float64 if z == "f" else np.int64)
    if gltf["accessors"][i].get("normalized"):
        a = a / {"B": 255.0, "H": 65535.0}[z]
    return a.reshape(n, breite) if breite > 1 else a


def laden(pfad):
    """azrael.vrm -> Szene (dict). Alles, was der Renderer braucht, kommt
    aus der Datei — nichts aus modell()."""
    _np()
    with open(pfad, "rb") as f:
        daten = f.read()
    gltf, binaer = V.lesen(daten)
    knoten = gltf["nodes"]
    eltern = {c: i for i, k in enumerate(knoten) for c in k.get("children", [])}
    vrm = gltf["extensions"]["VRMC_vrm"]
    knochen = {n: e["node"] for n, e in vrm["humanoid"]["humanBones"].items()}
    skin = gltf["skins"][0]
    ibm = _feld(gltf, binaer, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    bilder = []
    for img in gltf.get("images", []):
        ans = gltf["bufferViews"][img["bufferView"]]
        roh = binaer[ans.get("byteOffset", 0):ans.get("byteOffset", 0) + ans["byteLength"]]
        arr = np.asarray(Image.open(io.BytesIO(roh)).convert("RGB"), dtype=np.float64) / 255.0
        bilder.append(arr ** 2.2)
    texturen = [bilder[t["source"]] for t in gltf.get("textures", [])]
    materialien = []
    for m in gltf["materials"]:
        pbr = m.get("pbrMetallicRoughness", {})
        materialien.append({
            "name": m.get("name", ""),
            "farbe": np.array(pbr.get("baseColorFactor", [1, 1, 1, 1])[:3]),
            "farbtextur": texturen[pbr["baseColorTexture"]["index"]] if "baseColorTexture" in pbr else None,
            "metall": pbr.get("metallicFactor", 1.0), "rauheit": pbr.get("roughnessFactor", 1.0),
            "leuchten": np.array(m.get("emissiveFactor", [0, 0, 0])),
            "leuchttextur": texturen[m["emissiveTexture"]["index"]] if "emissiveTexture" in m else None,
        })
    prims = []
    for ki, k in enumerate(knoten):
        if "mesh" not in k:
            continue
        for p in gltf["meshes"][k["mesh"]]["primitives"]:
            a = p["attributes"]
            prims.append({
                "knoten": ki, "material": p["material"],
                "pos": _feld(gltf, binaer, a["POSITION"]),
                "nrm": _feld(gltf, binaer, a["NORMAL"]),
                "uv": _feld(gltf, binaer, a["TEXCOORD_0"]),
                "gel": _feld(gltf, binaer, a["JOINTS_0"]),
                "gew": _feld(gltf, binaer, a["WEIGHTS_0"]),
                "tri": _feld(gltf, binaer, p["indices"]).reshape(-1, 3),
                "ziele": [_feld(gltf, binaer, t["POSITION"]) for t in p.get("targets", [])],
            })
    ausdruecke = {name: [(b["node"], b["index"], b["weight"]) for b in e["morphTargetBinds"]]
                  for name, e in vrm["expressions"]["preset"].items()}
    return {"knoten": knoten, "eltern": eltern, "knochen": knochen,
            "gelenke": skin["joints"], "ibm": ibm, "materialien": materialien,
            "prims": prims, "ausdruecke": ausdruecke, "meta": vrm["meta"]}


def _rot(achse, grad):
    a = math.radians(grad)
    c, s = math.cos(a), math.sin(a)
    x, y, z = achse
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def _von_nach(a, b):
    """Kleinste Drehung, die Richtung a auf b legt."""
    a = np.asarray(a, float) / np.linalg.norm(a)
    b = np.asarray(b, float) / np.linalg.norm(b)
    v, c = np.cross(a, b), float(np.dot(a, b))
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else _rot((0, 0, 1), 180)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx * (1 / (1 + c))


def _richtung(basis, nach_oben=0.0, nach_aussen=0.0, seite=1):
    """Grundrichtung um zwei kleine Winkel kippen (Grad)."""
    r = _rot((1, 0, 0), -nach_oben) @ np.asarray(basis, float)
    r = _rot((0, 0, 1), -seite * nach_aussen) @ r
    return r / np.linalg.norm(r)


def _globale_drehungen(p):
    """pose() -> Weltdrehung je Knochenname (3x3). Arme ueber Zielrichtungen:
    eine Haltung laesst sich so als 'Oberarm nach unten, Unterarm nach vorn'
    sagen statt als Euler-Kette, deren Reihenfolge niemand nachpruefen kann."""
    R = {n: np.eye(3) for n in KNOCHEN_NAMEN}
    nicken, drehen, neigen = p["kopf"]
    R["chest"] = _rot((1, 0, 0), 0.6 * p["atmen"] * 40)
    R["neck"] = R["chest"] @ _rot((1, 0, 0), 0.35 * nicken) @ _rot((0, 1, 0), 0.35 * drehen)
    R["head"] = (R["chest"] @ _rot((0, 1, 0), drehen) @ _rot((1, 0, 0), nicken)
                 @ _rot((0, 0, 1), neigen))
    # Linker Arm (im Bild rechts): Oberarm nach unten-vorn, Unterarm steil
    # hoch und leicht nach innen, die Faust steht vor der Schulter, die Klinge
    # ragt neben der Kapuze ueber den Kopf — wie in der 2D-Vorlage.
    d1 = _richtung((0.10, -0.80, 0.59), nach_aussen=p["arm"])
    d2 = _richtung((-0.25, 0.93, 0.27), nach_oben=p["unterarm"])
    d3 = _richtung((0.25, 1.0, -0.15), nach_oben=0.0, nach_aussen=p["klinge"])
    R["leftUpperArm"] = _von_nach((1, 0, 0), d1)
    R["leftLowerArm"] = _von_nach((1, 0, 0), d2)
    # Die Faust: Klinge entlang d3, ihre Breite moeglichst quer zur Kamera —
    # von der Seite gesehen waere sie ein gluehender Strich.
    quer = np.array([1.0, 0.0, 0.0]) - d3 * d3[0]
    quer /= np.linalg.norm(quer)
    R["leftHand"] = np.stack([quer, d3, np.cross(quer, d3)], axis=1)
    R["rightUpperArm"] = _von_nach((-1, 0, 0), (-0.22, -0.97, 0.08))
    R["rightLowerArm"] = _von_nach((-1, 0, 0), (-0.12, -0.92, 0.36))
    R["rightHand"] = R["rightLowerArm"]
    return R


def _knoten_matrizen(sz, p):
    """Weltmatrix je Knoten. Knochen bekommen die Weltdrehung aus pose(),
    gedreht um ihre eigene Ruhelage — Kinder folgen der Lage der Eltern."""
    R = _globale_drehungen(p)
    nach_name = {v: k for k, v in sz["knochen"].items()}
    welt_ruhe, welt = {}, {}

    def ruhe(i):
        if i not in welt_ruhe:
            t = np.array(sz["knoten"][i].get("translation", [0, 0, 0]), float)
            welt_ruhe[i] = t + (ruhe(sz["eltern"][i]) if i in sz["eltern"] else 0)
        return welt_ruhe[i]

    def matrix(i):
        if i in welt:
            return welt[i]
        m = np.eye(4)
        if i in sz["eltern"]:
            e = sz["eltern"][i]
            me = matrix(e)
            lage = me[:3, :3] @ (ruhe(i) - ruhe(e)) + me[:3, 3]
        else:
            lage = ruhe(i)
        name = nach_name.get(i)
        m[:3, :3] = R[name] if name in R else (matrix(sz["eltern"][i])[:3, :3]
                                                if i in sz["eltern"] else np.eye(3))
        m[:3, 3] = lage
        welt[i] = m
        return m

    for i in range(len(sz["knoten"])):
        matrix(i)
    return welt


def _kamera():
    auge = np.array(KAMERA, float)
    vor = np.array(BLICKPUNKT, float) - auge
    vor /= np.linalg.norm(vor)
    rechts = np.cross(vor, (0, 1, 0))
    rechts /= np.linalg.norm(rechts)
    oben = np.cross(rechts, vor)
    return auge, vor, rechts, oben


def _rastern(sx, sy, inv_d, tri, W, H):
    """Z-Puffer per Fragmentliste: je Dreieck die Pixel seines Rahmens,
    Baryzentren vektoriell, je Pixel das naechste Fragment.
    -> (dreieck je Pixel, Baryzentren, Naehe je Pixel)

    `inv_d` ist die Naehe (groesser = naeher): 1/Abstand fuer die Kamera,
    eine lineare Tiefe fuer die Schattenkarte. Die perspektivische Korrektur
    der Baryzentren gilt nur im ersten Fall — die Schattenkarte braucht aber
    nur die Naehe, und die ist in beiden Faellen linear im Bild."""
    z_puffer = np.full(W * H, -np.inf)
    sieger = np.full(W * H, -1, dtype=np.int64)
    bar = np.zeros((W * H, 3))
    x0, x1, x2 = sx[tri[:, 0]], sx[tri[:, 1]], sx[tri[:, 2]]
    y0, y1, y2 = sy[tri[:, 0]], sy[tri[:, 1]], sy[tri[:, 2]]
    flaeche = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
    xa = np.clip(np.floor(np.minimum(np.minimum(x0, x1), x2)), 0, W - 1).astype(np.int64)
    xb = np.clip(np.ceil(np.maximum(np.maximum(x0, x1), x2)), 0, W - 1).astype(np.int64)
    ya = np.clip(np.floor(np.minimum(np.minimum(y0, y1), y2)), 0, H - 1).astype(np.int64)
    yb = np.clip(np.ceil(np.maximum(np.maximum(y0, y1), y2)), 0, H - 1).astype(np.int64)
    gueltig = (np.abs(flaeche) > 1e-12) & (xb >= xa) & (yb >= ya)
    ids = np.nonzero(gueltig)[0]
    bw, bh = (xb - xa + 1)[ids], (yb - ya + 1)[ids]
    anzahl = bw * bh
    grenze = 3_000_000
    start = 0
    while start < len(ids):
        summe = np.cumsum(anzahl[start:])
        ende = start + max(1, int(np.searchsorted(summe, grenze)))
        sel = ids[start:ende]
        n = anzahl[start:ende]
        welche = np.repeat(np.arange(len(sel)), n)
        lokal = np.arange(int(n.sum())) - np.repeat(np.cumsum(n) - n, n)
        t = sel[welche]
        bwt = bw[start:ende][welche]
        px = xa[t] + lokal % bwt
        py = ya[t] + lokal // bwt
        cx, cy = px + 0.5, py + 0.5
        f = flaeche[t]
        w0 = ((x1[t] - cx) * (y2[t] - cy) - (x2[t] - cx) * (y1[t] - cy)) / f
        w1 = ((x2[t] - cx) * (y0[t] - cy) - (x0[t] - cx) * (y2[t] - cy)) / f
        w2 = 1.0 - w0 - w1
        drin = (w0 >= -1e-7) & (w1 >= -1e-7) & (w2 >= -1e-7)
        t, px, py, w0, w1, w2 = t[drin], px[drin], py[drin], w0[drin], w1[drin], w2[drin]
        i0, i1, i2 = inv_d[tri[t, 0]], inv_d[tri[t, 1]], inv_d[tri[t, 2]]
        nah = w0 * i0 + w1 * i1 + w2 * i2
        pix = py * W + px
        ordnung = np.lexsort((-nah, pix))
        pix_o = pix[ordnung]
        erst = np.ones(len(pix_o), bool)
        erst[1:] = pix_o[1:] != pix_o[:-1]
        k = ordnung[erst]
        pix_k = pix[k]
        besser = nah[k] > z_puffer[pix_k]
        k, pix_k = k[besser], pix_k[besser]
        z_puffer[pix_k] = nah[k]
        sieger[pix_k] = t[k]
        q0, q1, q2 = w0[k] * i0[k], w1[k] * i1[k], w2[k] * i2[k]
        s = q0 + q1 + q2
        s = np.where(np.abs(s) < 1e-12, 1.0, s)
        bar[pix_k] = np.stack([q0 / s, q1 / s, q2 / s], -1)
        start = ende
    return sieger, bar, z_puffer


def _abtasten(textur, uv):
    h, w, _ = textur.shape
    x = (uv[:, 0] % 1.0) * w - 0.5
    y = np.clip(uv[:, 1], 0, 1) * h - 0.5
    x0 = np.floor(x).astype(np.int64)
    y0 = np.clip(np.floor(y).astype(np.int64), 0, h - 1)
    y1 = np.clip(y0 + 1, 0, h - 1)
    fx, fy = (x - x0)[:, None], np.clip(y - np.floor(y), 0, 1)[:, None]
    xa, xb = x0 % w, (x0 + 1) % w
    a, b = textur[y0, xa], textur[y0, xb]
    c, d = textur[y1, xa], textur[y1, xb]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def _geometrie(sz, p, W, H):
    """Gehaeutete, gemorphte Ecken in Welt und Bild. -> dict

    Herausgeloest aus rendern(), damit _mund_kasten() dieselbe Rechnung sieht
    wie das Bild — ein Kasten aus einer zweiten, eigenen Projektion laege
    beim ersten Kameraumbau neben dem Mund."""
    welt = _knoten_matrizen(sz, p)
    gel = np.array([welt[j] @ sz["ibm"][k] for k, j in enumerate(sz["gelenke"])])
    gewicht_je_knoten = {}
    for name, binds in sz["ausdruecke"].items():
        g = float(p["ausdruck"].get(name, 0.0))
        for knoten, idx, w in binds:
            gewicht_je_knoten.setdefault(knoten, {})
            gewicht_je_knoten[knoten][idx] = gewicht_je_knoten[knoten].get(idx, 0.0) + g * w
    auge, vor, rechts, oben = _kamera()
    f_px = (H / 2) / math.tan(math.radians(SICHTWINKEL) / 2)
    alle_p, alle_n, alle_uv, alle_tri, tri_mat, bereiche = [], [], [], [], [], []
    off = 0
    for pr in sz["prims"]:
        pos = pr["pos"].copy()
        for idx, g in gewicht_je_knoten.get(pr["knoten"], {}).items():
            if g and idx < len(pr["ziele"]):
                pos += g * pr["ziele"][idx]
        M = np.einsum("nk,nkij->nij", pr["gew"], gel[pr["gel"]])
        wp = np.einsum("nij,nj->ni", M[:, :3, :3], pos) + M[:, :3, 3]
        wn = np.einsum("nij,nj->ni", M[:, :3, :3], pr["nrm"])
        wn /= np.maximum(np.linalg.norm(wn, axis=1, keepdims=True), 1e-12)
        alle_p.append(wp)
        alle_n.append(wn)
        alle_uv.append(pr["uv"])
        alle_tri.append(pr["tri"] + off)
        tri_mat.append(np.full(len(pr["tri"]), pr["material"]))
        bereiche.append((pr, off, len(wp)))
        off += len(wp)
    P = np.concatenate(alle_p)
    rel = P - auge
    tiefe = rel @ vor
    return {"P": P, "N": np.concatenate(alle_n), "UV": np.concatenate(alle_uv),
            "T": np.concatenate(alle_tri), "TM": np.concatenate(tri_mat),
            "sx": W / 2 + f_px * (rel @ rechts) / tiefe,
            "sy": H / 2 - f_px * (rel @ oben) / tiefe,
            "tiefe": tiefe, "auge": auge, "bereiche": bereiche}


def _mund_kasten(sz, p, rand=8):
    """Wo im Bild der Mund liegt (Ausgabepixel). -> (x0, y0, x1, y1)

    Die Ecken, die das Morph-Ziel aa bewegt, offen UND geschlossen
    projiziert, plus Rand fuer Schatten und Glut am Mund. Ohne diesen Kasten
    zaehlte jede winzige Abweichung im ganzen Bild als Mund (die
    Schattenkarten tasten den geaenderten Kopf ab), das Rechteck wuchs auf
    350x345, und das Blatt auf 7 MB — mit 43 MB Kacheln im Feeder."""
    W, H = BREITE * UEBERABTASTUNG, HOEHE * UEBERABTASTUNG
    zu = dict(p, ausdruck=dict(p["ausdruck"], aa=0.0))
    xs, ys = [], []
    for stand in (p, zu):
        g = _geometrie(sz, stand, W, H)
        for knoten, idx, _w in sz["ausdruecke"]["aa"]:
            for pr, off, n in g["bereiche"]:
                if pr["knoten"] != knoten or idx >= len(pr["ziele"]):
                    continue
                bewegt = np.linalg.norm(pr["ziele"][idx], axis=1) > 1e-7
                xs.append(g["sx"][off:off + n][bewegt])
                ys.append(g["sy"][off:off + n][bewegt])
    if not xs or not sum(len(x) for x in xs):
        raise SystemExit("das Modell hat kein Morph-Ziel aa — kein Mund zum Oeffnen")
    x, y = np.concatenate(xs) / UEBERABTASTUNG, np.concatenate(ys) / UEBERABTASTUNG
    return (max(0, int(x.min()) - rand), max(0, int(y.min()) - rand),
            min(BREITE, int(x.max()) + 1 + rand), min(HOEHE, int(y.max()) + 1 + rand))


def rendern(sz, p, breite=BREITE, hoehe=HOEHE, ueber=UEBERABTASTUNG):
    """Ein Bild. -> (rgb uint8 HxWx3, deckung float HxW)"""
    W, H = breite * ueber, hoehe * ueber
    g = _geometrie(sz, p, W, H)
    P, N, UV, T, TM = g["P"], g["N"], g["UV"], g["T"], g["TM"]
    auge = g["auge"]
    sieger, bar, _z = _rastern(g["sx"], g["sy"], 1.0 / g["tiefe"], T, W, H)
    karten = {"haupt": _schattenkarte(P, T, HAUPTLICHT),
              "links": _schattenkarte(P, T, RANDLICHT_L, 600),
              "rechts": _schattenkarte(P, T, RANDLICHT_R, 600)}
    bild = _hintergrund(W, H, p["aura"])
    deck = sieger >= 0
    pix = np.nonzero(deck)[0]
    t = sieger[pix]
    b = bar[pix]
    ecken = T[t]
    n = np.einsum("pk,pkj->pj", b, N[ecken])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    pw = np.einsum("pk,pkj->pj", b, P[ecken])
    uv = np.einsum("pk,pkj->pj", b, UV[ecken])
    mat = TM[t]
    sicht = {k: _beschattung(v, pw, n) for k, v in karten.items()}
    farbe = _schattieren(sz, n, pw, uv, mat, auge, p, sicht)
    flach = bild.reshape(-1, 3)
    flach[pix] = farbe
    bild = flach.reshape(H, W, 3)
    leucht = np.zeros((W * H, 3))
    leucht[pix] = np.clip(farbe - 0.8, 0, None) * 0.5 + _leucht_anteil(sz, uv, mat, p) * 0.7
    bild = bild + _bluehen(leucht.reshape(H, W, 3), ueber)
    bild = bild / (1 + bild * 0.30)
    bild = np.clip(bild, 0, 1) ** (1 / 2.2)
    bild = bild.reshape(hoehe, ueber, breite, ueber, 3).mean(axis=(1, 3))
    deckung = deck.reshape(hoehe, ueber, breite, ueber).mean(axis=(1, 3))
    return (bild * 255 + 0.5).astype(np.uint8), deckung


def _hintergrund(W, H, aura):
    y, x = np.mgrid[0:H, 0:W]
    dx, dy = (x - W * 0.5) / W, (y - H * 0.30) / H
    r2 = dx * dx * 2.0 + dy * dy * 1.3
    glut = np.exp(-r2 * 4.0) * (0.045 + 0.055 * aura)
    return np.stack([glut, glut * 0.05, glut * 0.045], -1) + np.array([0.004, 0.0015, 0.002])


def _material_feld(sz, uv, mat, schluessel, textur_schluessel, vorgabe):
    aus = np.empty((len(uv), 3))
    for mi, m in enumerate(sz["materialien"]):
        wo = mat == mi
        if not wo.any():
            continue
        wert = m[schluessel]
        if m[textur_schluessel] is not None:
            aus[wo] = _abtasten(m[textur_schluessel], uv[wo]) * wert
        else:
            aus[wo] = wert if wert is not None else vorgabe
    return aus


def _leucht_anteil(sz, uv, mat, p):
    e = _material_feld(sz, uv, mat, "leuchten", "leuchttextur", 0.0)
    for mi, m in enumerate(sz["materialien"]):
        if m["name"] == "Glut":
            e[mat == mi] *= 2.2 * p["glut"]
        elif m["name"] in ("Stein", "Ruestung", "Klinge", "Siegel"):
            e[mat == mi] *= 0.55 + 0.45 * p["aura"]
    return e


def _schattieren(sz, n, pw, uv, mat, auge, p, sicht):
    basis = _material_feld(sz, uv, mat, "farbe", "farbtextur", 1.0)
    metall = np.array([m["metall"] for m in sz["materialien"]])[mat][:, None]
    rauh = np.array([m["rauheit"] for m in sz["materialien"]])[mat][:, None]
    v = auge - pw
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    ndv = np.einsum("ij,ij->i", n, v)
    innen = ndv < 0
    n = np.where(innen[:, None], -n, n)
    ndv = np.abs(ndv)[:, None]
    basis = np.where(innen[:, None], basis * 0.25, basis)

    def licht(richtung):
        r = np.asarray(richtung, float)
        return r / np.linalg.norm(r)

    haupt = licht(HAUPTLICHT)
    unten = licht((0.30, -0.85, 0.55))
    rand_l, rand_r = licht(RANDLICHT_L), licht(RANDLICHT_R)
    sh, sl, sr = (sicht[k][:, None] for k in ("haupt", "links", "rechts"))
    diffus = (np.clip(n @ haupt, 0, None)[:, None] * sh * np.array([0.70, 0.66, 0.68])
              + np.clip(n @ unten, 0, None)[:, None] * np.array([0.16, 0.018, 0.014])
              + np.array([0.014, 0.008, 0.009]))
    fres = (1 - ndv) ** 3.0
    rand = fres * (np.clip(n @ rand_l, 0, None)[:, None] * sl
                   + np.clip(n @ rand_r, 0, None)[:, None] * sr)
    randfarbe = np.array([2.6, 0.16, 0.07]) * (0.7 + 0.45 * p["aura"])
    h = haupt + v
    h /= np.linalg.norm(h, axis=1, keepdims=True)
    glanz_exp = np.clip(2 / np.maximum(rauh, 0.05) ** 4 - 2, 4, 400)
    glanz = np.clip(np.einsum("ij,ij->i", n, h), 0, None)[:, None] ** glanz_exp * sh
    glanz_farbe = (0.03 * (1 - metall) + 0.30 * metall) * (glanz_exp / 60) ** 0.5
    hr = rand_r + v
    hr /= np.linalg.norm(hr, axis=1, keepdims=True)
    hl = rand_l + v
    hl /= np.linalg.norm(hl, axis=1, keepdims=True)
    rglanz = (np.clip(np.einsum("ij,ij->i", n, hr), 0, None)[:, None] ** 24 * sr
              + np.clip(np.einsum("ij,ij->i", n, hl), 0, None)[:, None] ** 24 * sl) * metall
    dunkel_metall = 1 - 0.5 * metall
    farbe = (basis * diffus * dunkel_metall + rand * randfarbe * (0.45 + 0.55 * metall)
             + glanz * glanz_farbe * np.array([1.0, 0.9, 0.88])
             + rglanz * np.array([1.4, 0.10, 0.05]))
    return farbe + _leucht_anteil(sz, uv, mat, p)


def _bluehen(leucht, ueber):
    """Leuchten weich in die Umgebung tragen (Glutaugen, Schneide, Risse)."""
    klein = Image.fromarray((np.clip(leucht, 0, 4) / 4 * 255).astype(np.uint8))
    aus = np.zeros_like(leucht)
    for radius, staerke in ((2 * ueber, 0.45), (7 * ueber, 0.30), (18 * ueber, 0.22)):
        b = np.asarray(klein.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float64)
        aus += b / 255 * 4 * staerke
    return aus


# ---------------------------------------------------------------------------
# Ausgabe: Schleifen, Alpha, Mundblatt, Standbild
# ---------------------------------------------------------------------------

def _alpha(deckungen):
    """EINE Maske fuer alle Bilder (VP9 traegt keine Transparenz, siehe
    tools/azrael_frames.py): Vereinigung aller Silhouetten, geweitet und
    weich, dazu ein Schleier der Hintergrundglut. Unten blendet sie aus — die
    Figur endet im Brustbild, nicht an einer Kante."""
    vereint = np.max(np.stack(deckungen), axis=0)
    m = Image.fromarray((vereint * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    sil = np.asarray(m, dtype=np.float64) / 255
    H, W = sil.shape
    y, x = np.mgrid[0:H, 0:W]
    dx, dy = (x - W * 0.5) / W, (y - H * 0.40) / H
    schleier = np.clip(1.15 - (dx * dx * 2.3 + dy * dy * 1.6) * 3.2, 0, 1) * 0.55
    a = np.maximum(sil, schleier)
    unten = np.clip((H - 1 - y) / (H * 0.14), 0, 1)
    seiten = np.clip(np.minimum(x, W - 1 - x) / (W * 0.035), 0, 1)
    a *= (unten * unten * (3 - 2 * unten)) * seiten
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "L")


def _webm(bilder, ziel):
    with tempfile.TemporaryDirectory() as tmp:
        for i, b in enumerate(bilder):
            Image.fromarray(b).save(os.path.join(tmp, "%03d.png" % i))
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-framerate", str(FPS), "-i", os.path.join(tmp, "%03d.png"),
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p",
                        "-crf", "30", "-b:v", "0", "-an", ziel], check=True)


def schleifen_bauen(sz, ziel=ZIEL):
    """ruhe/sprich/afk.webm + alpha.png. -> {zustand: [bilder]}"""
    bilder, deckungen = {}, []
    for name, dauer in SCHLEIFEN:
        bilder[name] = []
        for i in range(int(round(dauer * FPS))):
            rgb, deck = rendern(sz, pose(i / FPS, name))
            bilder[name].append(rgb)
            deckungen.append(deck)
        print("%s: %d Bilder gerendert" % (name, len(bilder[name])))
    alpha = _alpha(deckungen)
    alpha.save(os.path.join(ziel, "alpha.png"), optimize=True)
    for name, liste in bilder.items():
        _webm(liste, os.path.join(ziel, "%s.webm" % name))
    return bilder, alpha


def mundblatt_bauen(sz, ruhe_bilder, ziel=ZIEL):
    """Mundstufen aus dem Modell: dasselbe Ruhebild mit geoeffnetem Kiefer
    (Ausdruck aa). Eingesetzt wird in die DEKODIERTE Ruheschleife, ueber genau
    die Kette des Feeders — dafuer die Helfer aus tools/azrael_frames.py."""
    import tools.azrael_frames as AF
    AF._pil()
    dekodiert, w, h = AF.ruhe_dekodieren(os.path.join(ziel, "%s.webm" % RUHE),
                                         os.path.join(ziel, "alpha.png"))
    if (w, h) != (BREITE, HOEHE) or len(dekodiert) != len(ruhe_bilder):
        raise SystemExit("ruhe.webm passt nicht zum Renderer (%dx%d, %d Bilder)"
                         % (w, h, len(dekodiert)))
    offen_zu = [[] for _ in range(MUND_STUFEN)]
    for i, zu in enumerate(ruhe_bilder):
        zu_bild = Image.fromarray(zu)
        for s in range(1, MUND_STUFEN + 1):
            p = pose(i / FPS, RUHE)
            p["ausdruck"] = dict(p["ausdruck"], aa=mund_gewicht(s))
            x0, y0, x1, y1 = _mund_kasten(sz, p)
            offen = zu.copy()
            offen[y0:y1, x0:x1] = rendern(sz, p)[0][y0:y1, x0:x1]
            offen_zu[s - 1].append((Image.fromarray(offen), zu_bild))
    return AF._blatt_schreiben(dekodiert, offen_zu, ziel, "%s.webm" % RUHE,
                               auf=[round(mund_gewicht(s), 3) for s in range(1, MUND_STUFEN + 1)],
                               erzeuger="tools/azrael3d.py")


def standbild_bauen(sz, ziel=ZIEL, alpha=None):
    """Transparentes Standbild (RESTREAM_AVATAR und Pausenbild) in doppelter
    Groesse — derselbe Rueckfall wie azrael_avatar.png in 2D."""
    rgb, _deck = rendern(sz, pose(0.0, RUHE), BREITE * 2, HOEHE * 2, ueber=2)
    bild = Image.fromarray(rgb).convert("RGBA")
    if alpha is not None:
        bild.putalpha(alpha.resize(bild.size, Image.LANCZOS))
    pfad = os.path.join(ziel, STANDBILD)
    bild.save(pfad, optimize=True)
    return pfad


def _kragen():
    """Gepanzerter Kragen unter der Kapuze. Ohne ihn sieht man durch die
    Gesichtsoeffnung bis auf den Hals — ein grauer Zylinder unter dem Kinn."""
    pos, tri, uv, off = [], [], [], 0
    nt, na = 8, 48
    t = np.linspace(0, 1, nt + 1)[:, None]
    ph = np.linspace(-math.pi, math.pi, na + 1)[None, :]
    y = 1.445 + 0.090 * t
    rx = 0.165 - 0.095 * t ** 0.8
    rz = 0.135 - 0.072 * t ** 0.8
    zacke = 1 + 0.05 * np.clip(np.sin(ph * 7), 0, 1) * t
    p = np.stack([rx * np.sin(ph) * zacke, np.broadcast_to(y, (nt + 1, na + 1)),
                  -0.01 + rz * np.cos(ph) * zacke], -1).reshape(-1, 3)
    pos.append(p)
    tri.append(_gitter(na, nt))
    uv.append(np.stack([np.broadcast_to((ph + math.pi) / (2 * math.pi), (nt + 1, na + 1)),
                        np.broadcast_to(0.3 + 0.4 * t, (nt + 1, na + 1))], -1).reshape(-1, 2))
    off += len(p)
    for w in (-1.25, -0.85, 0.85, 1.25):
        basis = (0.105 * math.sin(w), 1.515, -0.01 + 0.09 * math.cos(w))
        kp, kt, ku = _kegel(basis, (math.sin(w) * 0.6, 1.0, math.cos(w) * 0.5), 0.05, 0.012, 6)
        pos.append(kp)
        tri.append(kt + off)
        uv.append(ku)
        off += len(kp)
    pp = np.concatenate(pos)
    gew = _gewichte_nach(pp[:, 1], [(1.48, "chest"), (1.56, "neck")])
    return Teil("Kragen", pp, np.concatenate(tri), np.concatenate(uv), "Ruestung", None,
                gewichte=gew, mitte=(0, 1.50, -0.01))


def _licht_achsen(richtung=HAUPTLICHT):
    L = np.asarray(richtung, float)
    L /= np.linalg.norm(L)
    e1 = np.cross(L, (0, 1, 0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(e1, L)
    return L, e1, e2


def _schattenkarte(P, T, richtung=HAUPTLICHT, aufloesung=SCHATTEN_AUFLOESUNG):
    """Tiefenbild aus Sicht eines Lichts (parallel). Ohne sie leuchtet das
    Gesicht unter der Kapuze wie im Freien — die Kapuze waere ein Rahmen, kein
    Dach. Dasselbe gilt fuer die roten Randlichter: unbeschattet gluehte jede
    Innenkante, auch die des Gesichts tief in der Kapuze."""
    L, e1, e2 = _licht_achsen(richtung)
    u, v, d = P @ e1, P @ e2, P @ L
    mitte = np.array([float(np.median(u)), float(np.median(v))])
    groesse = 1.6
    n = aufloesung
    sx = (u - mitte[0] + groesse / 2) / groesse * n
    sy = (mitte[1] + groesse / 2 - v) / groesse * n
    _s, _b, z = _rastern(sx, sy, d, T, n, n)
    return {"z": z.reshape(n, n), "mitte": mitte, "groesse": groesse,
            "richtung": richtung, "n": n}


def _beschattung(karte, pw, n):
    """1 = im Licht, 0 = im Schatten. 3x3-Mittel gegen Treppen."""
    L, e1, e2 = _licht_achsen(karte["richtung"])
    N = karte["n"]
    g = karte["groesse"]
    x = (pw @ e1 - karte["mitte"][0] + g / 2) / g * N
    y = (karte["mitte"][1] + g / 2 - pw @ e2) / g * N
    d = pw @ L
    neig = np.clip(1 - np.abs(n @ L), 0, 1)
    vorhalt = 0.004 + 0.010 * neig
    licht = np.zeros(len(pw))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            xi = np.clip((x + dx).astype(np.int64), 0, N - 1)
            yi = np.clip((y + dy).astype(np.int64), 0, N - 1)
            licht += d + vorhalt >= karte["z"][yi, xi]
    return licht / 9.0


def _siegel():
    """Glimmendes Siegel auf dem Brustbein: eine flache Raute in einer
    Fassung. Ohne einen Blickpunkt ist die Brust im Brustbild eine leere
    schwarze Flaeche — die halbe Bildhoehe ohne Aussage."""
    m = np.array([0.0, 1.405, 0.184])
    teile = []
    p, t, uv = _ellipsoid(m, (0.020, 0.030, 0.010), 4, 6)
    teile.append(Teil("Siegel", p, t, uv, "Siegel", "chest", glatt=False, mitte=m - (0, 0, 0.01)))
    f, ft, fuv = _ellipsoid(m - np.array([0, 0, 0.006]), (0.034, 0.046, 0.013), 4, 6)
    teile.append(Teil("Fassung", f, ft, fuv, "Ruestung", "chest", glatt=False,
                      mitte=m - (0, 0, 0.02)))
    return teile


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    _np()
    if argv[:1] == ["--vorschau"]:
        ziel = argv[1] if len(argv) > 1 else "azrael3d_vorschau.png"
        pfad = os.path.join(ZIEL, VRM_DATEI)
        if not os.path.isfile(pfad):
            vrm_bauen()
        rgb, _d = rendern(laden(pfad), pose(0.0, RUHE), BREITE * 2, HOEHE * 2)
        Image.fromarray(rgb).save(ziel)
        print("Vorschau: " + ziel)
        return 0
    pfad = vrm_bauen()
    if argv[:1] == ["--nur-vrm"]:
        return 0
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg noetig, um die Schleifen zu packen")
    sz = laden(pfad)
    bilder, alpha = schleifen_bauen(sz)
    mundblatt_bauen(sz, bilder[RUHE])
    standbild_bauen(sz, alpha=alpha)
    gesamt = sum(os.path.getsize(os.path.join(ZIEL, f)) for f in os.listdir(ZIEL))
    print("gesamt %d KB in %s/" % (gesamt // 1024, ZIEL))
    with open(os.path.join(ZIEL, "LIESMICH.json"), "w", encoding="utf-8") as f:
        json.dump({"figur": "AZRAEL 3D", "vrm": VRM_DATEI, "erzeugt_mit": "tools/azrael3d.py",
                   "schleifen": [n for n, _ in SCHLEIFEN], "groesse": [BREITE, HOEHE],
                   "fps": FPS}, f, indent=1)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
