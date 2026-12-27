<p align="center">
  <img src="docs/wol-listener.svg" width="104" height="104" alt="">
</p>
<h1 align="center">WOL Listener</h1>
<p align="center">
  Wake-on-LAN-Anfragen als Ereignisse in Home Assistant empfangen.
</p>
<p align="center">
  <a href="#installation">Installation</a> ·
  <a href="#empfang-prüfen">Empfang prüfen</a> ·
  <a href="#fehlersuche">Fehlersuche</a> ·
  <a href="docs/README.en.md">English guide</a>
</p>

Wenn ein Magic Packet für deinen PC bei Home Assistant ankommt, löst WOL Listener
`wol_packet_received` aus. So kannst du zum Beispiel eine Benachrichtigung anzeigen,
auch wenn der PC selbst noch nicht erreichbar ist.

**Was du brauchst** · Die MAC-Adresse der Netzwerkkarte des Ziel-PCs und den UDP-Port
des Senders. Home Assistant muss das Paket ebenfalls empfangen können.
Ein Punktfunk-Client kann es senden. JetKVM ist nur nötig, wenn du es in einer
eigenen Automation als Aktor einsetzen möchtest.

## Installation

Wähle einen der beiden Wege. Sichere bei einem Update zuerst die bisherige
Integration außerhalb von `custom_components` und behalte den vorhandenen Eintrag.

| Weg | Schritte |
| --- | --- |
| HACS | Unter **HACS → ⋮ → Benutzerdefinierte Repositories** die URL `https://github.com/willtho89/ha-wol-listener` als **Integration** hinzufügen. Anschließend **WOL Listener** herunterladen. |
| Manuell | Unter [Releases](https://github.com/willtho89/ha-wol-listener/releases) das Installationspaket `wol_listener-<Version>.zip` wählen. SHA-256 mit der Angabe im Release vergleichen und das Paket direkt nach `/config/` entpacken. |

Beim manuellen Einbau muss die Datei `/config/custom_components/wol_listener/manifest.json`
direkt an dieser Stelle liegen. Das automatisch erzeugte GitHub-Quellarchiv hat eine andere Ordnerstruktur.

**Home Assistant neu starten.** Bei der ersten Einrichtung unter
**Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **WOL Listener** suchen.

## Konfiguration

| Feld | Beispiel | Bedeutung |
| --- | --- | --- |
| Ziel-MAC | `02:00:00:00:00:01` | Netzwerkkarte des aufzuweckenden PCs. Doppelpunkte oder Bindestriche sind möglich. |
| UDP-Port | `9` | Standardwert 9. Wähle denselben Port wie am Sender (1–65535). |
| Wiederholungen unterdrücken | `120` | Sekunden ab dem letzten gemeldeten Treffer. Standardwert 120. Mit 0 wird jeder Treffer gemeldet. |

Sendet ein Client alle sechs Sekunden, erscheint sofort das erste Ereignis.
Beim Standardwert kann das nächste frühestens nach 120 Sekunden erscheinen.
Verworfene Pakete verlängern die Wartezeit nicht.

## Empfang prüfen

1. Unter **Entwicklerwerkzeuge → Ereignisse** auf `wol_packet_received` lauschen.
2. Beim nächsten regulären Aufweckversuch prüfen, ob ein Ereignis erscheint. Eine Automation ist dafür nicht nötig.
3. Die Ereignisdaten mit der Konfiguration vergleichen. So sieht ein Beispiel mit fiktiven Adressen aus.

```yaml
event_type: wol_packet_received
data:
  mac_address: "02:00:00:00:00:01"
  port: 9
  source: "('192.0.2.10', 54321)"
```

`port` ist der lokale Empfangsport. `source` enthält Absender-IP und Quellport als
gemeinsamen Text. Die Ziel-MAC erscheint in Kleinbuchstaben mit dem bei der
Einrichtung gewählten Trennzeichen.

### Beispiel für eine Benachrichtigung

Öffne eine leere Automation im YAML-Editor und ersetze die Beispiel-MAC durch
den genauen Wert aus dem Ereignis. Die Automation zeigt nur eine Meldung in Home Assistant an.

```yaml
alias: "Aufweckversuch am PC melden"
trigger:
  - platform: event
    event_type: wol_packet_received
    event_data:
      mac_address: "02:00:00:00:00:01"
action:
  - service: persistent_notification.create
    data:
      title: "Wake-on-LAN"
      message: "Ein Magic Packet für den PC ist eingegangen."
```

## Sicherheit und Grenzen

- Der Listener empfängt UDP auf allen lokalen IPv4-Schnittstellen (`0.0.0.0`). Beschränke den Zugriff auf vertrauenswürdige Netze. Keine Portfreigabe ins Internet einrichten.
- Der Parser sucht im Datagramm nach sechs Bytes `0xFF` und 16 Wiederholungen der Ziel-MAC. Zusätzliche Bytes davor oder danach sind zulässig.
- Wake-on-LAN authentifiziert den Absender nicht. Nutze das Ereignis allein nicht zur Freigabe sicherheitskritischer Aktionen. Schwärze MAC, IP und Ports vor dem Teilen von Protokollen.
- Die Integration sendet selbst keine Magic Packets. Ein Treffer bestätigt nur den Empfang. Prüfe den Betriebszustand des PCs unabhängig, bevor eine Automation etwa einen Ein-/Ausschalter betätigt.

## Fehlersuche

| Symptom | Zuerst prüfen |
| --- | --- |
| Integration fehlt | Liegt das Manifest im richtigen Ordner? Wurde Home Assistant neu gestartet? |
| Listener startet nicht | Im Home-Assistant-Protokoll nach Bindefehlern suchen. Jeder Eintrag öffnet einen eigenen UDP-Port. Auch ein zweiter Eintrag auf demselben Port kann ihn blockieren. |
| PC wacht auf, Ereignis fehlt | Ziel-MAC und Port vergleichen. Ein Unicast nur an den PC erreicht Home Assistant meist nicht. Broadcasts bleiben meist im Subnetz. Bei Containern den Empfang im Container prüfen. |
| Nur das erste Paket erscheint | Unterdrückungsdauer abwarten. Bei 0 Sekunden wird jedes passende Paket gemeldet. |
| Ereignis erscheint, Automation bleibt still | `event_data.mac_address` einschließlich Trennzeichen mit dem empfangenen Wert vergleichen. |

Noch offen? Im [Fehlerbericht](https://github.com/willtho89/ha-wol-listener/issues/new)
helfen die Versionen von Home Assistant und WOL Listener, Installationsweg,
Netzaufbau und ein anonymisierter Protokollauszug.

## Entwicklung und Releases

[Änderungsprotokoll](CHANGELOG.md) · [Release-Ablauf](docs/RELEASING.md) · [CI](https://github.com/willtho89/ha-wol-listener/actions/workflows/ci.yml)

In einer frischen virtuellen Umgebung mit Python 3.11 ausführen.

```bash
python -m pip install pytest pytest-cov homeassistant==2024.1.0
python -m pytest tests -v --cov=custom_components/wol_listener --cov-branch
python scripts/package.py
```

Die reinen Parser-Tests laufen separat mit `python -m pytest tests/test_parser.py`
und benötigen nur pytest. Die vollständige Testsuite prüft zusätzlich die Einrichtung
und lokalen UDP-Empfang. Die CI testet mit Python 3.11, 3.12 und 3.14, führt
Hassfest aus und erstellt ein Vorschaupaket mit SHA-256. Die Version im Manifest
bleibt bis zur Release-Vorbereitung unverändert.
