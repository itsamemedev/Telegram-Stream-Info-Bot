"""nc.tcpmessung — was von einer TCP-Verbindung wirklich ankommt.

v5.35-W23. Der Sender schreibt an Kick, Twitch und YouTube ueber den
`fifo`-Muxer (nc/restream_targets.py). Seither blockiert ein klemmendes Ziel
den Encoder nicht mehr — und damit sagt auch `-progress` nichts mehr darueber:
Bild und Laufzeit wachsen weiter, waehrend auf der Leitung nichts ankommt.
ffmpeg selbst merkt es erst, wenn der Sendepuffer des Kernels voll ist und das
Zeitlimit abgelaufen ist: gemessen 21 s nach dem Ausfall.

Der Kernel weiss es sofort. Ueber `sock_diag` (dieselbe Quelle wie `ss -ti`)
nennt er je Verbindung, wie viele Bytes die Gegenseite BESTAETIGT hat, wie viel
unterwegs haengt und wann zuletzt eine Bestaetigung kam. Gemessen: 1,4 ms je
Abfrage, ohne Sonderrechte, ohne Programmaufruf.

Alles hier ist reines Lesen. Fehlt die Schnittstelle (kein Linux, ein Kernel
ohne `tcp_diag`, ein Dienst mit eingeschraenkten Adressfamilien), wirft
`verbindungen()` einen OSError — der Aufrufer sagt das einmal und faellt auf
ffmpegs eigene Meldungen zurueck.
"""

import collections
import contextlib
import os
import socket
import struct

# linux/netlink.h, linux/sock_diag.h, linux/inet_diag.h
_NETLINK_SOCK_DIAG = 4
_SOCK_DIAG_BY_FAMILY = 20
_NLMSG_ERROR, _NLMSG_DONE = 2, 3
_NLM_F_ABFRAGE = 0x1 | 0x300                 # REQUEST | DUMP
_INET_DIAG_INFO = 2
_TCP = 6
_KOPF = 16                                   # struct nlmsghdr
_NACHRICHT = 72                              # struct inet_diag_msg
# Alle Zustaende ausser LISTEN (10) — ein Horcher sendet nichts.
_ZUSTAENDE = 0xFFF & ~(1 << 10)
STEHT = 1                                    # TCP_ESTABLISHED

# zustand: TCP-Zustand (1 = steht) · bestaetigt: Bytes, die die Gegenseite
# quittiert hat · stau: Bytes im Sendepuffer · ohne_ack_ms: Zeit seit der
# letzten Bestaetigung · empfangen: Bytes in der Gegenrichtung — daran ist ein
# Sendeweg von der Quelle zu unterscheiden, die derselbe Prozess liest
Verbindung = collections.namedtuple(
    "Verbindung", "inode zustand ip port bestaetigt stau ohne_ack_ms rtt_ms empfangen")


def _u32(b, ab):
    return struct.unpack_from("=I", b, ab)[0]


def zerlegen(m, familie):
    """Eine inet_diag-Antwort -> Verbindung, oder None: ein Socket im Auf- oder
    Abbau traegt kein tcp_info."""
    ip = socket.inet_ntop(familie, m[24:28] if familie == socket.AF_INET else m[24:40])
    if ip.startswith("::ffff:"):
        ip = ip[7:]                          # IPv4 ueber einen IPv6-Socket
    info, ab = None, _NACHRICHT
    while ab + 4 <= len(m):
        laenge, art = struct.unpack_from("=HH", m, ab)
        if laenge < 4:
            break
        if art == _INET_DIAG_INFO:
            info = m[ab + 4:ab + laenge]
        ab += (laenge + 3) & ~3
    if info is None:
        return None
    # bytes_acked und bytes_received stehen ab Kernel 4.1 bei 120 und 128. Eine
    # geratene Null hiesse „kommt nichts an".
    if len(info) < 136:
        raise OSError("der Kernel nennt keine bestaetigten Bytes (aelter als 4.1)")
    return Verbindung(inode=_u32(m, 68), zustand=m[1], ip=ip,
                      port=struct.unpack_from(">H", m, 6)[0],
                      bestaetigt=struct.unpack_from("=Q", info, 120)[0],
                      stau=_u32(m, 60), ohne_ack_ms=_u32(info, 56),
                      rtt_ms=round(_u32(info, 68) / 1000.0, 1),
                      empfangen=struct.unpack_from("=Q", info, 128)[0])


def _abfragen(familie):
    s = socket.socket(socket.AF_NETLINK, socket.SOCK_DGRAM, _NETLINK_SOCK_DIAG)
    try:
        s.settimeout(2.0)
        frage = struct.pack("=BBBxI", familie, _TCP, 1 << (_INET_DIAG_INFO - 1),
                            _ZUSTAENDE) + b"\0" * 48
        s.sendto(struct.pack("=IHHII", _KOPF + len(frage), _SOCK_DIAG_BY_FAMILY,
                             _NLM_F_ABFRAGE, 1, 0) + frage, (0, 0))
        while True:
            daten, ab = s.recv(1 << 17), 0
            while ab + _KOPF <= len(daten):
                laenge, art = struct.unpack_from("=IH", daten, ab)
                if art == _NLMSG_DONE:
                    return
                if art == _NLMSG_ERROR:
                    nr = -struct.unpack_from("=i", daten, ab + _KOPF)[0]
                    raise OSError(nr, os.strerror(nr) if nr > 0 else "netlink")
                if laenge < _KOPF + _NACHRICHT:
                    raise OSError("netlink: verstuemmelte Antwort")
                yield daten[ab + _KOPF:ab + laenge]
                ab += (laenge + 3) & ~3
    finally:
        s.close()


def _oder(weg, was, *a):
    """`was(*a)`, oder None, wenn es das im selben Augenblick nicht mehr gibt."""
    with contextlib.suppress(weg, ProcessLookupError):
        return was(*a)


def inodes(pid):
    """Die Socket-Kennungen eines Prozesses. Beendet er sich gerade, ist die
    Menge leer — dann gibt es auch keine Verbindung mehr zu messen."""
    ordner = "/proc/%d/fd" % int(pid)
    # Beides endet jederzeit unter der Hand: der Prozess und jeder einzelne fd.
    ziele = _oder(FileNotFoundError, os.listdir, ordner) or ()
    ziele = [_oder(FileNotFoundError, os.readlink, "%s/%s" % (ordner, n)) or "" for n in ziele]
    return {int(z[8:-1]) for z in ziele if z.startswith("socket:[")}


def verbindungen(pids):
    """-> {pid: [Verbindung, …]} fuer jeden Prozess in `pids`.

    Wirft OSError, wenn die Schnittstelle fehlt oder verweigert."""
    if not hasattr(socket, "AF_NETLINK"):
        raise OSError("kein Linux — sock_diag gibt es hier nicht")
    je = {pid: inodes(pid) for pid in pids}
    raus = {pid: [] for pid in je}
    if not any(je.values()):
        return raus
    for familie in (socket.AF_INET, socket.AF_INET6):
        for m in _abfragen(familie):
            v = zerlegen(m, familie)
            if v is None:
                continue
            for pid, menge in je.items():
                if v.inode in menge:
                    raus[pid].append(v)
    return raus
