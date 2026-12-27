# Release guide

## Release notes for v0.2.0

### WOL Listener — from setup to your first notification

The new guide shows how to verify a wake request and turn it into a notification.
This release requires Home Assistant 2026.9.0 or newer for built-in Probatio
validation. Setup is available in English and German, including messages for
invalid addresses and duplicate entries. Each entry now owns its UDP listener.
Existing entries and event fields stay the same.

**Upgrade** · Update through HACS or back up the old integration directory,
check the installation ZIP against SHA256SUMS and extract it into `/config/`.
For a clean manual update, move the previous folder outside `custom_components`
first. Restart Home Assistant.

**Verify** · Listen for `wol_packet_received` in Developer Tools during a normal
wake request. This confirms reception only. Keep the UDP port private.

**Rollback** · Restore the backup and restart Home Assistant. [v0.1.0](https://github.com/willtho89/ha-wol-listener/releases/tag/v0.1.0)
has a known setup import issue on Home Assistant 2024.1.

## Maintainer checklist

1. Check stable Home Assistant releases and deprecations. Align the HACS minimum,
   CI matrix and documentation. Verify both UI languages. Review changes since the last tag. Bump the manifest version, date the
   changelog and update the release notes with user impact, compatibility, known issues,
   upgrade, verification and rollback steps. Submit the changes for review.
2. After merge, verify all CI jobs on the exact main commit. In a test instance,
   check installation, setup, packet reception, suppression and unload.
3. Extract that run’s preview artifact. Run `sha256sum -c SHA256SUMS` inside it.
   Compare the digest with a clean `python3 scripts/package.py` build from the
   same commit. Check that the inner ZIP starts at `custom_components/wol_listener/`.
4. Check for existing tags, releases and active publishing jobs. Stop on any
   mismatch or duplicate. Once approved, tag the verified commit with
   `v<manifest version>`. Attach the installation ZIP and SHA256SUMS to a draft
   release. Include the version, commit link, digest and comparison link.
5. Publish only after approval. Verify the tag target and checksum of the
   downloaded asset. Never replace published assets. CI only stages previews.
