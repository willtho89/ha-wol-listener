# WOL Listener for Home Assistant

[Deutsch](../README.md) · [Releases](https://github.com/willtho89/ha-wol-listener/releases)

WOL Listener fires `wol_packet_received` when Home Assistant receives a UDP
magic packet for the configured network adapter. You can use the event to
notify someone of a wake request. It does not confirm that the PC started.

## Install

Choose one method. Before upgrading, back up the old integration outside
`custom_components` and keep your existing configuration entry.

- **HACS** — Open **HACS → ⋮ → Custom repositories**, add
  `https://github.com/willtho89/ha-wol-listener` as an **Integration** and download **WOL Listener**.
- **Manual** — Download the `wol_listener-<version>.zip` installation asset from
  [Releases](https://github.com/willtho89/ha-wol-listener/releases).
  Verify its SHA-256 against the release notes and extract it into `/config/`.
  Check for `/config/custom_components/wol_listener/manifest.json`.
  GitHub's automatic source archive has a different layout.

Restart Home Assistant. For a new installation, open **Settings → Devices & services
→ Add integration → WOL Listener**.

## Configure and verify

1. Enter the **target PC's network adapter MAC**, such as `02:00:00:00:00:01`.
   A Punktfunk client can send the packet. JetKVM is optional for separate automations.
2. Match the sender's destination **UDP port** (1–65535, default 9).
3. Set **duplicate suppression** in seconds (default 120, zero reports every match).
   Ignored packets do not restart the timer.
4. In **Developer Tools → Events**, listen for `wol_packet_received` during the next
   normal wake request. No automation is required.

The event reports `mac_address` in lowercase with the configured separators,
the local `port` and a `source` string such as `('192.0.2.10', 54321)`.
Copy the exact MAC from the event into the
[notification example](../README.md#beispiel-für-eine-benachrichtigung).

## Troubleshooting and safety

- **No event** — Check the target MAC, port and suppression interval. A unicast
  addressed only to the PC may never reach Home Assistant. Broadcasts usually
  stay within a subnet. Check container networking where applicable.
- **Setup failed** — Check the logs for socket errors. Each entry binds its own
  socket on all IPv4 interfaces. Another listener may already occupy the port.
- **Trust boundary** — Keep the port private. The listener checks for six
  `0xFF` bytes followed by 16 copies of the target MAC anywhere in a datagram.
  It cannot authenticate senders and never sends wake packets. Avoid sensitive
  actions based on the event alone. Redact network details in [reports](https://github.com/willtho89/ha-wol-listener/issues/new).

[Changelog](../CHANGELOG.md) · [Release process](RELEASING.md)
