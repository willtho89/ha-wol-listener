# Änderungsprotokoll

## Unveröffentlicht

- WOL Listener hat ein eigenes Symbol für Home Assistant ab 2026.3. Beide Anleitungen erklären den Weg vom Download bis zum ersten Ereignis.
- Die Einrichtung importiert einen auch unter Home Assistant 2024.1 verfügbaren Ergebnistyp. Fehlermeldungen für ungültige MAC-Adressen und doppelte Einträge liegen an den vorgesehenen Übersetzungsschlüsseln.
- Die CI prüft drei Home-Assistant-Versionen, UDP-Empfang über Loopback, Konfiguration, Fehlerfälle und Paketinhalt. Sie stellt ein Installationsarchiv mit Prüfsumme zur Prüfung bereit.
- Ereignisname, Datenfelder, Standardwerte und gespeicherte Einträge bleiben unverändert.

## [0.1.0](https://github.com/willtho89/ha-wol-listener/releases/tag/v0.1.0) · 27.12.2026

Erste Veröffentlichung mit lokalem UDP-Empfang, Filter für die Ziel-MAC,
konfigurierbarer Wiederholungsunterdrückung und dem Ereignis `wol_packet_received`.
Einrichtung über die Oberfläche auf Deutsch oder Englisch.
