# Von der Änderung zum Release

## Entwurf für die nächste Version

**WOL Listener – einfachere Einrichtung und sichtbarer Paketempfang**

Die neue Anleitung führt vom Installationspaket zur ersten Benachrichtigung.
Ab Home Assistant 2026.3 erscheint das neue Symbol. Die Einrichtung lädt auch
mit dem Ergebnistyp der angegebenen Mindestversion. Bei einer fehlerhaften
MAC-Adresse stehen lokalisierte Hinweise zur Verfügung.

**Update** · Bestehende Einträge bleiben erhalten. Aktualisiere über HACS oder
sichere den bisherigen Ordner, prüfe die SHA-256 des Installationspakets und
entpacke es nach `/config/`. Starte Home Assistant neu. Prüfe unter
**Entwicklerwerkzeuge → Ereignisse** beim nächsten Aufweckversuch
`wol_packet_received`. Das Ereignis bestätigt keinen erfolgreichen Start des PCs.

**English** · This update adds a setup guide, local icons on Home Assistant
2026.3 and newer, and fixes the configuration import on the minimum supported
version. Keep existing entries. Upgrade via HACS or back up the old directory,
verify the installation ZIP against SHA256SUMS, extract into `/config/` and
restart. Listen for `wol_packet_received` on the next wake request.

**Rückweg** · Bei Problemen die gesicherte Version wiederherstellen und neu
starten. Bei einem Importfehler unter 2024.1 ist die alte Version selbst betroffen.

## Checkliste für jede Veröffentlichung

1. Änderungen seit dem letzten Tag prüfen. Nutzen, Kompatibilität, bekannte Grenzen,
   Update, Prüfung und Rückweg auf Deutsch und Englisch konkret beschreiben.
   Manifestversion erhöhen, Changelog datieren, diese Vorlage aktualisieren und
   alle Änderungen im PR prüfen lassen.
2. Nach dem Merge den exakten Commit auf `main` und alle CI-Jobs prüfen.
   Manuell in einer Testinstallation Einrichtung, Empfang, Wiederholungen und
   Entladen prüfen. Bei Abweichungen stoppen.
3. Das Vorschauartefakt dieses Laufs entpacken. Im Artefaktordner
   `sha256sum -c SHA256SUMS` ausführen. Gegen einen frischen Build mit
   `python3 scripts/package.py` aus demselben Commit vergleichen. Das innere
   Installations-ZIP enthält direkt `custom_components/wol_listener/`.
4. Tags, Releases und laufende Veröffentlichungen auf Duplikate prüfen.
   Nur bei freigegebenem Stand einen neuen Tag `v<Manifestversion>` am geprüften
   Commit und einen Release-Entwurf mit Installations-ZIP und `SHA256SUMS` anlegen.
   Version, Commit-Link, Prüfsumme und Link zum Vergleich mit dem Vorgänger ergänzen.
   Keine bestehenden Artefakte ersetzen.
5. Nach Freigabe veröffentlichen, Tag-Ziel und Download erneut prüfen und die
   SHA-256 des heruntergeladenen ZIP vergleichen. Die CI veröffentlicht selbst nichts.
