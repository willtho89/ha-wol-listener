# Changelog

## Unreleased

- Added local icons for Home Assistant 2026.3 and later, a setup guide, a sample event and a notification automation.
- Fixed the configuration flow import on Home Assistant 2024.1 and corrected the error and duplicate-entry translation keys.
- Standardized documentation, setup labels and logs on English. The German UI translation is no longer bundled.
- Added configuration, error handling and loopback UDP tests, coverage checks, Hassfest and a reproducible installation ZIP with SHA-256.
- Existing entries, event fields, defaults and network behavior remain unchanged.

## [0.1.0](https://github.com/willtho89/ha-wol-listener/releases/tag/v0.1.0) · 2026-12-27

First release with local UDP reception, target MAC filtering, configurable
duplicate suppression and the `wol_packet_received` event.
