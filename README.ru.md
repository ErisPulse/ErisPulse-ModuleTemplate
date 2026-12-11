[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-ModuleTemplate" />

# ErisPulse-ModuleTemplate

**Шаблон модуля ErisPulse — регистрация модуля бота через entry-point `erispulse.module`.**

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/official.svg" alt="ErisPulse Official">
</p>

</div>

---

Каркас модуля бота [ErisPulse](https://github.com/ErisPulse/ErisPulse). Подкласс `BaseModule` объявляет конфигурацию, ключи перевода, команды, обработчики событий и хуки жизненного цикла. Группа entry-point `erispulse.module` регистрирует модуль во фреймворке.

В комплекте: каркас модуля, офлайн-модульные тесты и гейт lint + test + build.

## Использование шаблона

Создайте репозиторий из этого шаблона и переименуйте:

| Место | Значение шаблона | Заменить на |
|---|---|---|
| Каталог пакета / `name` в `pyproject.toml` | `Name` / `ErisPulse-Name` | имя вашего модуля / пакета |
| Ключ и значение entry-point | `Name = "Name:Main"` | ваш ключ и путь к классу |
| Поля `ModuleMeta` | `name="Name"` и т.д. | метаданные вашего модуля |
| Префиксы ключей i18n в `Core.py` | `Name.*` | префикс вашего модуля |

Аналогичный каркас можно создать напрямую командой `epsdk create module -n MyModule` — клонировать шаблон не нужно.

## Структура

```
Name/
├── __init__.py     # экспорт + __version__
└── Core.py         # подкласс BaseModule: ConfigClass / I18nClass / команды / обработчики / жизненный цикл
tests/
├── conftest.py     # collect_ignore = ["manual"]
└── test_module.py  # офлайн
```

## Реализация

- Конфигурация объявляется в `ConfigClass`, ключи перевода — в `I18nClass` (вложенные классы, фреймворк регистрирует их автоматически); актуальные значения читаются через `self.cfg`.
- Команды и обработчики событий регистрируются в `on_load`; встроенные примеры команд: `/hello`, `/help`, `/echo`, `/interactive`, `/roll`, `/daily`, `/search`, `/counter`, `/greet`.
- Публичные сервисы объявляются в `ModuleMeta.services` и вызываются через `sdk.module.call`.

## Объявление entry-point

```toml
[project.entry-points."erispulse.module"]
TranslateEngine = "TranslateEngine:Main"
```

Ключ — это аргумент `sdk.module.get()`.

## Использование

Через фасад sdk:

```python
mod = sdk.module.get("Name")
msg = await sdk.module.call("Name", "get_welcome_message", "Alice")
```

## Установка и проверки

```bash
pip install -e .
ruff check .
pytest -q
python -m build
```

Правила разработки: [AGENTS.md](AGENTS.md). Журнал изменений: [CHANGELOG.md](CHANGELOG.md). Полное руководство: `docs/zh-CN/developer-guide/modules/` во фреймворке.

---

<div align="center">

**Related** · [ErisPulse](https://github.com/ErisPulse/ErisPulse) · [AdapterTemplate](https://github.com/ErisPulse/ErisPulse-AdapterTemplate) · [Документация](https://www.erisdev.com) · [Issues](https://github.com/ErisPulse/ErisPulse-ModuleTemplate/issues)

</div>