#!/usr/bin/env python3
"""tools/vrm.py — glTF-Binaerdateien (glb) mit VRM-1.0-Erweiterung schreiben,
lesen und pruefen. Nur Standardbibliothek.

v5.18: AZRAEL bekommt eine echte 3D-Figur (tools/azrael3d.py). Gebaut wird sie
als VRM 1.0 — das ist das Format, das VSeeFace, Warudo, VRoid Hub, VMagicMirror
und three-vrm lesen. Eine eigene Datei aus eigenem Code, keine geladene Vorlage.

WARUM EIN EIGENER SCHREIBER UND KEIN PAKET:
pygltflib, trimesh & Co. waeren Fremdpakete fuer EINE Datei, die sich selten
aendert — und keines davon kennt VRM; die Erweiterung waere ohnehin Handarbeit.
Das glb-Format ist klein: 12 Byte Kopf, ein JSON-Stueck, ein Binaerstueck, alles
auf vier Byte ausgerichtet.

WARUM HIER EIN PRUEFER STEHT:
Eine VRM-Datei, die ein Programm nicht oeffnet, sagt meistens nichts — VSeeFace
zeigt dann schlicht keine Figur. Der Renderer in tools/azrael3d.py liest die
Figur deshalb AUS DER DATEI, nicht aus dem Speicher des Bauers: jedes gesendete
Bild ist damit ein Beweis, dass die Datei traegt, was sie behauptet. pruefen()
nimmt den Rest — Pflichtknochen, Ausdruecke, Zugriffsgrenzen, Ausrichtung.

    python3 tools/vrm.py assets/azrael3d/azrael.vrm     Befund lesen
"""

import json
import struct
import sys

GLB_MAGIC = 0x46546C67          # "glTF"
GLB_VERSION = 2
CHUNK_JSON = 0x4E4F534A         # "JSON"
CHUNK_BIN = 0x004E4942          # "BIN\0"

# glTF-Komponententypen -> (struct-Zeichen, Bytes)
KOMPONENTE = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2),
              5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
FLOAT, UBYTE, USHORT, UINT = 5126, 5121, 5123, 5125
BREITE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
ARRAY_BUFFER, ELEMENT_ARRAY_BUFFER = 34962, 34963

# VRM 1.0, humanoid.md: ohne diese fuenfzehn ist eine Figur keine Figur —
# VSeeFace und three-vrm lehnen sie ab.
PFLICHT_KNOCHEN = (
    "hips", "spine", "head",
    "leftUpperArm", "leftLowerArm", "leftHand",
    "rightUpperArm", "rightLowerArm", "rightHand",
    "leftUpperLeg", "leftLowerLeg", "leftFoot",
    "rightUpperLeg", "rightLowerLeg", "rightFoot",
)
# Elternknochen laut Spezifikation: der Pruefer haelt die Kette fest, sonst
# haengt ein Arm am Kopf und jede Pose zerreisst die Figur.
ELTERN = {
    "spine": "hips", "chest": "spine", "upperChest": "chest",
    "neck": ("upperChest", "chest", "spine"), "head": ("neck", "upperChest", "chest", "spine"),
    "leftUpperArm": ("leftShoulder", "upperChest", "chest", "spine"),
    "rightUpperArm": ("rightShoulder", "upperChest", "chest", "spine"),
    "leftLowerArm": "leftUpperArm", "rightLowerArm": "rightUpperArm",
    "leftHand": "leftLowerArm", "rightHand": "rightLowerArm",
    "leftUpperLeg": "hips", "rightUpperLeg": "hips",
    "leftLowerLeg": "leftUpperLeg", "rightLowerLeg": "rightUpperLeg",
    "leftFoot": "leftLowerLeg", "rightFoot": "rightLowerLeg",
}
# Die fuenf Mundbilder (Visemes) und der Lidschlag — mehr braucht ein
# Avatar-Programm fuer Lippensync und Blinzeln nicht.
VISEME = ("aa", "ih", "ou", "ee", "oh")
AUSDRUECKE = VISEME + ("blink",)

LIZENZ_URL = "https://vrm.dev/licenses/1.0/"


def _ausrichten(n, auf=4):
    return (auf - n % auf) % auf


class Bauer:
    """Sammelt glTF-JSON und Binaerdaten und schreibt am Ende EIN glb."""

    def __init__(self, generator="NIGHTCRAWLER tools/vrm.py"):
        self.gltf = {"asset": {"version": "2.0", "generator": generator},
                     "scene": 0, "scenes": [{"nodes": []}], "nodes": [],
                     "meshes": [], "materials": [], "accessors": [],
                     "bufferViews": [], "buffers": [{"byteLength": 0}]}
        self.bin = bytearray()

    def _liste(self, name):
        return self.gltf.setdefault(name, [])

    def ansicht(self, daten, ziel=None):
        """bufferView anlegen -> Index. Jede Ansicht beginnt auf vier Byte —
        sonst liest ein Float32Array in three.js an der falschen Stelle."""
        self.bin += b"\0" * _ausrichten(len(self.bin))
        ans = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(daten)}
        if ziel is not None:
            ans["target"] = ziel
        self.bin += bytes(daten)
        self.gltf["bufferViews"].append(ans)
        return len(self.gltf["bufferViews"]) - 1

    def zugriff(self, daten, anzahl, typ, komponente=FLOAT, ziel=None,
                grenzen=None, normiert=False):
        """accessor anlegen -> Index. `daten` sind fertige Little-Endian-Bytes
        (numpy: .astype('<f4').tobytes()) oder eine flache Zahlenliste."""
        zeichen, groesse = KOMPONENTE[komponente]
        if not isinstance(daten, (bytes, bytearray, memoryview)):
            daten = struct.pack("<%d%s" % (len(daten), zeichen), *daten)
        soll = anzahl * BREITE[typ] * groesse
        if len(daten) != soll:
            raise ValueError("Zugriff %s: %d Byte, erwartet %d" % (typ, len(daten), soll))
        acc = {"bufferView": self.ansicht(daten, ziel), "componentType": komponente,
               "count": int(anzahl), "type": typ}
        if normiert:
            acc["normalized"] = True
        if grenzen is not None:
            acc["min"], acc["max"] = [float(v) for v in grenzen[0]], \
                [float(v) for v in grenzen[1]]
        self.gltf["accessors"].append(acc)
        return len(self.gltf["accessors"]) - 1

    def zugriff_duenn(self, indizes, werte, anzahl, typ, grenzen=None):
        """Duenner Zugriff (glTF sparse): nur die Zeilen, die nicht null sind.
        Morph-Ziele sind fast ueberall null — ein Mundbild bewegt den Kiefer,
        nicht den Hinterkopf. Dicht geschrieben waeren das 600 KB Nullen.

        `indizes`: aufsteigende Zeilennummern (Liste), `werte`: Little-Endian-
        Floats dieser Zeilen. Ein ganz leeres Ziel bekommt eine Null-Zeile,
        weil glTF sparse.count >= 1 verlangt."""
        indizes = list(indizes)
        breite = BREITE[typ]
        if not indizes:
            indizes, werte = [0], b"\0" * (4 * breite)
        if any(b <= a for a, b in zip(indizes, indizes[1:])):
            raise ValueError("duenne Indizes muessen streng aufsteigen")
        if len(werte) != len(indizes) * breite * 4:
            raise ValueError("duenne Werte: %d Byte fuer %d Zeilen" % (len(werte), len(indizes)))
        acc = {"componentType": FLOAT, "count": int(anzahl), "type": typ,
               "sparse": {"count": len(indizes),
                          "indices": {"bufferView": self.ansicht(struct.pack(
                              "<%dI" % len(indizes), *indizes)), "componentType": UINT},
                          "values": {"bufferView": self.ansicht(werte)}}}
        if grenzen is not None:
            acc["min"], acc["max"] = [float(v) for v in grenzen[0]], \
                [float(v) for v in grenzen[1]]
        self.gltf["accessors"].append(acc)
        return len(self.gltf["accessors"]) - 1

    def bild(self, daten, mime):
        """Eingebettetes Bild (PNG/JPEG) -> Textur-Index."""
        quelle = len(self._liste("images"))
        self._liste("images").append({"bufferView": self.ansicht(daten), "mimeType": mime})
        if not self.gltf.get("samplers"):
            self.gltf["samplers"] = [{"magFilter": 9729, "minFilter": 9987,
                                      "wrapS": 10497, "wrapT": 33071}]
        self._liste("textures").append({"sampler": 0, "source": quelle})
        return len(self.gltf["textures"]) - 1

    def material(self, name, farbe=(1, 1, 1, 1), metall=0.0, rauheit=0.8,
                 leuchten=(0, 0, 0), farbtextur=None, leuchttextur=None,
                 doppelseitig=False):
        pbr = {"baseColorFactor": [float(v) for v in farbe],
               "metallicFactor": float(metall), "roughnessFactor": float(rauheit)}
        if farbtextur is not None:
            pbr["baseColorTexture"] = {"index": farbtextur}
        m = {"name": name, "pbrMetallicRoughness": pbr,
             "emissiveFactor": [float(v) for v in leuchten]}
        if leuchttextur is not None:
            m["emissiveTexture"] = {"index": leuchttextur}
        if doppelseitig:
            m["doubleSided"] = True
        self.gltf["materials"].append(m)
        return len(self.gltf["materials"]) - 1

    def knoten(self, name, verschiebung=(0, 0, 0), kinder=(), mesh=None, skin=None):
        k = {"name": name}
        if any(verschiebung):
            k["translation"] = [float(v) for v in verschiebung]
        if kinder:
            k["children"] = list(kinder)
        if mesh is not None:
            k["mesh"] = mesh
        if skin is not None:
            k["skin"] = skin
        self.gltf["nodes"].append(k)
        return len(self.gltf["nodes"]) - 1

    def glb(self):
        """-> bytes. Kopf, JSON (mit Leerzeichen aufgefuellt), BIN (mit Nullen)."""
        self.bin += b"\0" * _ausrichten(len(self.bin))
        return packen(self.gltf, bytes(self.bin))


def packen(gltf, binaer):
    """(gltf-dict, bin-bytes) -> glb. Die Umkehrung von `lesen()`.

    Eigene Funktion, damit ein Vertrag eine gelesene Datei gezielt verderben
    und wieder packen kann — `pruefen()` muss jeden Fehler an der ECHTEN
    Datei finden, nicht nur an einer Attrappe, die der Bauer selbst erzeugt."""
    binaer = bytes(binaer) + b"\0" * _ausrichten(len(binaer))
    gltf["buffers"][0]["byteLength"] = len(binaer)
    roh = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    roh += b" " * _ausrichten(len(roh))
    gesamt = 12 + 8 + len(roh) + 8 + len(binaer)
    return b"".join((struct.pack("<III", GLB_MAGIC, GLB_VERSION, gesamt),
                     struct.pack("<II", len(roh), CHUNK_JSON), roh,
                     struct.pack("<II", len(binaer), CHUNK_BIN), binaer))


def lesen(daten):
    """glb -> (gltf-dict, bin-bytes). Wirft ValueError mit Grund."""
    if len(daten) < 20:
        raise ValueError("zu kurz fuer glb (%d Byte)" % len(daten))
    magie, version, gesamt = struct.unpack_from("<III", daten, 0)
    if magie != GLB_MAGIC:
        raise ValueError("kein glb (Kopf %08x)" % magie)
    if version != GLB_VERSION:
        raise ValueError("glb-Version %d, erwartet 2" % version)
    if gesamt != len(daten):
        raise ValueError("Kopf nennt %d Byte, Datei hat %d" % (gesamt, len(daten)))
    pos, stuecke = 12, []
    while pos < len(daten):
        if pos + 8 > len(daten):
            raise ValueError("abgeschnittener Stueckkopf bei %d" % pos)
        laenge, art = struct.unpack_from("<II", daten, pos)
        if laenge % 4:
            raise ValueError("Stueck bei %d nicht auf 4 Byte ausgerichtet" % pos)
        if pos + 8 + laenge > len(daten):
            raise ValueError("Stueck bei %d reicht ueber das Dateiende" % pos)
        stuecke.append((art, daten[pos + 8:pos + 8 + laenge]))
        pos += 8 + laenge
    if not stuecke or stuecke[0][0] != CHUNK_JSON:
        raise ValueError("erstes Stueck ist kein JSON")
    gltf = json.loads(bytes(stuecke[0][1]).decode("utf-8"))
    binaer = stuecke[1][1] if len(stuecke) > 1 and stuecke[1][0] == CHUNK_BIN else b""
    return gltf, bytes(binaer)


def _ansicht_bytes(gltf, binaer, nummer):
    ans = gltf["bufferViews"][nummer]
    a = ans.get("byteOffset", 0)
    if a + ans["byteLength"] > len(binaer):
        raise ValueError("Ansicht %d reicht ueber den Puffer hinaus" % nummer)
    return binaer[a:a + ans["byteLength"]]


def zugriff_roh(gltf, binaer, index):
    """-> (bytes, anzahl, breite, struct-Zeichen). Dicht oder duenn (sparse);
    Lueckenstrides schreibt der Bauer nie, und ein fremder Zugriff mit
    byteStride wird abgelehnt statt falsch gelesen."""
    acc = gltf["accessors"][index]
    zeichen, groesse = KOMPONENTE[acc["componentType"]]
    breite = BREITE[acc["type"]]
    if "bufferView" not in acc:
        if "sparse" not in acc:
            raise ValueError("Zugriff %d hat weder Ansicht noch sparse" % index)
        return _duenn_lesen(gltf, binaer, index, acc, zeichen, groesse, breite)
    ans = gltf["bufferViews"][acc["bufferView"]]
    if ans.get("byteStride") not in (None, breite * groesse):
        raise ValueError("Zugriff %d mit byteStride %s wird nicht gelesen"
                         % (index, ans.get("byteStride")))
    anfang = ans.get("byteOffset", 0) + acc.get("byteOffset", 0)
    laenge = acc["count"] * breite * groesse
    if anfang + laenge > ans.get("byteOffset", 0) + ans["byteLength"] \
            or anfang + laenge > len(binaer):
        raise ValueError("Zugriff %d liest ueber seine Ansicht hinaus" % index)
    return binaer[anfang:anfang + laenge], acc["count"], breite, zeichen


def _duenn_lesen(gltf, binaer, index, acc, zeichen, groesse, breite):
    sp = acc["sparse"]
    k = int(sp["count"])
    iz, ig = KOMPONENTE[sp["indices"]["componentType"]]
    roh_i = _ansicht_bytes(gltf, binaer, sp["indices"]["bufferView"])
    roh_w = _ansicht_bytes(gltf, binaer, sp["values"]["bufferView"])
    if len(roh_i) < k * ig or len(roh_w) < k * breite * groesse:
        raise ValueError("Zugriff %d: sparse-Ansichten zu kurz" % index)
    idx = struct.unpack("<%d%s" % (k, iz), roh_i[:k * ig])
    if any(b <= a for a, b in zip(idx, idx[1:])):
        raise ValueError("Zugriff %d: sparse-Indizes nicht streng aufsteigend" % index)
    if idx and idx[-1] >= acc["count"]:
        raise ValueError("Zugriff %d: sparse-Index %d ueber %d" % (index, idx[-1], acc["count"]))
    zeile = breite * groesse
    aus = bytearray(acc["count"] * zeile)
    for j, i in enumerate(idx):
        aus[i * zeile:(i + 1) * zeile] = roh_w[j * zeile:(j + 1) * zeile]
    return bytes(aus), acc["count"], breite, zeichen


def zugriff_lesen(gltf, binaer, index):
    """-> Liste von Tupeln (je Element). Fuer Pruefungen ohne numpy."""
    roh, anzahl, breite, zeichen = zugriff_roh(gltf, binaer, index)
    flach = struct.unpack("<%d%s" % (anzahl * breite, zeichen), roh)
    return [tuple(flach[i:i + breite]) for i in range(0, len(flach), breite)]


def _vorfahren(gltf):
    eltern = {}
    for i, k in enumerate(gltf.get("nodes", [])):
        for c in k.get("children", []):
            eltern[c] = i
    return eltern


def _gewichte_pruefen(gltf, binaer, gel, gew, ort):
    """Skin-Gewichte muessen je Ecke 1 ergeben (glTF), und kein Gelenkindex
    darf ueber die Gelenkliste zeigen — sonst zerreisst three-vrm die Figur."""
    try:
        werte = zugriff_lesen(gltf, binaer, gew)
        gelenke = zugriff_lesen(gltf, binaer, gel)
    except (ValueError, KeyError, IndexError) as e:
        return ["%s: Skin-Daten unlesbar: %s" % (ort, e)]
    acc = gltf["accessors"][gew]
    teiler = 1.0
    if acc.get("normalized"):
        teiler = {UBYTE: 255.0, USHORT: 65535.0}.get(acc["componentType"], 1.0)
    n_gel = max((len(s.get("joints", [])) for s in gltf.get("skins", [])), default=0)
    bef = []
    schlecht = [i for i, w in enumerate(werte) if abs(sum(w) / teiler - 1.0) > 2.5 / 255]
    if schlecht:
        bef.append("%s: %d Ecken mit Gewichtssumme != 1 (erste: %d)" % (ort, len(schlecht), schlecht[0]))
    zu_gross = [i for i, (j, w) in enumerate(zip(gelenke, werte))
                if any(g >= n_gel and x > 0 for g, x in zip(j, w))]
    if zu_gross:
        bef.append("%s: %d Ecken zeigen auf ein Gelenk ausserhalb des Skins" % (ort, len(zu_gross)))
    return bef


def pruefen(daten):
    """glb-Bytes -> Liste von Befunden. Leer heisst: VRM 1.0 traegt, was ein
    Avatar-Programm braucht. Jeder Befund ist ein ganzer Satz mit Ort."""
    try:
        gltf, binaer = lesen(daten)
    except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as e:
        return ["Datei unlesbar: %s" % e]
    bef = []
    if gltf.get("asset", {}).get("version") != "2.0":
        bef.append("asset.version ist %r, erwartet '2.0'" % gltf.get("asset", {}).get("version"))
    knoten = gltf.get("nodes", [])
    n_acc = len(gltf.get("accessors", []))
    for i in range(n_acc):
        try:
            zugriff_roh(gltf, binaer, i)
        except (ValueError, KeyError, IndexError) as e:
            bef.append("Zugriff %d: %s" % (i, e))
    for mi, mesh in enumerate(gltf.get("meshes", [])):
        ziele = None
        for pi, prim in enumerate(mesh.get("primitives", [])):
            attr = prim.get("attributes", {})
            if "POSITION" not in attr:
                bef.append("Mesh %d/%d ohne POSITION" % (mi, pi))
                continue
            pacc = gltf["accessors"][attr["POSITION"]]
            if "min" not in pacc or "max" not in pacc:
                bef.append("Mesh %d/%d: POSITION ohne min/max (Pflicht in glTF)" % (mi, pi))
            for name, a in attr.items():
                if a >= n_acc or gltf["accessors"][a]["count"] != pacc["count"]:
                    bef.append("Mesh %d/%d: %s passt nicht zu POSITION" % (mi, pi, name))
            t = prim.get("targets", [])
            if ziele is None:
                ziele = len(t)
            elif len(t) != ziele:
                bef.append("Mesh %d: Primitive mit %d statt %d Morph-Zielen"
                           % (mi, len(t), ziele))
            for ti, ziel in enumerate(t):
                a = ziel.get("POSITION")
                if a is None or a >= n_acc or gltf["accessors"][a]["count"] != pacc["count"]:
                    bef.append("Mesh %d/%d: Morph-Ziel %d passt nicht zu POSITION"
                               % (mi, pi, ti))
            gel, gew = attr.get("JOINTS_0"), attr.get("WEIGHTS_0")
            if gel is not None and gew is not None and gel < n_acc and gew < n_acc:
                bef.extend(_gewichte_pruefen(gltf, binaer, gel, gew, "Mesh %d/%d" % (mi, pi)))
            idx = prim.get("indices")
            if idx is not None and idx < n_acc:
                try:
                    hoechst = max(v[0] for v in zugriff_lesen(gltf, binaer, idx))
                except (ValueError, KeyError, IndexError):
                    hoechst = -1
                if hoechst >= pacc["count"]:
                    bef.append("Mesh %d/%d: Index %d ueber %d Ecken"
                               % (mi, pi, hoechst, pacc["count"]))
    for si, skin in enumerate(gltf.get("skins", [])):
        gel = skin.get("joints", [])
        if any(j >= len(knoten) for j in gel):
            bef.append("Skin %d: Gelenk ausserhalb der Knotenliste" % si)
        ibm = skin.get("inverseBindMatrices")
        if ibm is not None and (ibm >= n_acc or gltf["accessors"][ibm]["count"] != len(gel)):
            bef.append("Skin %d: inverseBindMatrices passen nicht zu %d Gelenken"
                       % (si, len(gel)))
    if "VRMC_vrm" not in gltf.get("extensionsUsed", []):
        bef.append("VRMC_vrm fehlt in extensionsUsed")
    vrm = gltf.get("extensions", {}).get("VRMC_vrm")
    if not isinstance(vrm, dict):
        bef.append("keine VRMC_vrm-Erweiterung")
        return bef
    if vrm.get("specVersion") != "1.0":
        bef.append("VRMC_vrm.specVersion ist %r, erwartet '1.0'" % vrm.get("specVersion"))
    meta = vrm.get("meta", {})
    for feld in ("name", "licenseUrl"):
        if not meta.get(feld):
            bef.append("meta.%s fehlt (Pflicht in VRM 1.0)" % feld)
    if not meta.get("authors"):
        bef.append("meta.authors fehlt oder ist leer (Pflicht in VRM 1.0)")
    knochen = vrm.get("humanoid", {}).get("humanBones", {})
    for k in PFLICHT_KNOCHEN:
        if k not in knochen:
            bef.append("Pflichtknochen %s fehlt" % k)
    benutzt = {}
    for name, eintrag in knochen.items():
        n = eintrag.get("node")
        if not isinstance(n, int) or not 0 <= n < len(knoten):
            bef.append("Knochen %s zeigt auf keinen Knoten (%r)" % (name, n))
            continue
        if n in benutzt:
            bef.append("Knoten %d ist zugleich %s und %s" % (n, benutzt[n], name))
        benutzt[n] = name
    eltern = _vorfahren(gltf)
    for kind, soll in ELTERN.items():
        if kind not in knochen or not isinstance(knochen[kind].get("node"), int):
            continue
        soll = (soll,) if isinstance(soll, str) else soll
        vorhanden = [s for s in soll if s in knochen]
        if not vorhanden:
            continue
        erwartet = vorhanden[0]
        n, gefunden = knochen[kind]["node"], None
        while n in eltern:
            n = eltern[n]
            if n in benutzt:
                gefunden = benutzt[n]
                break
        if gefunden != erwartet:
            bef.append("Knochen %s haengt an %s, erwartet %s" % (kind, gefunden, erwartet))
    preset = vrm.get("expressions", {}).get("preset", {})
    meshes = gltf.get("meshes", [])
    for a in AUSDRUECKE:
        if a not in preset:
            bef.append("Ausdruck %s fehlt" % a)
    for a, e in preset.items():
        for b in e.get("morphTargetBinds", []):
            n = b.get("node")
            if not isinstance(n, int) or not 0 <= n < len(knoten) or "mesh" not in knoten[n]:
                bef.append("Ausdruck %s bindet Knoten %r ohne Mesh" % (a, n))
                continue
            prims = meshes[knoten[n]["mesh"]].get("primitives", [])
            ziele = len(prims[0].get("targets", [])) if prims else 0
            if not 0 <= b.get("index", -1) < ziele:
                bef.append("Ausdruck %s: Morph-Ziel %r gibt es nicht (%d vorhanden)"
                           % (a, b.get("index"), ziele))
            if not 0.0 <= float(b.get("weight", -1)) <= 1.0:
                bef.append("Ausdruck %s: Gewicht %r ausserhalb 0..1" % (a, b.get("weight")))
    return bef


def kurzbefund(daten):
    """Eine Zeile fuer Log und Deck: Name, Ecken, Knochen, Ausdruecke."""
    gltf, binaer = lesen(daten)
    vrm = gltf.get("extensions", {}).get("VRMC_vrm", {})
    ecken = 0
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            ecken += gltf["accessors"][prim["attributes"]["POSITION"]]["count"]
    return "%s · VRM %s · %d Ecken · %d Knochen · %d Ausdruecke · %d KB" % (
        vrm.get("meta", {}).get("name", "?"), vrm.get("specVersion", "?"), ecken,
        len(vrm.get("humanoid", {}).get("humanBones", {})),
        len(vrm.get("expressions", {}).get("preset", {})), len(daten) // 1024)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("Aufruf: python3 tools/vrm.py datei.vrm")
        return 2
    with open(argv[0], "rb") as f:
        daten = f.read()
    bef = pruefen(daten)
    if bef:
        for b in bef:
            print("  ✗ " + b)
        return 1
    print("  ✓ " + kurzbefund(daten))
    return 0


if __name__ == "__main__":
    sys.exit(main())
