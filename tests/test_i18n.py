"""I18nClass 五语键完整性测试"""

from dataclasses import fields

from SeTu.Core import Main

REQUIRED_LANGS = {"zh-CN", "zh-TW", "en", "ja", "ru"}


def _declared_keys():
    return Main.I18nClass._collect_keys()


def test_every_key_has_five_languages():
    keys = _declared_keys()
    assert keys
    for name, key in keys.items():
        assert set(key.translations) == REQUIRED_LANGS, name
        for lang, text in key.translations.items():
            assert text.strip(), f"{name} [{lang}]"


def test_keys_are_explicitly_namespaced():
    for name, key in _declared_keys().items():
        assert key.explicit_key, name
        assert key.explicit_key.startswith("SeTu."), name


def test_key_paths_are_unique():
    paths = [key.explicit_key for key in _declared_keys().values()]
    assert len(paths) == len(set(paths))


def test_config_description_keys_registered():
    declared = {key.explicit_key for key in _declared_keys().values()}
    for config_field in fields(Main.ConfigClass):
        assert config_field.metadata["description"]["i18n"] in declared


def test_meta_description_key_registered():
    declared = {key.explicit_key for key in _declared_keys().values()}
    assert Main.get_meta().description["i18n"] in declared


def test_service_description_keys_registered():
    declared = {key.explicit_key for key in _declared_keys().values()}
    for service in Main.get_meta().services or []:
        if isinstance(service, dict) and isinstance(service.get("description"), dict):
            assert service["description"]["i18n"] in declared
