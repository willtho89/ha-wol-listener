"""Exercise the actual integration with a local event sink and no LAN traffic."""
import asyncio
import socket
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import probatio
import pytest

from custom_components.wol_listener import (
    _WolProtocol,
    async_setup_entry,
    async_unload_entry,
)
from custom_components.wol_listener.config_flow import WolListenerConfigFlow
from custom_components.wol_listener.parser import Suppressor, mac_bytes

MAC = "02:00:00:00:00:01"
TARGET = mac_bytes(MAC)
PACKET = b"\xff" * 6 + TARGET * 16


def test_protocol_filters_and_reports(caplog):
    hass = Mock()
    protocol = _WolProtocol(hass, TARGET, MAC, Suppressor(120), 9)
    addr = ("192.0.2.10", 54321)
    for payload in (PACKET[:-1], PACKET, PACKET):
        protocol.datagram_received(payload, addr)
    hass.bus.async_fire.assert_called_once_with(
        "wol_packet_received", {"mac_address": MAC, "port": 9, "source": str(addr)}
    )
    protocol.error_received(OSError("test error"))
    assert "test error" in caplog.text


def test_loopback_and_unload():
    async def exercise():
        received = asyncio.Queue()
        hass = SimpleNamespace(
            data={}, bus=SimpleNamespace(async_fire=lambda *args: received.put_nowait(args))
        )
        entry = SimpleNamespace(entry_id="test", data={"mac_address": MAC, "port": 0})
        loop = asyncio.get_running_loop()
        create = loop.create_datagram_endpoint

        async def local_only(factory, *, local_addr, allow_broadcast):
            assert local_addr == ("0.0.0.0", 0) and allow_broadcast
            return await create(factory, local_addr=("127.0.0.1", 0))

        with patch.object(loop, "create_datagram_endpoint", local_only):
            assert await async_setup_entry(hass, entry)
        transport = entry.runtime_data
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
                sender.sendto(PACKET, transport.get_extra_info("sockname"))
                event, data = await asyncio.wait_for(received.get(), 3)
                assert event == "wol_packet_received"
                assert data["mac_address"] == MAC
        finally:
            assert await async_unload_entry(hass, entry)
        assert transport.is_closing()
        assert entry.runtime_data is None
        assert not hass.data
        assert await async_unload_entry(hass, entry)

    asyncio.run(exercise())


def test_bind_failure_leaves_no_entry():
    async def exercise():
        hass = SimpleNamespace(data={})
        entry = SimpleNamespace(entry_id="test", data={"mac_address": MAC})
        with patch.object(
            asyncio.get_running_loop(), "create_datagram_endpoint",
            side_effect=OSError("busy"),
        ) as bind:
            with pytest.raises(OSError, match="busy"):
                await async_setup_entry(hass, entry)
            assert bind.call_args.kwargs["local_addr"] == ("0.0.0.0", 9)
            assert not hass.data
            assert not hasattr(entry, "runtime_data")

    asyncio.run(exercise())


def test_config_flow():
    async def exercise():
        flow = WolListenerConfigFlow()
        flow.async_set_unique_id = AsyncMock()
        flow._abort_if_unique_id_configured = Mock()
        flow.async_show_form = Mock(side_effect=lambda **kwargs: kwargs)
        flow.async_create_entry = Mock(side_effect=lambda **kwargs: kwargs)
        form = await flow.async_step_user()
        schema = form["data_schema"]
        defaults = schema({"mac_address": MAC})
        assert defaults == {"mac_address": MAC, "port": 9, "suppress_seconds": 120}
        for port in (0, 65536):
            with pytest.raises(probatio.Invalid):
                schema(dict(defaults, port=port))
        with pytest.raises(probatio.Invalid):
            schema(dict(defaults, suppress_seconds=-1))
        invalid = await flow.async_step_user(dict(defaults, mac_address="invalid"))
        assert invalid["errors"] == {"base": "invalid_mac"}
        flow.async_set_unique_id.assert_not_awaited()
        for port in (1, 65535):
            values = schema(dict(defaults, mac_address=" AA-BB-CC-DD-EE-FF ", port=port,
                                 suppress_seconds=0))
            result = await flow.async_step_user(values)
            expected = dict(values, mac_address="aa-bb-cc-dd-ee-ff")
            assert result["data"] == expected
            flow.async_set_unique_id.assert_awaited_with(f"aa-bb-cc-dd-ee-ff:{port}")
            flow._abort_if_unique_id_configured.assert_called_with(updates=expected)

    asyncio.run(exercise())
