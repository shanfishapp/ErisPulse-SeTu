"""SeTu 离线测试夹具（假 SDK / 假事件 / 假 HTTP 客户端）"""

import os
import sys
import types

import pytest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(TESTS_DIR)
for path in (REPO_ROOT, TESTS_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

from support import FakeSDK  # noqa: E402


@pytest.fixture
def fake_sdk():
    return FakeSDK()


@pytest.fixture(autouse=True)
def registered_i18n():
    """注册模块翻译键（框架加载时会自动注册，测试手动触发）"""
    from SeTu.Core import Main

    Main.I18nClass.register(prefix="SeTu.", domain="SeTu")


@pytest.fixture
def make_module(fake_sdk, monkeypatch):
    """构造模块实例：cfg 用 SimpleNamespace 顶替，避免访问全局配置管理器"""
    from SeTu.Core import Main

    def _make(cfg=None):
        settings = {
            "current_api": "lolicon",
            "max_retries": 2,
            "r18_pass": False,
        }
        settings.update(cfg or {})
        snapshot = types.SimpleNamespace(**settings)
        monkeypatch.setattr(Main, "cfg", property(lambda self: snapshot))
        return Main(fake_sdk)

    return _make
