<p align="center">
  <img src="docs/wol-listener.svg" width="104" height="104" alt="">
</p>
<h1 align="center">WOL Listener</h1>
<p align="center">
  Turn Wake-on-LAN requests into Home Assistant events.
</p>
<p align="center">
  <a href="#install">Install</a> · <a href="#configure-and-verify">Configure</a> · <a href="#notification-example">Example</a> · <a href="#troubleshooting-and-safety">Troubleshooting</a>
</p>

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

```yaml
event_type: wol_packet_received
data:
  mac_address: "02:00:00:00:00:01"
  port: 9
  source: "('192.0.2.10', 54321)"
```

The source address and port identify the apparent sender. Treat both as untrusted.

## Notification example

Paste this into the YAML editor of a new automation. Replace the sample MAC with the exact value from your event, including its separators.

```yaml
alias: "Notify on a PC wake request"
trigger:
  - platform: event
    event_type: wol_packet_received
    event_data:
      mac_address: "02:00:00:00:00:01"
action:
  - service: persistent_notification.create
    data:
      title: "Wake-on-LAN"
      message: "A magic packet arrived for the PC."
```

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

## Development

[Changelog](CHANGELOG.md) · [Release process](docs/RELEASING.md) · [CI](https://github.com/willtho89/ha-wol-listener/actions/workflows/ci.yml)

Run in a fresh Python 3.11 virtual environment.

```bash
python -m pip install pytest pytest-cov homeassistant==2024.1.0
python -m pytest tests -v --cov=custom_components/wol_listener --cov-branch
python scripts/package.py
```

For parser tests alone, install pytest and run `python -m pytest tests/test_parser.py`.
The full suite also exercises configuration and loopback UDP. CI checks Python
3.11, 3.12 and 3.14, runs Hassfest and stages a preview ZIP with a SHA-256 checksum.

### CI warnings

Warnings raised by WOL Listener and its tests fail the suite. On Home Assistant
2026.12.3, CI also treats dependency warnings as errors. The 2024 compatibility
jobs retain upstream deprecation warnings from Home Assistant's HTTP application
and the ACME client stack. Keep these visible when reviewing successful runs.
