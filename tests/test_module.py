"""模块骨架离线单元测试：不发起网络请求，不读取用户 config。"""

import importlib
import inspect
from dataclasses import is_dataclass
from pathlib import Path

from ErisPulse import BaseConfig, BaseI18n, BaseModule, ModuleMeta

import Name

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib


def test_module_subclasses_base():
    assert issubclass(Name.Main, BaseModule)


def test_declarative_classes():
    assert is_dataclass(Name.Main.ConfigClass)
    assert issubclass(Name.Main.ConfigClass, BaseConfig)
    assert issubclass(Name.Main.I18nClass, BaseI18n)


def test_config_defaults():
    cfg = Name.Main.ConfigClass()
    assert cfg.welcome_message == "欢迎添加我为好友！"
    assert cfg.echo_enabled is True
    assert cfg.debug_mode is False
    assert cfg.watched_users == []
    assert cfg.max_history == 100


def test_i18n_keys_cover_five_languages():
    for name in ("greeting_prompt", "greeting", "timeout_hint"):
        key = getattr(Name.Main.I18nClass, name)
        assert key.default
        for lang in ("zh-CN", "zh-TW", "en", "ja", "ru"):
            assert key.translations.get(lang), f"{name} 缺 {lang}"


def test_meta():
    meta = Name.Main.get_meta()
    assert isinstance(meta, ModuleMeta)
    assert meta.name == "Name"
    assert meta.description


def test_load_strategy():
    strategy = Name.Main.get_load_strategy()
    assert strategy.lazy_load is False
    assert strategy.priority == 100


def test_lifecycle_hooks_are_async():
    assert inspect.iscoroutinefunction(Name.Main.on_load)
    assert inspect.iscoroutinefunction(Name.Main.on_unload)
    assert inspect.iscoroutinefunction(Name.Main.get_welcome_message)
    assert inspect.iscoroutinefunction(Name.Main.subscribe)


def test_entry_point_declaration_resolves():
    root = Path(__file__).resolve().parents[1]
    with (root / "pyproject.toml").open("rb") as fh:
        data = tomllib.load(fh)
    eps = data["project"]["entry-points"]["erispulse.module"]
    assert eps["Name"] == "Name:Main"
    module_name, _, attr = eps["Name"].partition(":")
    mod = importlib.import_module(module_name)
    assert getattr(mod, attr) is Name.Main


def test_version_matches_pyproject():
    root = Path(__file__).resolve().parents[1]
    with (root / "pyproject.toml").open("rb") as fh:
        data = tomllib.load(fh)
    assert Name.__version__ == data["project"]["version"]
