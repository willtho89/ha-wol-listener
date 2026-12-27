# Changelog

## [0.2.0](https://github.com/willtho89/ha-wol-listener/releases/tag/v0.2.0) · 2026-12-27

- Added local Home Assistant icons, a setup guide, a sample event and a notification automation.
- **Minimum Home Assistant version raised to 2026.9.0.** The configuration flow uses Probatio directly and each entry stores its own UDP transport in runtime data.
- For older Home Assistant versions, see [v0.1.0](https://github.com/willtho89/ha-wol-listener/releases/tag/v0.1.0). That release has a known setup import issue on 2024.1.
- Corrected validation messages and retained English and German setup translations. CI checks both languages inside the ZIP and treats warnings as errors on every supported test target.
- Added configuration, error handling and loopback UDP tests, coverage checks, Hassfest and a reproducible installation ZIP with SHA-256.
- Existing entries, event fields, defaults and network behavior remain unchanged.

## [0.1.0](https://github.com/willtho89/ha-wol-listener/releases/tag/v0.1.0) · 2026-12-27

First release with local UDP reception, target MAC filtering, configurable
duplicate suppression and the `wol_packet_received` event.
