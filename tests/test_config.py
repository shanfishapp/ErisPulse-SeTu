"""声明式配置与旧配置键兼容测试"""

from dataclasses import fields, is_dataclass

from ErisPulse import BaseConfig
from ErisPulse.Core.Bases.config_schema import dict_to_dataclass
from SeTu.Core import Main

LEGACY_KEYS = {"current_api", "max_retries", "r18_pass"}


def test_config_class_declared():
    assert Main.ConfigClass is not None
    assert is_dataclass(Main.ConfigClass)
    assert issubclass(Main.ConfigClass, BaseConfig)


def test_config_keeps_legacy_keys_and_defaults():
    assert {f.name for f in fields(Main.ConfigClass)} == LEGACY_KEYS
    cfg = Main.ConfigClass()
    assert cfg.current_api == "lolicon"
    assert cfg.max_retries == 10
    assert cfg.r18_pass is False


def test_legacy_config_dict_is_loaded():
    legacy = {"current_api": "mossia", "max_retries": 5, "r18_pass": True}
    cfg = dict_to_dataclass(Main.ConfigClass, legacy)
    assert cfg.current_api == "mossia"
    assert cfg.max_retries == 5
    assert cfg.r18_pass is True


def test_unknown_legacy_keys_are_ignored():
    cfg = dict_to_dataclass(Main.ConfigClass, {"current_api": "anosu", "obsolete": 1})
    assert cfg.current_api == "anosu"
    assert cfg.max_retries == 10


def test_config_descriptions_use_i18n_dict():
    for config_field in fields(Main.ConfigClass):
        description = config_field.metadata.get("description")
        assert isinstance(description, dict), config_field.name
        assert description.get("i18n")
        assert description.get("default")
