# 更新日志

记录发布状态之间的净差异，不记录开发过程。

## 0.1.0

- 模块脚手架：`Main(BaseModule)` 骨架（ConfigClass / I18nClass / 命令与事件处理器 / 生命周期 / ORM 示例 / 对外服务），经 entry-points 组 `erispulse.module` 注册
- 五语言 README（en / zh-CN / zh-TW / ja / ru）与规则式 AGENTS.md
- 离线单元测试与 lint + test + build 门禁（Python 3.10 / 3.12 / 3.13）
- `get_meta()` 声明 `min_sdk_version="2.12.1"`；CI lint job 内含 MIN_SDK 声明检查 step