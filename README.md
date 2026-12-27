# ha-wol-listener

Eine schlanke [Home-Assistant](https://www.home-assistant.io/)-Custom-Integration (`wol_listener`), die per **UDP auf Wake-on-LAN-Magic-Packets** lauscht — z. B. vom JetKVM oder anderen Punktquellen — und daraus Automationen triggert.

Kein Zusatzdienst, kein Polling: ein asynchroner UDP-Listener, vollständige Magic-Packet-Prüfung (6 × `0xFF` + 16 × MAC-Adresse) und ein HA-Ereignis pro Packet.

## Features

- **UI-Konfiguration** (Config Flow): Ziel-MAC-Adresse, UDP-Port, Unterdrückungsdauer
- **Konfigurierbarer Port** — Standard **9**, Alternative **7** (z. B. für Punktquellen wie JetKVM)
- **Vollständige Prüfung** des binären Magic Packets statt naiver „enthält MAC“-Suche
- **Wiederholungs-Unterdrückung**: standardmäßig 120 s pro MAC (Punktquellen senden z. B. alle 6 s bis ~90 s); `0` = jedes Packet feuern
- **Sauberes Entladen**: Listener wird beim Entfernen der Integration geschlossen
- **Ereignis** `wol_packet_received` mit `mac_address`, `port` und `source`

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

## Ereignis in einer Automation nutzen

```yaml
automation:
  - alias: Rechencenter aufgewacht
    trigger:
      - platform: event
        event_type: wol_packet_received
        event_data:
          mac_address: "aa:bb:cc:dd:ee:ff"
    action:
      - service: notify.persistent_notification
        data:
          message: >-
            Magic Packet für {{ trigger.event.data.mac_address }}
            von {{ trigger.event.data.source }} empfangen.
```

## Netzwerkgrenzen & Sicherheit

- UDP-Broadcasts bleiben meist im Subnetz (VLAN-/Router-Grenzen beachten); der Listener bindet `0.0.0.0` auf dem konfigurierten Port.
- **Wake-on-LAN ist unauthentifiziert**: jedes Magic Packet mit passender MAC wird akzeptiert. Das ist für passive Auslöser üblich, aber kein Sicherheitsmerkmal.
- Die Integration **sendet** keine Packets — sie empfangt nur.

## Passive Prüfung (Beispiel)

Zum Testen ein Magic Packet von einem anderen Gerät schicken. Am einfachsten mit `wakeonlan`:

```bash
wakeonlan -p 7 aa:bb:cc:dd:ee:ff
```

Oder mit Python (nur Standardbibliothek), drei Packets im Sekundentakt:

```python
import socket, time

mac = bytes.fromhex("aabbccddeeff")
dgram = b"\xff" * 6 + mac * 16
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
for _ in range(3):
    sock.sendto(dgram, ("192.0.2.10", 7))  # Dokumentationsadresse durch die Ziel-IP des HA-Hosts ersetzen
    time.sleep(1)
```

Danach in HA: *EntwicklerTools → Ereignisse → `wol_packet_received`* beobachten.

## JetKVM: separates Beispiel (Platzhalter)

Der JetKVM sendet beim Ausschalten/Standby periodisch Magic Packets (alle ~6 s bis ~90 s). Damit der Automation-Trigger nicht pro Packet feuert, sind 120 s Unterdrückung sinnvoll — der Standard.

```yaml
automation:
  - alias: JetKVM — Beispiel mit Zustandsprüfung
    trigger:
      - platform: event
        event_type: wol_packet_received
        event_data:
          mac_address: "JETKVM-MAC-EINSETZEN"
    condition:
      - condition: state
        entity_id: sensor.example_power_state  # Platzhalter
        state: "<wert>"
    action:
      - service: script.example_action          # Platzhalter
```

> Hinweis: Ob der JetKVM zuverlässig online ist und der ATX-Netzteiler stabil „aus“ meldet, ist geräteabhängig — vorab mit dem Ereignis-Log prüfen (*EntwicklerTools → Events → wol_packet_received*).

## Tests & CI

```bash
python -m pytest tests -v
```

Die reinen Helfer (`parser.py`: Magic-Packet-Prüfung, Unterdrückung) sind ohne Home-Assistant-Abhängigkeiten getestet; die GitHub-Action `.github/workflows/ci.yml` fährt sie auf Python 3.11 und 3.12.
