"""模块元信息、加载策略与版本三处一致性测试"""

import tomllib
from pathlib import Path

import SeTu
from ErisPulse import BaseModule, ModuleMeta
from SeTu import Main

REPO_ROOT = Path(__file__).resolve().parents[1]


def _pyproject() -> dict:
    return tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def test_main_is_base_module():
    assert issubclass(Main, BaseModule)


def test_meta_declared():
    meta = Main.get_meta()
    assert isinstance(meta, ModuleMeta)
    assert meta.name == "SeTu"
    assert meta.version == SeTu.__version__ == "1.3.0"
    assert meta.author
    assert meta.min_sdk_version == "2.10.0"
    assert meta.group
    assert any("色图" in tag for tag in meta.tags)


def test_meta_description_is_i18n_dict():
    description = Main.get_meta().description
    assert isinstance(description, dict)
    assert description["i18n"] == "SeTu.meta.description"
    assert description["default"]


def test_meta_services_whitelist():
    services = Main.get_meta().services or []
    names = [item if isinstance(item, str) else item["name"] for item in services]
    assert "get_status" in names


def test_load_strategy_is_eager():
    from ErisPulse.loaders import ModuleLoadStrategy

    strategy = Main.get_load_strategy()
    assert isinstance(strategy, ModuleLoadStrategy)
    assert strategy.lazy_load is False


def test_version_triple_consistency():
    pyproject = _pyproject()
    assert pyproject["project"]["version"] == SeTu.__version__ == "1.3.0"
    changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [1.3.0]" in changelog


def test_min_sdk_mirror_consistent():
    pyproject = _pyproject()
    assert pyproject["tool"]["erispulse"]["min_sdk"] == Main.get_meta().min_sdk_version


def test_entry_point_unchanged():
    pyproject = _pyproject()
    entry_points = pyproject["project"]["entry-points"]["erispulse.module"]
    assert entry_points["SeTu"] == "SeTu:Main"


def test_no_runtime_dependencies():
    assert _pyproject()["project"].get("dependencies", []) == []
