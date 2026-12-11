[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-ModuleTemplate" />

# ErisPulse-ModuleTemplate

**ErisPulse 模块模板——经 `erispulse.module` 入口点注册机器人模块。**

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/official.svg" alt="ErisPulse Official">
</p>

</div>

---

[ErisPulse](https://github.com/ErisPulse/ErisPulse) 机器人模块的脚手架。`BaseModule` 子类声明配置、翻译键、命令、事件处理器与生命周期钩子。入口点组 `erispulse.module` 将模块注册进框架。

自带模块骨架、离线单元测试与 lint + test + build 门禁。

## 使用模板

用本模板创建你的仓库，然后改名：

| 位置 | 模板值 | 改成 |
|---|---|---|
| 包目录 / `pyproject.toml` 的 `name` | `Name` / `ErisPulse-Name` | 你的模块名 / 包名 |
| entry-point 键与值 | `Name = "Name:Main"` | 你的键与类路径 |
| `ModuleMeta` 字段 | `name="Name"` 等 | 你的模块元信息 |
| `Core.py` 中的 i18n 键前缀 | `Name.*` | 你的模块前缀 |

也可直接用 `epsdk create module -n MyModule` 生成同类骨架，无需克隆本模板。

## 结构

```
Name/
├── __init__.py     # 导出 + __version__
└── Core.py         # BaseModule 子类：ConfigClass / I18nClass / 命令 / 处理器 / 生命周期
tests/
├── conftest.py     # collect_ignore = ["manual"]
└── test_module.py  # 离线
```

## 实现

- 配置在 `ConfigClass`、翻译键在 `I18nClass` 中以嵌套类声明，框架自动注册；`self.cfg` 实时读取配置。
- 命令与事件处理器在 `on_load` 中注册；内置示例命令：`/hello`、`/help`、`/echo`、`/interactive`、`/roll`、`/daily`、`/search`、`/counter`、`/greet`。
- 对外服务在 `ModuleMeta.services` 中声明，经 `sdk.module.call` 调用。

## 声明入口点

```toml
[project.entry-points."erispulse.module"]
TranslateEngine = "TranslateEngine:Main"
```

键名即 `sdk.module.get()` 的参数。

## 用法

走 sdk 门面：

```python
mod = sdk.module.get("Name")
msg = await sdk.module.call("Name", "get_welcome_message", "Alice")
```

## 安装与检查

```bash
pip install -e .
ruff check .
pytest -q
python -m build
```

开发规则见 [AGENTS.md](AGENTS.md)。更新日志见 [CHANGELOG.md](CHANGELOG.md)。完整指南见框架 `docs/zh-CN/developer-guide/modules/`。

---

<div align="center">

**Related** · [ErisPulse](https://github.com/ErisPulse/ErisPulse) · [AdapterTemplate](https://github.com/ErisPulse/ErisPulse-AdapterTemplate) · [文档](https://www.erisdev.com) · [Issues](https://github.com/ErisPulse/ErisPulse-ModuleTemplate/issues)

</div>