"""Exercise controller isolation with real HA platforms and two HTTP controllers."""

import asyncio
from copy import deepcopy
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from aiohttp import ThreadedResolver, web
import pytest
import pytest_asyncio

from homeassistant import loader
from homeassistant.auth import auth_manager_from_config
from homeassistant.config_entries import ConfigEntries, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry, entity_registry, frame
from homeassistant.setup import async_setup_component

pytestmark = pytest.mark.asyncio


class Resolver(ThreadedResolver):
    """Use the system resolver without incidental multicast discovery."""

    async def real_close(self):
        await super().close()


@pytest_asyncio.fixture
async def devices(tmp_path, unused_tcp_port, request, monkeypatch):
    """Configure two controllers with the same nickname through real config flows."""
    hass = HomeAssistant(str(tmp_path))
    loader.async_setup(hass)
    frame.async_setup(hass)
    device_registry.async_setup(hass)
    await device_registry.async_load(hass)
    hass.config_entries = ConfigEntries(hass, {})
    await hass.config_entries.async_initialize()
    await entity_registry.async_load(hass)
    hass.auth = await auth_manager_from_config(hass, [{"type": "homeassistant"}], [])
    controllers = []
    runners = []
    use_ssl = getattr(request, "param", False)
    if use_ssl:
        import ssl

        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import ec, rsa
        from test_advatek_tls import der, make_chain

        from custom_components.advatek_pixlite._client import _tls

        keys = (rsa.generate_private_key(65537, 2048), rsa.generate_private_key(65537, 2048), ec.generate_private_key(ec.SECP256R1()))
        trusted = None
    for index, model in enumerate(("A4-S", "E16-S")):
        count = 4 if index == 0 else 16
        mac = f"e0b6f500000{index + 1}"
        data = {
            "constant": {
                "dev": {
                    "prodFamilyName": "PixLite Mk3",
                    "prodName": f"PixLite {model} Mk3",
                    "macAddr": mac,
                    "pixPorts": count,
                    "auxPorts": 1,
                    "pwrOut": index == 0,
                    "pwrPixVolts": False,
                    "pwrBanksIn": 1 if index == 0 else 0,
                },
                "ver": {"fw": "3.15.0", "hw": "1.1"},
            },
            "config": {
                "pix": {"colorType": "RGB"},
                "auxPort": {"mode": ["DMX512Out"]},
                "operIf": {"colorRes": "16Bit", "pal": [[65535, 0, 0]]},
            },
            "status": {
                "mode": "live",
                "outInt": [
                    {"out": "Pix", "progPri": "Lo", "fc": [255, 255]},
                    {"out": "Aux:1", "progPri": "Lo", "fc": [255, 255]},
                ],
            },
            "statistic": {
                "dev": {
                    "temp": {"current": 21 + 10 * index},
                    "cpu": 2,
                    "bankVolt": [24000] if index == 0 else [],
                },
                "pixData": {"liveIntAv": False, "inFrmRate": 0, "outFrmRate": 60},
                "auxData": {"liveIntAv": [False]},
                "pixPwrOuts": {"current": [0] * count, "stat": ["Good"] * count},
            },
        }
        controller = SimpleNamespace(
            data=data,
            mac=mac,
            requests=[],
            files=[f"{model}.scn", f"{model}.pl"],
            file_error=None,
            fail_read=False,
            fail_command=None,
            replace_after_write=False,
            version={"nickname": "Shared name", "apiVer": [{"maj": "v1", "min": [0, 9]}]},
            error_request=None,
            error_envelope=None,
        )

        async def handler(request, controller=controller):
            if request.method == "GET":
                assert request.path == "/ver"
                return web.json_response(
                    {
                        "resp": "version",
                        "result": controller.version,
                    }
                )
            assert request.path == "/v1.9/"
            assert request.query["user"] == "oper"
            body = await request.json()
            controller.requests.append(deepcopy(body))
            name, params = body["req"], body.get("params")
            if controller.error_request == name:
                return web.json_response({"resp": name, "err": deepcopy(controller.error_envelope)})
            if controller.fail_read and name.endswith("Read"):
                return web.Response(status=503)
            if name.endswith("Read"):
                obj = name.removesuffix("Read")
                result = {obj: controller.data[obj]}
            elif name == "fileList":
                if controller.file_error:
                    return web.json_response(
                        {"resp": name, "err": {"code": controller.file_error}}
                    )
                result = {"files": [{"file": file} for file in controller.files]}
            elif controller.fail_command == name:
                return web.json_response({"resp": name, "err": {"code": 10}})
            else:
                status = controller.data["status"]
                if name == "progInt":
                    for change in params["item"]:
                        item = next(
                            item
                            for item in status["outInt"]
                            if item["out"] == change["out"]
                        )
                        if change["op"] == "HiSet":
                            item.update(progPri="Hi")
                            item["fc"][1] = change["fc"]
                        elif change["op"] in ("Hi", "Lo"):
                            item["progPri"] = change["op"]
                elif name == "modePlayback":
                    status.update(
                        mode="playback", params=deepcopy(params), state={"paus": False}
                    )
                    if controller.replace_after_write:
                        controller.data["constant"]["dev"]["macAddr"] = "aabbccddeeff"
                elif name == "modeLive":
                    status.update(mode="live", params={}, state={})
                elif name == "playbackCtrl":
                    status.setdefault("state", {})["paus"] = params["op"] == "Paus"
                result = {}
            return web.json_response({"resp": name, "result": result})

        app = web.Application()
        app.router.add_route("*", "/{path:.*}", handler)
        runner = web.AppRunner(app)
        await runner.setup()
        context = None
        if use_ssl:
            import hashlib

            certs, key = make_chain(keys, mac=mac)
            if trusted is None:
                trusted = certs[:2]
                monkeypatch.setattr(_tls, "ROOT_PEM", certs[0].public_bytes(serialization.Encoding.PEM))
                monkeypatch.setattr(_tls, "ROOT_SHA256", hashlib.sha256(der(certs[0])).hexdigest())
            else:
                certs[:2] = trusted
            cert_file = tmp_path / f"{index}.pem"
            key_file = tmp_path / f"{index}.key"
            cert_file.write_bytes(b"".join(cert.public_bytes(serialization.Encoding.PEM) for cert in reversed(certs)))
            key_file.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(cert_file, key_file)
        site = web.TCPSite(runner, "127.0.0.1", 0, ssl_context=context)
        await site.start()
        controller.port = site._server.sockets[0].getsockname()[1]
        runners.append(runner)
        controllers.append(controller)

    with patch(
        "homeassistant.helpers.aiohttp_client._async_make_resolver",
        side_effect=lambda hass: Resolver(),
    ):
        try:
            assert await async_setup_component(hass, "http", {"http": {"server_host": "127.0.0.1", "server_port": unused_tcp_port}})
            for controller in controllers:
                result = await hass.config_entries.flow.async_init(
                    "advatek_pixlite",
                    context={"source": "user"},
                    data={
                        "host": "127.0.0.1",
                        "port": controller.port,
                        "username": "oper",
                        "password": "",
                        "use_ssl": use_ssl,
                        "expected_mac": controller.mac if use_ssl else "",
                    },
                )
                assert result["type"] == "create_entry", result
                controller.entry = result["result"]
            await hass.async_block_till_done()
            registry = entity_registry.async_get(hass)
            for controller in controllers:
                controller.entities = {
                    item.unique_id.removeprefix(controller.mac + "_"): item.entity_id
                    for item in entity_registry.async_entries_for_config_entry(
                        registry, controller.entry.entry_id
                    )
                }
            yield hass, controllers
        finally:
            await hass.async_stop(force=True)
            for runner in runners:
                await runner.cleanup()


async def service(hass, controller, domain, action, key, **data):
    await hass.services.async_call(
        domain, action, {"entity_id": controller.entities[key]} | data, blocking=True
    )


@pytest.mark.parametrize("stage", ["flow", "setup", "poll", "command"])
async def test_error_envelope_is_sanitized_through_real_ha(devices, stage, caplog):
    hass, (first, second) = devices
    client = first.entry.runtime_data.client
    auth = client.auth["auth"]
    url = f"{client.base_url}/v1.9/?user=oper&auth={auth}"
    first.error_envelope = {"code": {"request_url": url}, "msg": url}
    first.error_request = "constantRead" if stage in {"flow", "setup"} else ("statusRead" if stage == "poll" else "modePlayback")
    if stage == "flow":
        result = await hass.config_entries.flow.async_init("advatek_pixlite", context={"source": "user"}, data=dict(first.entry.data))
        assert result["errors"] == {"base": "cannot_connect"}
        hass.config_entries.flow.async_abort(result["flow_id"])
    elif stage == "setup":
        assert await hass.config_entries.async_unload(first.entry.entry_id)
        assert not await hass.config_entries.async_setup(first.entry.entry_id)
        await hass.async_block_till_done()
    elif stage == "poll":
        await first.entry.runtime_data.async_refresh()
        assert not first.entry.runtime_data.last_update_success
        assert str(first.entry.runtime_data.last_exception) == "Invalid controller error response"
    else:
        with pytest.raises(HomeAssistantError, match="^Invalid controller error response$"):
            await service(hass, first, "button", "press", "blank")
    assert auth not in caplog.text
    assert url not in caplog.text
    await second.entry.runtime_data.async_refresh()
    assert second.entry.runtime_data.last_update_success


@pytest.mark.parametrize("stage", ["flow", "setup"])
@pytest.mark.parametrize("field,value", [("prodName", None), ("prodName", []), ("prodName", " "), ("nickname", None), ("nickname", [])])
async def test_malformed_metadata_is_sanitized_through_real_ha(devices, stage, field, value):
    hass, (first, second) = devices
    if field == "nickname":
        first.version[field] = value
    else:
        first.data["constant"]["dev"][field] = value
    if stage == "flow":
        result = await hass.config_entries.flow.async_init("advatek_pixlite", context={"source": "user"}, data=dict(first.entry.data))
        assert result["errors"] == {"base": "cannot_connect"}
        hass.config_entries.flow.async_abort(result["flow_id"])
    else:
        assert await hass.config_entries.async_unload(first.entry.entry_id)
        assert not await hass.config_entries.async_setup(first.entry.entry_id)
        await hass.async_block_till_done()
    await second.entry.runtime_data.async_refresh()
    assert second.entry.runtime_data.last_update_success


@pytest.mark.parametrize("devices", [True], indirect=True)
async def test_https_platforms_controls_reload_and_reconfigure(devices):
    hass, (first, second) = devices
    await test_all_platforms_capabilities_and_duplicate_names_are_isolated(devices)
    await test_repeated_commands_publish_immediate_independent_state(devices)
    peer = second.entry.runtime_data
    context = {"source": "reconfigure", "entry_id": first.entry.entry_id}
    data = dict(first.entry.data)
    for mac, errors in (("invalid", {"expected_mac": "invalid_mac"}), (second.mac, {"base": "certificate_identity"})):
        result = await hass.config_entries.flow.async_init("advatek_pixlite", context=context, data=data | {"expected_mac": mac})
        assert result["type"] == "form", result
        assert result["errors"] == errors
        hass.config_entries.flow.async_abort(result["flow_id"])
    result = await hass.config_entries.flow.async_init("advatek_pixlite", context=context, data=data)
    assert result["type"] == "abort", result
    await hass.async_block_till_done()
    assert first.entry.data["expected_mac"] == first.mac
    assert peer is second.entry.runtime_data
    assert await hass.config_entries.async_reload(first.entry.entry_id)
    await hass.async_block_till_done()
    await peer.async_refresh()
    assert peer.last_update_success
    assert await hass.config_entries.async_unload(first.entry.entry_id)
    await peer.async_refresh()
    assert peer.last_update_success


@pytest.mark.parametrize("devices", [True], indirect=True)
async def test_newer_minor_reload_retains_entries_and_registry_preferences(devices):
    hass, controllers = devices
    registry = entity_registry.async_get(hass)
    pixel = controllers[0].entities["pixels"]
    registry.async_update_entity(pixel, name="Patio pixels", disabled_by=entity_registry.RegistryEntryDisabler.USER)
    await hass.async_block_till_done()

    def snapshot():
        return {
            item.id: (item.entity_id, item.unique_id, item.device_id, item.name, item.disabled_by)
            for controller in controllers
            for item in entity_registry.async_entries_for_config_entry(registry, controller.entry.entry_id)
        }

    before = snapshot()
    saved = [(controller.entry.entry_id, controller.entry.unique_id, dict(controller.entry.data)) for controller in controllers]
    for controller in controllers:
        controller.version.update(apiVer=[{"maj": "v1", "min": [0, 10]}], fwVer="3.16.0", futureField={"enabled": True})
        controller.data["constant"]["ver"]["fw"] = "3.16.0"
        controller.data["status"]["futureField"] = {"enabled": True}
        controller.data["config"]["futureField"] = {"enabled": True}
        peer = next(other for other in controllers if other is not controller)
        peer_coordinator = peer.entry.runtime_data
        assert await hass.config_entries.async_reload(controller.entry.entry_id)
        await hass.async_block_till_done()
        assert peer.entry.runtime_data is peer_coordinator
        await peer_coordinator.async_refresh()
        assert peer_coordinator.last_update_success
        assert controller.entry.runtime_data.last_update_success
        assert controller.entry.runtime_data.client.constants["ver"]["fw"] == "3.16.0"
    assert saved == [(controller.entry.entry_id, controller.entry.unique_id, dict(controller.entry.data)) for controller in controllers]
    assert snapshot() == before


@pytest.mark.parametrize("devices", [True], indirect=True)
async def test_saved_entries_and_preferences_survive_runtime_restart(devices, tmp_path, unused_tcp_port):
    hass, controllers = devices
    registry = entity_registry.async_get(hass)
    pixel = controllers[0].entities["pixels"]
    registry.async_update_entity(pixel, name="Patio pixels", disabled_by=entity_registry.RegistryEntryDisabler.USER)
    saved = [(controller.entry.entry_id, controller.entry.unique_id, dict(controller.entry.data)) for controller in controllers]
    before = {item.id: (item.entity_id, item.unique_id, item.device_id, item.name, item.disabled_by) for item in registry.entities.values()}
    await hass.async_stop(force=True)

    restarted = HomeAssistant(str(tmp_path))
    try:
        loader.async_setup(restarted)
        frame.async_setup(restarted)
        device_registry.async_setup(restarted)
        await device_registry.async_load(restarted)
        restarted.config_entries = ConfigEntries(restarted, {})
        await restarted.config_entries.async_initialize()
        await entity_registry.async_load(restarted)
        restarted.auth = await auth_manager_from_config(restarted, [{"type": "homeassistant"}], [])
        assert await async_setup_component(restarted, "http", {"http": {"server_host": "127.0.0.1", "server_port": unused_tcp_port}})
        await restarted.async_block_till_done()
        for entry_id, unique_id, data in saved:
            entry = restarted.config_entries.async_get_entry(entry_id)
            assert entry is not None
            assert entry.unique_id == unique_id
            assert entry.data == data
            if entry.state is ConfigEntryState.NOT_LOADED:
                assert await restarted.config_entries.async_setup(entry_id)
            assert entry.state is ConfigEntryState.LOADED
        await restarted.async_block_till_done()
        restored_registry = entity_registry.async_get(restarted)
        assert {item.id: (item.entity_id, item.unique_id, item.device_id, item.name, item.disabled_by) for item in restored_registry.entities.values()} == before
        for entry_id, _, _ in saved:
            coordinator = restarted.config_entries.async_get_entry(entry_id).runtime_data
            await coordinator.async_refresh()
            assert coordinator.last_update_success
    finally:
        await restarted.async_stop(force=True)


async def test_all_platforms_capabilities_and_duplicate_names_are_isolated(devices):
    hass, (a4, e16) = devices
    assert set(a4.entities.values()).isdisjoint(e16.entities.values())
    assert {name.split(".")[0] for name in a4.entities.values()} == {
        "sensor",
        "binary_sensor",
        "light",
        "select",
        "number",
        "button",
        "media_player",
    }
    assert "output_4_current" in a4.entities and "output_5_current" not in a4.entities
    assert not any(
        key.startswith("bank_")
        or key.startswith(tuple(f"output_{port}_" for port in range(1, 17)))
        for key in e16.entities
    )
    registry = entity_registry.async_get(hass)
    assert (
        registry.async_get(a4.entities["pixels"]).device_id
        != registry.async_get(e16.entities["pixels"]).device_id
    )
    for controller, temperature in ((a4, 21), (e16, 31)):
        assert (
            float(hass.states.get(controller.entities["temperature"]).state)
            == temperature
        )
        assert (
            controller.entry.runtime_data.control_lock
            is not (e16 if controller is a4 else a4).entry.runtime_data.control_lock
        )


async def test_repeated_commands_publish_immediate_independent_state(devices):
    hass, controllers = devices
    for values in ((51, 102), (153, 204), (17, 23)):
        await asyncio.gather(
            *(
                service(
                    hass, controller, "light", "turn_on", "pixels", brightness=value
                )
                for controller, value in zip(controllers, values, strict=True)
            )
        )
        for controller, expected in zip(controllers, values, strict=True):
            assert (
                hass.states.get(controller.entities["pixels"]).attributes["brightness"]
                == expected
            )
    first, second = controllers
    await service(hass, first, "select", "select_option", "showtime", option="A4-S")
    assert first.data["status"]["params"]["file"] == "A4-S.scn"
    assert second.data["status"]["mode"] == "live"


@pytest.mark.parametrize(
    "domain,action,key,values",
    [
        ("light", "turn_on", "pixels", {"brightness": 100}),
        ("light", "turn_on", "pixels", {"rgb_color": [10, 20, 30]}),
        ("button", "press", "blank", {}),
        ("number", "set_value", "aux_1_intensity", {"value": 50}),
        ("select", "select_option", "playlist", {"option": "A4-S"}),
        (
            "media_player",
            "play_media",
            "playlist_player",
            {"media_content_type": "advatek_pixlite", "media_content_id": "A4-S.pl"},
        ),
    ],
)
async def test_reused_address_blocks_every_output_path(
    devices, domain, action, key, values
):
    hass, (first, second) = devices
    first.data["constant"]["dev"]["macAddr"] = second.mac
    first.requests.clear()
    with pytest.raises(HomeAssistantError):
        await service(hass, first, domain, action, key, **values)
    assert not any(
        request["req"]
        in {"progInt", "modePlayback", "modeLive", "modeCtrl", "playbackCtrl"}
        for request in first.requests
    )
    await asyncio.gather(
        first.entry.runtime_data.async_refresh(),
        second.entry.runtime_data.async_refresh(),
    )
    assert hass.states.get(first.entities["temperature"]).state == "unavailable"
    assert float(hass.states.get(second.entities["temperature"]).state) == 31


async def test_failure_recovery_reload_and_unload_preserve_peer(devices):
    hass, (first, second) = devices
    first.fail_read = True
    await asyncio.gather(
        first.entry.runtime_data.async_refresh(),
        second.entry.runtime_data.async_refresh(),
    )
    assert hass.states.get(first.entities["temperature"]).state == "unavailable"
    assert float(hass.states.get(second.entities["temperature"]).state) == 31
    first.fail_read = False
    await first.entry.runtime_data.async_refresh()
    peer = second.entry.runtime_data
    assert await hass.config_entries.async_reload(first.entry.entry_id)
    await hass.async_block_till_done()
    assert peer is second.entry.runtime_data
    assert await hass.config_entries.async_unload(first.entry.entry_id)
    await peer.async_refresh()
    assert peer.last_update_success


@pytest.mark.parametrize("code", [10, 14])
async def test_handled_file_errors_observe_the_file_polling_interval(devices, code):
    hass, (first, second) = devices
    first.file_error = code
    coordinator = first.entry.runtime_data
    before = list(coordinator.files)
    assert before
    coordinator.files_updated = time.monotonic() - 61
    first.requests.clear()
    await coordinator.async_refresh()
    assert coordinator.files == (before if code == 10 else [])
    await coordinator.async_refresh()
    assert sum(request["req"] == "fileList" for request in first.requests) == 1
    assert coordinator.last_update_success


async def test_reconfigure_can_clear_custom_port(devices):
    hass, (first, second) = devices
    client = first.entry.runtime_data.client
    with (
        patch(
            "custom_components.advatek_pixlite.config_flow.PixLiteClient",
            return_value=client,
        ),
        patch.object(hass.config_entries, "async_reload", AsyncMock(return_value=True)),
    ):
        result = await hass.config_entries.flow.async_init(
            "advatek_pixlite",
            context={"source": "reconfigure", "entry_id": first.entry.entry_id},
            data={
                "host": "127.0.0.1",
                "username": "oper",
                "password": "",
                "use_ssl": False,
            },
        )
        assert result["type"] == "abort", result
        assert first.entry.data.get("port") is None
        for source in ("reconfigure", "reauth"):
            form = await hass.config_entries.flow.async_init(
                "advatek_pixlite",
                context={"source": source, "entry_id": first.entry.entry_id},
                data=None,
            )
            assert form["type"] == "form"
            assert form["data_schema"]({})["port"] == 0
            hass.config_entries.flow.async_abort(form["flow_id"])


@pytest.mark.parametrize("kind,count", [("RGB", 3), ("RGBW", 4), ("RGBWX", 5)])
@pytest.mark.parametrize("operation", ["Blank", "Color", "File", "live"])
async def test_positive_brightness_turns_on_blackout_preserving_active_modes(
    devices, kind, count, operation
):
    hass, (first, second) = devices
    first.data["config"]["pix"]["colorType"] = kind
    params = {"op": operation}
    if operation == "Color":
        params.update(color=[0] * count, colorRes="16Bit")
    elif operation == "File":
        params["file"] = "A4-S.scn"
    first.data["status"].update(
        mode="live" if operation == "live" else "playback", params=params
    )
    await first.entry.runtime_data.async_refresh()
    await service(hass, first, "light", "turn_on", "pixels", brightness=90)
    assert hass.states.get(first.entities["pixels"]).state == "on"
    assert hass.states.get(first.entities["pixels"]).attributes["brightness"] == 90
    if operation in ("File", "live"):
        assert first.data["status"]["params"] == params
    else:
        assert first.data["status"]["params"]["color"] == [65535, 65535, 65535] + [
            0
        ] * (count - 3)


async def test_identity_is_rechecked_between_writes_in_one_action(devices):
    hass, (first, second) = devices
    first.replace_after_write = True
    first.requests.clear()
    with pytest.raises(HomeAssistantError, match="different controller"):
        await service(
            hass,
            first,
            "light",
            "turn_on",
            "pixels",
            rgb_color=[10, 20, 30],
            brightness=90,
        )
    writes = [
        request["req"]
        for request in first.requests
        if not request["req"].endswith("Read")
    ]
    assert writes == ["modePlayback"]
    assert hass.states.get(first.entities["pixels"]).state == "unavailable"
    assert hass.states.get(second.entities["pixels"]).state == "on"


async def test_partial_colour_failure_is_reconciled_without_repeating_a_write(devices):
    hass, (first, second) = devices
    first.fail_command = "progInt"
    first.requests.clear()
    with pytest.raises(HomeAssistantError, match="code 10"):
        await service(
            hass,
            first,
            "light",
            "turn_on",
            "pixels",
            rgb_color=[10, 20, 30],
            brightness=90,
        )
    assert [
        request["req"]
        for request in first.requests
        if not request["req"].endswith("Read")
    ] == ["modePlayback", "progInt"]
    assert hass.states.get(first.entities["pixels"]).attributes["rgb_color"] == (
        10,
        20,
        30,
    )
    assert first.data["status"]["outInt"][0]["fc"][1] == 255
    assert second.data["status"]["mode"] == "live"


async def test_manual_file_refresh_bypasses_cooldown_and_debounce(devices):
    hass, (first, second) = devices
    for filename in ("Sunset.scn", "Aurora.scn"):
        first.files.append(filename)
        await service(hass, first, "button", "press", "refresh")
        assert (
            filename.removesuffix(".scn")
            in hass.states.get(first.entities["showtime"]).attributes["options"]
        )


@pytest.mark.parametrize("operation", ["Blank", "Color"])
async def test_zero_brightness_does_not_restore_a_visible_colour(devices, operation):
    hass, (first, second) = devices
    params = {"op": operation, "color": [0, 0, 0], "colorRes": "16Bit"}
    first.data["status"].update(mode="playback", params=params)
    await first.entry.runtime_data.async_refresh()
    first.requests.clear()
    await service(hass, first, "light", "turn_on", "pixels", brightness=0)
    assert hass.states.get(first.entities["pixels"]).state == "off"
    assert not any(request["req"] == "modePlayback" for request in first.requests)


@pytest.mark.parametrize("devices", [False, True], indirect=True, ids=["http", "https"])
@pytest.mark.parametrize(
    ("stage", "file_error"),
    [
        ("status", None),
        ("statistic", None),
        ("config", None),
        ("files", None),
        ("cached", None),
        ("config", 10),
        ("config", 14),
    ],
)
async def test_poll_replacement_rejects_snapshot_and_preserves_files(
    devices, stage, file_error
):
    hass, (first, second) = devices
    coordinator = first.entry.runtime_data
    snapshot = deepcopy(coordinator.data)
    before = list(coordinator.files)
    first.file_error = file_error
    coordinator.files_updated = time.monotonic() - (0 if stage == "cached" else 61)
    before_updated = coordinator.files_updated
    client = coordinator.client
    read, files = client.read, client.files

    def replace_controller():
        first.data["constant"]["dev"]["macAddr"] = second.mac
        first.files[:] = ["Replacement.scn"]
        first.data["statistic"]["dev"]["temp"]["current"] = 99

    async def read_then_replace(name, paths=None):
        result = await read(name, paths)
        if name == ("status" if stage == "cached" else stage):
            replace_controller()
        return result

    async def files_then_replace():
        result = await files()
        if stage == "files":
            replace_controller()
        return result

    first.requests.clear()
    with (
        patch.object(client, "read", side_effect=read_then_replace),
        patch.object(client, "files", side_effect=files_then_replace),
    ):
        await coordinator.async_refresh()
    assert not coordinator.last_update_success
    assert coordinator.data == snapshot
    assert coordinator.files == before
    assert coordinator.files_updated == before_updated
    assert hass.states.get(first.entities["temperature"]).state == "unavailable"
    requests = [request["req"] for request in first.requests]
    assert requests.count("fileList") == (0 if stage == "cached" else 1)
    assert requests[0] == requests[-1] == "constantRead"
    assert requests.count("constantRead") == 2
    await second.entry.runtime_data.async_refresh()
    assert float(hass.states.get(second.entities["temperature"]).state) == 31

    first.data["constant"]["dev"]["macAddr"] = first.mac
    first.data["statistic"]["dev"]["temp"]["current"] = 21
    first.file_error = None
    first.files[:] = ["Restored.scn"]
    if stage == "cached":
        coordinator.files_updated -= 61
    await coordinator.async_refresh()
    assert coordinator.last_update_success
    assert coordinator.files == ["Restored.scn"]
    assert float(hass.states.get(first.entities["temperature"]).state) == 21


@pytest.mark.parametrize("failure", ["cancel", "file_error"])
async def test_interrupted_poll_discards_files_and_releases_lock(devices, failure):
    _, (first, second) = devices
    coordinator = first.entry.runtime_data
    before = list(coordinator.files)
    snapshot = deepcopy(coordinator.data)
    coordinator.files_updated = expired = time.monotonic() - 61
    first.files[:] = ["Changed.scn"]
    first.requests.clear()

    if failure == "cancel":
        verify = coordinator.client.verify_identity
        pending = asyncio.Event()

        async def pause_final_check(expected_id):
            if any(req["req"] == "fileList" for req in first.requests):
                pending.set()
                await asyncio.Event().wait()
            await verify(expected_id)

        with patch.object(coordinator.client, "verify_identity", pause_final_check):
            task = asyncio.create_task(coordinator._async_update_data())
            try:
                await asyncio.wait_for(pending.wait(), timeout=5)
            finally:
                task.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await task
    else:
        first.file_error = 99
        await coordinator.async_refresh()
        assert not coordinator.last_update_success
        first.file_error = None

    assert not coordinator.control_lock.locked()
    assert coordinator.data == snapshot
    assert coordinator.files == before
    assert coordinator.files_updated == expired
    await coordinator.async_refresh()
    assert coordinator.last_update_success
    assert coordinator.files == ["Changed.scn"]
    assert coordinator.files_updated > expired
    assert second.entry.runtime_data.last_update_success
