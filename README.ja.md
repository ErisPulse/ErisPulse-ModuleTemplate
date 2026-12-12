[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-ModuleTemplate" />

# ErisPulse-ModuleTemplate

**ErisPulse モジュールテンプレート — `erispulse.module` エントリーポイントで bot モジュールを登録。**

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/official.svg" alt="ErisPulse Official">
</p>

</div>

---

[ErisPulse](https://github.com/ErisPulse/ErisPulse) bot モジュールの scaffold。`BaseModule` サブクラスが設定・翻訳キー・コマンド・イベントハンドラー・ライフサイクルフックを宣言する。エントリーポイントグループ `erispulse.module` がモジュールをフレームワークに登録する。

モジュールのスケルトン、オフラインユニットテスト、lint + test + build ゲートを同梱。

## テンプレートを使う

本テンプレートからリポジトリを作成し、名前を変更する：

| 箇所 | テンプレート値 | 変更先 |
|---|---|---|
| パッケージディレクトリ / `pyproject.toml` の `name` | `Name` / `ErisPulse-Name` | 自分のモジュール名 / パッケージ名 |
| entry-point のキーと値 | `Name = "Name:Main"` | 自分のキーとクラスパス |
| `ModuleMeta` のフィールド | `name="Name"` など | 自分のモジュールメタ情報 |
| `Core.py` の i18n キープレフィックス | `Name.*` | 自分のモジュールプレフィックス |

`epsdk create module -n MyModule` で同等のスケルトンを直接生成することもできます（このテンプレートのクローンは不要）。

## 構成

```
Name/
├── __init__.py     # エクスポート + __version__
└── Core.py         # BaseModule サブクラス：ConfigClass / I18nClass / コマンド / ハンドラー / ライフサイクル
tests/
├── conftest.py     # collect_ignore = ["manual"]
└── test_module.py  # オフライン
```

## 実装

- 設定は `ConfigClass`、翻訳キーは `I18nClass` にネストクラスとして宣言し、フレームワークが自動登録する。`self.cfg` で最新の値を読む。
- コマンドとイベントハンドラーは `on_load` で登録する。内蔵サンプルコマンド：`/hello`、`/help`、`/echo`、`/interactive`、`/roll`、`/daily`、`/search`、`/counter`、`/greet`。
- 公開サービスは `ModuleMeta.services` で宣言し、`sdk.module.call` 経由で呼び出す。

## エントリーポイントの宣言

```toml
[project.entry-points."erispulse.module"]
TranslateEngine = "TranslateEngine:Main"
```

キー名が `sdk.module.get()` の引数になる。

## 使い方

sdk ファサード経由：

```python
mod = sdk.module.get("Name")
msg = await sdk.module.call("Name", "get_welcome_message", "Alice")
```

## インストールとチェック

```bash
pip install -e .
ruff check .
pytest -q
python -m build
```

開発ルールは [AGENTS.md](AGENTS.md)、変更履歴は [CHANGELOG.md](CHANGELOG.md)。完全なガイドはフレームワークの `docs/zh-CN/developer-guide/modules/`。

---

<div align="center">

**Related** · [ErisPulse](https://github.com/ErisPulse/ErisPulse) · [AdapterTemplate](https://github.com/ErisPulse/ErisPulse-AdapterTemplate) · [ドキュメント](https://www.erisdev.com) · [Issues](https://github.com/ErisPulse/ErisPulse-ModuleTemplate/issues)

</div>