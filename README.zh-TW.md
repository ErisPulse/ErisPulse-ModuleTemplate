[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-ModuleTemplate" />

# ErisPulse-ModuleTemplate

**ErisPulse 模組模板——透過 `erispulse.module` 入口點註冊機器人模組。**

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/official.svg" alt="ErisPulse Official">
</p>

</div>

---

[ErisPulse](https://github.com/ErisPulse/ErisPulse) 機器人模組的腳手架。`BaseModule` 子類別宣告設定、翻譯鍵、命令、事件處理器與生命週期鉤子。入口點群組 `erispulse.module` 將模組註冊進框架。

自帶模組骨架、離線單元測試與 lint + test + build 門禁。

## 使用模板

用本模板建立你的倉庫，然後改名：

| 位置 | 模板值 | 改成 |
|---|---|---|
| 套件目錄 / `pyproject.toml` 的 `name` | `Name` / `ErisPulse-Name` | 你的模組名 / 套件名 |
| entry-point 鍵與值 | `Name = "Name:Main"` | 你的鍵與類別路徑 |
| `ModuleMeta` 欄位 | `name="Name"` 等 | 你的模組元資訊 |
| `Core.py` 中的 i18n 鍵前綴 | `Name.*` | 你的模組前綴 |

也可直接用 `epsdk create module -n MyModule` 產生同類骨架，無需複製本模板。

## 結構

```
Name/
├── __init__.py     # 匯出 + __version__
└── Core.py         # BaseModule 子類別：ConfigClass / I18nClass / 命令 / 處理器 / 生命週期
tests/
├── conftest.py     # collect_ignore = ["manual"]
└── test_module.py  # 離線
```

## 實作

- 設定在 `ConfigClass`、翻譯鍵在 `I18nClass` 中以巢狀類別宣告，框架自動註冊；`self.cfg` 即時讀取設定。
- 命令與事件處理器在 `on_load` 中註冊；內建範例命令：`/hello`、`/help`、`/echo`、`/interactive`、`/roll`、`/daily`、`/search`、`/counter`、`/greet`。
- 對外服務在 `ModuleMeta.services` 中宣告，透過 `sdk.module.call` 呼叫。

## 宣告入口點

```toml
[project.entry-points."erispulse.module"]
TranslateEngine = "TranslateEngine:Main"
```

鍵名即 `sdk.module.get()` 的參數。

## 用法

走 sdk 門面：

```python
mod = sdk.module.get("Name")
msg = await sdk.module.call("Name", "get_welcome_message", "Alice")
```

## 安裝與檢查

```bash
pip install -e .
ruff check .
pytest -q
python -m build
```

開發規則見 [AGENTS.md](AGENTS.md)。更新日誌見 [CHANGELOG.md](CHANGELOG.md)。完整指南見框架 `docs/zh-CN/developer-guide/modules/`。

---

<div align="center">

**Related** · [ErisPulse](https://github.com/ErisPulse/ErisPulse) · [AdapterTemplate](https://github.com/ErisPulse/ErisPulse-AdapterTemplate) · [文件](https://www.erisdev.com) · [Issues](https://github.com/ErisPulse/ErisPulse-ModuleTemplate/issues)

</div>