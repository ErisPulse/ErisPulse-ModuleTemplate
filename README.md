[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-ModuleTemplate" />

# ErisPulse-ModuleTemplate

**ErisPulse module template — register a bot module via the `erispulse.module` entry-point.**

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/official.svg" alt="ErisPulse Official">
</p>

</div>

---

Scaffold for an [ErisPulse](https://github.com/ErisPulse/ErisPulse) bot module. A `BaseModule` subclass declares configuration, translation keys, commands, event handlers and lifecycle hooks. The `erispulse.module` entry-point registers the module with the framework.

Ships with the module skeleton, offline unit tests and a lint + test + build gate.

## Use this template

Create your repository from this template, then rename:

| Place | Template value | Change to |
|---|---|---|
| Package dir / `pyproject.toml` `name` | `Name` / `ErisPulse-Name` | your module name / package name |
| entry-point key and value | `Name = "Name:Main"` | your key and class path |
| `ModuleMeta` fields | `name="Name"` etc. | your module metadata |
| i18n key prefixes in `Core.py` | `Name.*` | your module prefix |

Alternatively, `epsdk create module -n MyModule` generates the same skeleton directly — no need to clone this template.

## Structure

```
Name/
├── __init__.py     # exports + __version__
└── Core.py         # BaseModule subclass: ConfigClass / I18nClass / commands / handlers / lifecycle
tests/
├── conftest.py     # collect_ignore = ["manual"]
└── test_module.py  # offline
```

## Implement

- Configuration in `ConfigClass`, translation keys in `I18nClass` (nested classes, auto-registered by the framework); read live values via `self.cfg`.
- Commands and event handlers register in `on_load`; built-in example commands: `/hello`, `/help`, `/echo`, `/interactive`, `/roll`, `/daily`, `/search`, `/counter`, `/greet`.
- Public services are declared in `ModuleMeta.services` and called via `sdk.module.call`.

## Declare the entry-point

```toml
[project.entry-points."erispulse.module"]
TranslateEngine = "TranslateEngine:Main"
```

The key is the name passed to `sdk.module.get()`.

## Usage

Through the sdk facade:

```python
mod = sdk.module.get("Name")
msg = await sdk.module.call("Name", "get_welcome_message", "Alice")
```

## Install and checks

```bash
pip install -e .
ruff check .
pytest -q
python -m build
```

Development rules: [AGENTS.md](AGENTS.md). Changelog: [CHANGELOG.md](CHANGELOG.md). Full guide: framework `docs/zh-CN/developer-guide/modules/`.

---

<div align="center">

**Related** · [ErisPulse](https://github.com/ErisPulse/ErisPulse) · [AdapterTemplate](https://github.com/ErisPulse/ErisPulse-AdapterTemplate) · [Documentation](https://www.erisdev.com) · [Issues](https://github.com/ErisPulse/ErisPulse-ModuleTemplate/issues)

</div>