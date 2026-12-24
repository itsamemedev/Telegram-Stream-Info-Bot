"""nc.updatetext — was /update in Telegram sagt (v5.33-W21).

Stand und Ergebnis der Update-Funktion als HTML-Nachricht. Rechnet nichts
selbst; die Angaben kommen aus nc.updater.check() und run_update().
"""

import html

from nc import i18n as _i18n
from nc import probestart as _probestart
from nc import updater as _updater

ZEILEN = 8                  # so viele Aenderungen passen in eine Nachricht


def _e(wert):
    return html.escape(str(wert or ""))


def _t(text, **werte):
    return _i18n.t(text, **{k: _e(v) for k, v in werte.items()})


def _ci(ci):
    lage = (ci or {}).get("lage")
    if lage == _updater.CI_GRUEN:
        return _t("🟢 Prüfungen bei GitHub: bestanden")
    if lage == _updater.CI_LAEUFT:
        return _t("🟡 Prüfungen bei GitHub: laufen noch")
    if lage == _updater.CI_ROT:
        return _t("🔴 Prüfungen bei GitHub: fehlgeschlagen ({welche})",
                  welche=", ".join(ci["fehlgeschlagen"]))
    return ""


def _probe(probe):
    lage = (probe or {}).get("lage")
    if lage == _probestart.BESTANDEN:
        return _t("🟢 Probestart: bestanden")
    if lage == _probestart.OFFEN:
        return _t("🟡 Probestart: nicht möglich.") + " " + _e(_i18n.t(probe["text"]))
    return ""


def _pakete(probe):
    p = (probe or {}).get("pakete") or {}
    namen = (p.get("fehlt") or []) + (p.get("zu_alt") or [])
    if not namen:
        return []
    return ["", _t("📦 Der neue Stand braucht: {pakete}", pakete=", ".join(namen)),
            "<code>%s</code>" % _e(p.get("befehl"))]


def stand(c, version):
    """Antwort auf /update ohne Argument."""
    loc = c.get("local") or {}
    z = ["🧩 <b>NIGHTCRAWLER v%s</b> · Update" % _e(version), "",
         _t("• Stand hier: <code>{stand}</code>", stand=loc.get("short") or _t("unbekannt"))]
    if c.get("teilweise"):
        z.append(_t("⚠️ Die letzte Aktualisierung ist unvollständig, {zahl} Datei(en) fehlen.",
                    zahl=len(c.get("fehlgeschlagen") or [])))
    if not c.get("ok"):
        z.append(_t("• Repo: {fehler}", fehler=c.get("error")))
    else:
        rem = c.get("remote") or {}
        z.append("• Repo: <code>%s</code> · %s" % (_e(rem.get("short")), _e((rem.get("date") or "")[:10])))
        if c.get("update_available"):
            z += ["", _t("🔔 <b>Neuer Stand verfügbar</b>")]
            neu = c.get("neu")
            for a in (neu or [])[:ZEILEN]:
                z.append("• %s" % _e(a["message"][:160]))
            if neu and len(neu) > ZEILEN:
                z.append(_t("… und {zahl} weitere", zahl=len(neu) - ZEILEN))
            if not neu and rem.get("message"):
                z.append("• %s" % _e(rem["message"][:160]))
            if _ci(c.get("ci")):
                z += ["", _ci(c["ci"])]
        elif c.get("local_known"):
            z += ["", _t("✅ Alles aktuell.")]
        else:
            z += ["", _t("❔ Vergleich unsicher, /update pruefen rechnet es durch.")]
    z += ["", _t("/update pruefen: Trockenlauf mit Probestart"),
          _t("/update jetzt: einspielen"), _t("/update zurueck: einen Schritt zurück")]
    return "\n".join(z)


def _neustart(befehl, laeuft):
    """Der Schluss jeder Antwort, die einen Neustart braucht. `laeuft` ist der
    Satz aus nc.neustart.laufend: was er unterbricht und was damit passiert."""
    return ["", _t("⚠️ <b>Neustart nötig</b>"), "<code>%s</code>" % _e(befehl)] + (
        ["", _e(laeuft)] if laeuft else [])


def ergebnis(r, dry, neustart, laeuft=""):
    """Antwort nach einem Lauf. `neustart` ist der Befehl dafuer."""
    sperre = r.get("sperre")
    if not r.get("ok") and not r.get("written"):
        z = ["❌ <b>%s</b>" % _e(_i18n.t(r.get("error") or r.get("summary") or "?"))]
    elif dry:
        z = [_t("🔄 <b>Trockenlauf</b>, nichts geschrieben")]
    elif r.get("failed"):
        z = [_t("⚠️ <b>Unvollständig eingespielt</b>, nicht geschrieben:")]
        z += ["• %s: %s" % (_e(f["file"]), _e(f["error"])) for f in r["failed"][:ZEILEN]]
    elif not r.get("written"):
        z = [_t("✅ Alles aktuell.")]
    else:
        z = [_t("✅ <b>Update eingespielt</b>")]
    if sperre and dry:
        z += ["", "❌ <b>%s</b>" % _e(_i18n.t(sperre["text"]))]
    if sperre and sperre["detail"]:
        z.append("<code>%s</code>" % _e(sperre["detail"][:600]))
    if r.get("unveraendert"):
        z.append(_e(_i18n.t(_updater.NICHTS)))
    plan = r.get("plan") or {}
    if plan.get("count"):
        z += ["", _t("• neu: {neu}, geändert: {geaendert}", neu=len(plan["new"]),
                     geaendert=len(plan["changed"]))]
    z += [x for x in (_ci(r.get("ci")), _probe(r.get("probe"))) if x]
    z += _pakete(r.get("probe"))
    if sperre and not r.get("written"):
        z += ["", _t("Trotzdem einspielen: /update jetzt trotzdem")]
    if r.get("backup"):
        z.append(_t("• Backup: <code>{name}</code>", name=r["backup"]))
    if r.get("restart_needed"):
        z += _neustart(neustart, laeuft)
    return "\n".join(z)


def zurueck(r, neustart, laeuft=""):
    """Antwort auf /update zurueck."""
    if not r.get("ok"):
        z = ["❌ %s" % _e(_i18n.t(r.get("error") or r.get("summary") or "?"))]
        z += ["• %s" % _e(f) for f in (r.get("failed") or [])[:ZEILEN]]
        if r.get("unveraendert"):
            z.append(_e(_i18n.t(_updater.NICHTS)))
        return "\n".join(z)
    return "\n".join([_t("↩️ <b>{zahl} Datei(en) zurückgespielt</b>", zahl=r["restored"]),
                      _t("• Backup: <code>{name}</code>", name=r["backup"])]
                     + _neustart(neustart, laeuft))
