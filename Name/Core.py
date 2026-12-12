from dataclasses import dataclass, field

from ErisPulse import (
    SDK,
    BaseConfig,
    BaseI18n,
    BaseModule,
    Depends,
    Event,
    Field,
    I18nKey,
    Model,
    ModuleMeta,
    command,
    message,
    notice,
    relationship,
)
from ErisPulse.runtime import off_cleanup, on_cleanup


class Main(BaseModule):
    """Name 模块骨架。

    框架契约：
    - ConfigClass（BaseConfig 子类，@dataclass）声明后框架自动加载/生成配置，self.cfg 实时读取
    - I18nClass（BaseI18n 子类）声明后翻译键自动注册到 i18n 系统
    - get_meta() 返回 ModuleMeta；get_load_strategy() 返回加载策略
    - on_load/on_unload 为生命周期钩子；on_config_update 为配置热更新回调
    """

    # 配置类以嵌套类形式声明（需 @dataclass 装饰），框架自动识别 ConfigClass
    @dataclass
    class ConfigClass(BaseConfig):
        """Name 模块配置。

        docstring 中 :ivar 字段名: 描述 声明的字段说明，
        在未写 metadata description 时作为字段描述兜底。
        :ivar max_history: 保留的最大历史记录条数
        """

        welcome_message: str = field(
            default="欢迎添加我为好友！",
            metadata={
                "description": "新好友欢迎消息",
                "ui": {"widget": "text", "group": "basic", "order": 1},
            },
        )
        echo_enabled: bool = field(
            default=True,
            metadata={
                "description": "是否启用回显命令",
                "ui": {"widget": "switch", "group": "basic", "order": 2},
            },
        )
        debug_mode: bool = field(
            default=False,
            metadata={
                "description": "调试模式（输出详细日志）",
                "ui": {"widget": "switch", "group": "advanced", "order": 3},
            },
        )
        # 类型化容器：成员类型进入面板 schema，加载期按元素类型规范化，校验递归检查成员
        watched_users: list[str] = field(
            default_factory=list,
            metadata={
                "description": "关注用户列表（platform:user_id）",
                "ui": {"group": "advanced", "order": 4},
            },
        )
        # example 字段：不写入 config.toml，仅记录在 config.full.example；
        # 复制到 config.toml 后生效
        max_history: int = field(
            default=100,
            metadata={"example": True, "min": 1, "max": 1000},
        )

    # 翻译键集合以嵌套类形式声明，框架自动识别 I18nClass 并注册到 i18n 系统
    class I18nClass(BaseI18n):
        """Name 翻译键声明。

        完整键由属性名 + 类名前缀自动派生（如 module.Name.greeting）；
        也可显式传 key= 声明。
        """

        greeting_prompt: I18nKey = I18nKey(
            default="Please enter your name:",
            zh_CN="请输入你的名字:",
            en="Please enter your name:",
            ja="あなたの名前を入力してください:",
            ru="Пожалуйста, введите ваше имя:",
            zh_TW="請輸入你的名字:",
        )
        greeting: I18nKey = I18nKey(
            default="Hello, {name}! Nice to meet you.",
            zh_CN="你好，{name}！很高兴认识你。",
            en="Hello, {name}! Nice to meet you.",
            ja="こんにちは，{name}さん！はじめまして。",
            ru="Привет, {name}! Рад знакомству.",
            zh_TW="你好，{name}！很高興認識你。",
        )
        timeout_hint: I18nKey = I18nKey(
            default="Timeout, please try again.",
            zh_CN="等待超时，请重试。",
            en="Timeout, please try again.",
            ja="タイムアウトしました。もう一度試してください。",
            ru="Время ожидания истекло, попробуйте снова.",
            zh_TW="等待逾時，請重試。",
        )

    def __init__(self, sdk: SDK | None = None):
        self.sdk = sdk
        self.logger = self.sdk.logger.get_child("Name")
        # 存储后端由 ErisPulse.storage.backend 配置决定（sqlite/mysql/postgres）
        self.storage = self.sdk.storage
        self.adapter = self.sdk.adapter
        # 托管的外部回调，按调用方模块名记名
        self._subscribers: dict[str, list] = {}

        self.logger.info("Name 初始化完成")

    @staticmethod
    def get_meta() -> ModuleMeta:
        """返回模块介绍元信息。

        services 为对外服务白名单：声明后其他模块经
        `await sdk.module.call("Name", "get_welcome_message")` 调用白名单内方法；
        缺省时公开方法全开放（限制由用户经 scope.actions 配置）。
        dict 形态可声明 description 与 parameters（支持 i18n 字典），
        供 `sdk.module.services()` 服务目录消费；未声明的参数取方法 docstring 的 :param: 行。

        :return: [ModuleMeta] 模块元信息。
        """
        return ModuleMeta(
            name="Name",
            description="自定义模块示例",
            version="1.0.0",
            min_sdk_version="2.12.1",
            author="ErisDev",
            group="示例",
            tags=["示例", "demo"],
            services=[
                {
                    "name": "get_welcome_message",
                    "description": "返回欢迎消息",
                    "parameters": {"name": "可选的用户名，空串返回默认欢迎语"},
                },
                # 字符串形态：介绍与参数提示取 docstring（首行 / :param: 行）
                "subscribe",
            ],
        )

    @staticmethod
    def get_load_strategy():
        """返回模块加载策略。

        :return: [ModuleLoadStrategy] 加载策略。
        """
        from ErisPulse.loaders import ModuleLoadStrategy

        # depends（2.8.0+）：缺失依赖的模块跳过加载；被依赖模块卸载/热重载时级联卸载/重载
        return ModuleLoadStrategy(
            lazy_load=False,
            priority=100,
            # depends=["OtherModule"],
        )

    async def get_welcome_message(self, name: str = "") -> str:
        """对外服务（services 白名单内）：返回欢迎消息。

        其他模块经 `await sdk.module.call("Name", "get_welcome_message", "Alice")` 调用；
        执行期间框架将 owner 归因到 Name。

        :param name: [str] 可选的用户名。
        :return: [str] 组装后的欢迎消息。
        """
        msg = self.cfg.welcome_message
        return f"{msg}（{name}）" if name else msg

    async def subscribe(self, callback) -> str:
        """对外服务：托管外部回调并接入归属权清理。

        其他模块经 `sdk.Name.subscribe(cb)` 或
        `await sdk.module.call("Name", "subscribe", cb)` 调用；
        on_cleanup 自动识别调用方模块名。调用方模块卸载/禁用时框架回调
        _drop_subscriber，本模块抛弃其句柄。

        :param callback: 外部回调（同步/异步均可）。
        :return: [str] 归属者（调用方模块名）。
        """
        owner = on_cleanup(self._drop_subscriber)
        self._subscribers.setdefault(owner, []).append(callback)
        self.logger.info(f"已托管 {owner} 的回调")
        return owner

    def _drop_subscriber(self, owner: str):
        """归属清理钩子：对方模块卸载/禁用时由框架调用，抛弃其句柄。

        :param owner: [str] 调用方模块名。
        :return: [None] 无返回值。
        """
        self._subscribers.pop(owner, None)

    async def on_load(self, event: dict) -> bool:
        """模块加载时调用。

        :param event: [dict] 事件内容。
        :return: [bool] 处理结果。
        """
        await self._register_commands()
        await self._register_message_handlers()

        # self.spawn()（2.8.0+）：任务归属本模块，卸载时框架在 on_unload 之后兜底取消
        self.spawn(self._background_poll())

        self.logger.info(f"模块已加载: {event}")
        return True

    async def _background_poll(self):
        """后台任务：模块卸载时由框架兜底取消。

        :return: [None] 无返回值。
        """
        import asyncio

        while True:
            await asyncio.sleep(60)

    async def on_unload(self, event: dict) -> bool:
        """模块卸载时调用。

        :param event: [dict] 事件内容。
        :return: [bool] 处理结果。
        """
        # 注销本模块登记的归属清理钩子
        off_cleanup(self._drop_subscriber)
        self.logger.info(f"模块已卸载: {event}")
        return True

    def on_config_update(self, old_config, new_config):
        """配置热更新回调。

        :param old_config: [dict] 更新前配置。
        :param new_config: [dict] 更新后配置。
        :return: [None] 无返回值。
        """
        self.logger.info("模块配置已热更新")
        if old_config:
            self.logger.info(f"旧配置: {old_config}")
        self.logger.info(f"新配置: {new_config}")

    async def _register_commands(self):
        """注册命令处理器。

        :return: [None] 无返回值。
        """

        # 命令权限：permission 为调用函数，返回 True 才执行；master=True 限定框架主人
        # （用户可经 ErisPulse.event.overrides.command.<module>.<cmd>.master 覆写）；
        # 跨命令用户黑白名单用命令 ACL（ErisPulse.event.overrides.acl，命令名支持 glob）；
        # 模块级可用性/事件准入/出站限制由 scope 管理
        @command("hello", help="发送问候消息")
        async def hello_command(event: Event):
            await event.reply("Hello World!")
            sender = event.get_sender()
            self.logger.info(f"收到来自 {sender['user_id']} 的hello命令")

        @command("help", aliases=["h"], help="显示帮助信息")
        async def help_command(event: Event):
            help_text = command.help()
            await event.reply(help_text)

        @command("echo", help="回显消息", usage="/echo <内容>")
        async def echo_command(event: Event):
            # self.cfg 每次访问反映最新配置值
            cfg = self.cfg
            if not cfg.echo_enabled:
                return

            args = event.get_command_args()

            if not args:
                await event.reply("请提供要回显的内容")
            else:
                response = " ".join(args)
                await event.reply(response)

        @command("interactive", help="交互式命令示例", usage="/interactive")
        async def interactive_command(event: Event):
            from ErisPulse import i18n

            await event.reply(i18n.t("Name.greeting_prompt"))

            # 会话定时提醒：30 秒无回复催一次，用户回复自动取消
            event.remind(30, "（还在吗？直接输入名字就好啦）")

            reply = await event.wait_reply(timeout=60)

            if reply:
                name = reply.get_text()
                await event.reply(i18n.t("Name.greeting", name=name))
            else:
                await event.reply(i18n.t("Name.timeout_hint"))

        # 声明式参数与选项：args= 声明位置参数、options= 声明选项，
        # 框架完成类型转换并按名注入处理器参数；输入错误时框架回复本地化提示与用法。
        # 类型支持 str / int / float / bool / literal(枚举) / duration(时长) / rest(剩余文本)
        @command(
            "roll",
            args="<count:int> [sides:int=6]",
            options={"verbose": "-v/--verbose", "label": "--label"},
            help="掷骰子示例",
        )
        async def roll_command(event: Event, count: int, sides: int = 6, verbose: bool = False, label: str = ""):
            import random

            total = sum(random.randint(1, sides) for _ in range(count))
            prefix = f"[{label}] " if label else ""
            detail = f"（详细模式：{count} 次 {sides} 面骰）" if verbose else ""
            await event.reply(f"{prefix}掷了 {count} 次 {sides} 面骰，总点数：{total}{detail}")

        # 命令治理：冷却/限流/废弃经装饰器参数声明。
        # 键粒度 user（默认）/ session / global；命中默认静默丢弃，*_reply= 可选回复。
        # 时长语法与 args= 的 duration 一致（"1d" / "1h30m"）；限流为滑动窗口 "次数/窗口"
        @command(
            "daily",
            cooldown="1d",
            cooldown_key="user",
            cooldown_reply="今天已签到",
            help="每日签到示例（冷却声明）",
        )
        async def daily_command(event: Event):
            await event.reply("签到成功！")

        @command(
            "search",
            rate_limit="5/minute",
            rate_limit_key="user",
            usage_limit="100/day",
            usage_limit_key="user",
            help="搜索示例（限流 + 配额声明）",
        )
        async def search_command(event: Event):
            # rate_limit= 滑动窗口（秒/分钟级）；usage_limit= 自然周期配额（当日 0 点起算）；
            # 可同时声明，冷却先判，均位于权限与参数解析通过之后
            await event.reply("搜索结果")

        # 依赖注入：公共依赖抽为函数，处理器以 Depends(...) 声明，
        # 框架调用前以上下文对象调用依赖函数并按名注入；
        # 适用于命令/事件处理器/生命周期钩子/SSE 路由全部注入点
        async def get_user_name(event: Event):
            return event.get_user_name() or event.get_user_id()

        # self.state（2.11+）：自动带 module.state.Name. 前缀的 KV 视图，卸载重载后保留
        @command("counter", help="计数器示例（self.state 持久化）", usage="/counter [reset]")
        async def counter_command(event: Event):
            args = event.get_command_args()
            if args and args[0] == "reset":
                self.state.set("counter", 0)
                await event.reply("计数器已重置为 0")
                return

            count = self.state.get("counter", 0) + 1
            self.state.set("counter", count)
            await event.reply(f"本模块已执行该命令 {count} 次（重启不丢失）")

        # 数据模型（ORM）：继承 Model 声明字段即得自动建表与 CRUD，
        # 后端由 ErisPulse.storage.backend 配置决定（sqlite/mysql/postgres）
        class NoteRecord(Model):
            __tablename__ = "name_notes"

            id: int = Field(primary_key=True, autoincrement=True)
            content: str = Field(max_length=255)
            created_by: str = Field(default="")
            created_at: float = Field(auto_now_add=True)  # 插入时自动打点（浮点纪秒）

            # has-many：外键（note_id）声明在对方表 → 返回查询集
            # （await note.attachments.all() / .count() / .create(...)）
            attachments = relationship("NoteAttachment", foreign_key="note_id")

        class NoteAttachment(Model):
            __tablename__ = "name_note_attachments"

            id: int = Field(primary_key=True, autoincrement=True)
            note_id: int = Field(foreign_key="name_notes.id")
            url: str = Field(max_length=255)

            # belongs-to：外键声明在本表 → await att.note 得到 NoteRecord 或 None
            note = relationship("NoteRecord", foreign_key="note_id")

        async def _init_note_tables():
            """建表（幂等）：模块加载时调用一次。"""
            await NoteRecord.create_table()
            await NoteAttachment.create_table()

        await _init_note_tables()

        @command("greet", args="[name:str]", help="问候示例（依赖注入）")
        async def greet_command(event: Event, name: str = "", user_name=Depends(get_user_name)):
            target = name or user_name
            await event.reply(f"你好，{target}！")

    async def _register_message_handlers(self):
        """注册消息和通知处理器。

        :return: [None] 无返回值。
        """

        @message.on_private_message()
        async def private_message_handler(event: Event):
            cfg = self.cfg
            if cfg.debug_mode:
                self.logger.info(f"收到私聊消息，发送者: {event.get_user_nickname()}, 内容: {event.get_text()}")

        @message.on_group_message()
        async def group_message_handler(event: Event):
            if event.is_at_message():
                mentions = event.get_mentions()
                self.logger.info(f"收到@消息，被@的用户: {mentions}")
                await event.reply("我收到了你的@消息！")

        # pattern（glob）/ regex（正则）二选一，不匹配的消息不触发。
        # throttle= 同键事件在间隔内至多处理一条，其余静默丢弃，与 pattern=/regex= 叠加生效；
        # debounce=（窗口内只执行最后一条）与 throttle= 互斥，同声明注册期报错
        @message.on_message(pattern="签到*", throttle="5s", throttle_key="user")
        async def signin_handler(event: Event):
            await event.reply("签到成功")

        @message.on_message(regex=r"\d+\s*元")
        async def price_handler(event: Event):
            await event.reply(f"收到金额：{event.get_text()}")

        @notice.on_friend_add()
        async def friend_add_handler(event: Event):
            self.logger.info(f"新好友添加: {event.get_user_nickname()}")

            cfg = self.cfg
            await event.reply(cfg.welcome_message)

    def hello(self):
        """供其他模块经 sdk.Name.hello() 调用的方法。

        :return: [None] 无返回值。
        """
        self.logger.info("Hello World!")
