"""装饰器路由注册与旧命令语义兼容测试"""

import re

import SeTu.Core as core
from support import FakeEvent


class CapturedMessage:
    """消息装饰器桩：记录注册的处理器与条件"""

    def __init__(self):
        self.handlers = []

    def on_message(self, **kwargs):
        def decorator(func):
            self.handlers.append((kwargs, func))
            return func

        return decorator


def _capture(monkeypatch):
    commands = {}

    def fake_command(name=None, aliases=None, **kwargs):
        def decorator(func):
            commands[name] = {"aliases": list(aliases or []), "handler": func, "kwargs": kwargs}
            return func

        return decorator

    message_stub = CapturedMessage()
    monkeypatch.setattr(core, "command", fake_command)
    monkeypatch.setattr(core, "message", message_stub)
    return commands, message_stub


async def _load_module(make_module, monkeypatch):
    commands, message_stub = _capture(monkeypatch)
    module = make_module()
    assert await module.on_load({"module_name": "SeTu"}) is True
    return module, commands, message_stub


async def test_on_load_registers_legacy_commands(make_module, monkeypatch):
    _, commands, _ = await _load_module(make_module, monkeypatch)
    assert set(commands) == {"色图", "搜索色图", "切换api", "色图状态面板"}
    assert "随机色图" in commands["色图"]["aliases"]
    assert "切换API" in commands["切换api"]["aliases"]


async def test_on_load_registers_bare_text_handlers(make_module, monkeypatch):
    _, _, message_stub = await _load_module(make_module, monkeypatch)
    assert len(message_stub.handlers) == 4
    patterns = [kwargs.get("regex", "") for kwargs, _ in message_stub.handlers]

    def matches(text):
        return [pattern for pattern in patterns if re.search(pattern, text)]

    assert matches("色图")
    assert matches("随机色图")
    assert matches("搜索色图")
    assert matches("搜索色图 初音")
    assert matches("切换api")
    assert matches("切换api mossia")
    assert matches("色图状态面板")
    assert not matches("/色图")
    assert not matches("/色图状态面板")


async def test_switch_api_command_handler_writes_config(make_module, fake_sdk, monkeypatch):
    _, commands, _ = await _load_module(make_module, monkeypatch)
    event = FakeEvent(text="切换api anosu")
    await commands["切换api"]["handler"](event)
    assert ("SeTu.current_api", "anosu") in fake_sdk.config.writes


async def test_unload_clears_search_state(make_module, monkeypatch):
    module, _, _ = await _load_module(make_module, monkeypatch)
    module._active_searches.add("private:user-1")
    assert await module.on_unload({"module_name": "SeTu"}) is True
    assert module._active_searches == set()
