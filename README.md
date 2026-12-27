# WOL Listener

Diese Home-Assistant-Integration empfängt Wake-on-LAN-Magic-Packets über UDP und löst bei passender Ziel-MAC das Ereignis `wol_packet_received` aus.

Im hier beschriebenen Aufbau sendet der **Punktfunk-Client** das Magic Packet. Die Ziel-MAC im Paket gehört zur **Netzwerkkarte des aufzuweckenden PCs**. Home Assistant muss das Paket auf dem eingestellten UDP-Port empfangen können. WOL Listener prüft die Paketstruktur und die Ziel-MAC. JetKVM kann bei Bedarf als Aktor in einer separaten Automation dienen. Für den Empfang ist JetKVM nicht erforderlich.

In this setup the **Punktfunk client** sends the magic packet. Configure the **network adapter MAC of the PC to wake**. Home Assistant must receive the packet on the configured UDP port. WOL Listener checks its structure and target MAC. JetKVM is an optional actuator in a separate automation.

## Installation (DE)

WOL Listener ist eine benutzerdefinierte Integration für Home Assistant. Für eine reproduzierbare Installation die [GitHub-Releases](https://github.com/willtho89/ha-wol-listener/releases) öffnen und den Quellcode der gewünschten Version als ZIP herunterladen. Solange es kein Release gibt, ist der [geprüfte Quellstand für 0.1.0](https://github.com/willtho89/ha-wol-listener/archive/c0673308131c15446fa717e00c43660440a6c2d7.zip) fest referenziert.

1. ZIP entpacken und die Version in `custom_components/wol_listener/manifest.json` prüfen.
2. Bestehenden Integrationsordner außerhalb von `custom_components` sichern. Nur den Ordner `wol_listener` aus `custom_components` nach `/config/custom_components/wol_listener` kopieren. Die Datei `manifest.json` muss direkt darin liegen.
3. Home Assistant neu starten. Bei Erstinstallation unter Einstellungen → Geräte & Dienste → Integration hinzufügen → WOL Listener die Ziel-MAC, den UDP-Port und die Unterdrückungsdauer eintragen. Für Updates den bestehenden Eintrag beibehalten.

Optional nach Veröffentlichung über HACS → ⋮ → Benutzerdefinierte Repositories die URL `https://github.com/willtho89/ha-wol-listener` als **Integration** hinzufügen, WOL Listener herunterladen und Schritt 3 ausführen. Ohne Release verwendet HACS den Standardbranch. Nur eine Installationsmethode gleichzeitig verwenden.

## Installation (EN)

Download the source ZIP for a specific [GitHub release](https://github.com/willtho89/ha-wol-listener/releases). Until a release exists, use the [pinned 0.1.0 source](https://github.com/willtho89/ha-wol-listener/archive/c0673308131c15446fa717e00c43660440a6c2d7.zip).

1. Extract the archive and check the version in `custom_components/wol_listener/manifest.json`.
2. Back up any existing installation outside `custom_components`. Copy only the `wol_listener` directory from `custom_components` to `/config/custom_components/wol_listener`. The manifest must be directly inside that directory.
3. Restart Home Assistant. For a new installation, open Settings → Devices & services → Add integration → WOL Listener and configure the target MAC, UDP port and suppression interval. Keep the existing entry when upgrading.

Once public, you can also open HACS → ⋮ → Custom repositories, add `https://github.com/willtho89/ha-wol-listener` as an **Integration**, download WOL Listener and follow step 3. Without a release HACS uses the default branch. Use only one installation method at a time.

## Empfang passiv prüfen / Verify reception

1. In Home Assistant unter Entwicklerwerkzeuge → Ereignisse auf `wol_packet_received` lauschen.
2. Beim nächsten regulären Aufweckversuch über Punktfunk prüfen, ob das Ereignis erscheint. Dazu ist keine zusätzliche Automation nötig.
3. `mac_address` bezeichnet die Ziel-MAC im Paket, `port` den lokalen UDP-Port und `source` die Absenderadresse samt Quellport. Beim Teilen eines Protokolls diese Daten unkenntlich machen.

In Home Assistant, open Developer Tools → Events and listen for `wol_packet_received` during the next normal wake request from Punktfunk. No automation is needed. The event reports the target MAC, local UDP port and sender address. Redact these values before sharing logs.

## Netzwerk und Sicherheit

- Den UDP-Port passend zum Sender wählen. Standard ist 9. Broadcasts passieren Subnetzgrenzen in der Regel nicht.
- WOL Listener prüft auf sechs Bytes mit dem Wert `0xFF` und 16 Wiederholungen der Ziel-MAC. Weitere Treffer für dieselbe MAC werden standardmäßig 120 Sekunden unterdrückt. Bei 0 Sekunden wird jeder Treffer gemeldet.
- Wake-on-LAN authentifiziert den Absender nicht. Ein Empfangsereignis belegt weder die Identität des Senders noch den Betriebszustand des PCs. Die Integration selbst sendet keine Magic Packets.

## Tests und CI

Die Tests laden die Parser- und Unterdrückungsfunktionen direkt aus `parser.py`. Sie benötigen keine Home-Assistant-Installation. Die CI führt sie mit Python 3.11 und 3.12 aus.

```bash
python -m pip install pytest
python -m pytest tests -v
```
