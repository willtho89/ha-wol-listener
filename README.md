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

## Installation

### Über HACS (empfohlen)

1. HACS → ⋮ → *Custom repositories*
2. URL `https://github.com/willtho89/ha-wol-listener`, Kategorie *Integration*
3. *WOL Listener* installieren, Home Assistant neu starten
4. Einstellungen → Geräte & Dienste → *Integration hinzufügen* → **WOL Listener**; MAC-Adresse, Port und Unterdrückung eintragen

### Manuell

Den Ordner `custom_components/wol_listener` in das `config`-Verzeichnis von Home Assistant kopieren und neu starten.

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
    sock.sendto(dgram, ("192.168.1.50", 7))  # Ziel-IP des HA-Hosts
    time.sleep(1)
```

Danach in HA: *EntwicklerTools → Ereignisse → `wol_packet_received`* beobachten.

## JetKVM: separates Beispiel (Platzhalter)

Der JetKVM sendet beim Ausschalten/Standby periodisch Magic Packets (alle ~6 s bis ~90 s). Damit der Automation-Trigger nicht pro Packet feuert, sind 120 s Unterdrückung sinnvoll — der Standard.

```yaml
automation:
  - alias: JetKVM — PC wirklich aus (nur wenn PC online und ATX-Netzteiler stabil aus)
    trigger:
      - platform: event
        event_type: wol_packet_received
        event_data:
          mac_address: "JETKVM-MAC-EINSETZEN"
    condition:
      - condition: state
        entity_id: sensor.pc_stromverbrauch   # Platzhalter
        state: "<wert>"
    action:
      - service: script.pc_abschalten          # Platzhalter
```

> Hinweis: Ob der JetKVM zuverlässig online ist und der ATX-Netzteiler stabil „aus“ meldet, ist geräteabhängig — vorab mit dem Ereignis-Log prüfen (*EntwicklerTools → Events → wol_packet_received*).

## Tests & CI

```bash
python -m pytest tests -v
```

Die reinen Helfer (`parser.py`: Magic-Packet-Prüfung, Unterdrückung) sind ohne Home-Assistant-Abhängigkeiten getestet; die GitHub-Action `.github/workflows/ci.yml` fährt sie auf Python 3.11 und 3.12.
