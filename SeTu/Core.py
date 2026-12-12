"""SeTu 模块：多图源随机获取与交互式搜索色图"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, ClassVar

from ErisPulse import (
    SDK,
    BaseConfig,
    BaseI18n,
    BaseModule,
    Event,
    I18nKey,
    ModuleMeta,
    command,
    i18n,
    message,
)

_TIMEOUT = object()


@dataclass(frozen=True)
class APISource:
    """图源能力描述"""

    name: str
    url: str
    supports_tags: bool
    supports_pid: bool
    supports_author: bool


class Main(BaseModule):
    """SeTu 模块入口：BaseModule 子类，声明式配置 + 装饰器路由 + 交互式搜索"""

    DEFAULT_API_NAME: ClassVar[str] = "lolicon"
    REQUEST_TIMEOUT_SECS: ClassVar[float] = 30.0
    INTERACTION_TIMEOUT_SECS: ClassVar[float] = 60.0
    SEND_INTERVAL_SECS: ClassVar[float] = 0.5
    MAX_SEARCH_TAGS: ClassVar[int] = 3
    MIN_RESULT_COUNT: ClassVar[int] = 1
    MAX_RESULT_COUNT: ClassVar[int] = 20

    API_SOURCES: ClassVar[dict[str, APISource]] = {
        "lolicon": APISource(
            name="lolicon",
            url="https://api.lolicon.app/setu/v2",
            supports_tags=True,
            supports_pid=True,
            supports_author=True,
        ),
        "mossia": APISource(
            name="mossia",
            url="https://api.mossia.top/duckMo",
            supports_tags=False,
            supports_pid=True,
            supports_author=True,
        ),
        "anosu": APISource(
            name="anosu",
            url="https://image.anosu.top/pixiv/json",
            supports_tags=True,
            supports_pid=False,
            supports_author=False,
        ),
    }

    @dataclass
    class ConfigClass(BaseConfig):
        """SeTu 模块配置（沿用 1.2.x 配置键：current_api / max_retries / r18_pass）

        :ivar current_api: 当前图源（lolicon / mossia / anosu）
        :ivar max_retries: 随机图片获取的最大重试次数
        :ivar r18_pass: 是否允许搜索 R18 内容
        """

        current_api: str = field(
            default="lolicon",
            metadata={
                "description": {
                    "i18n": "SeTu.config.current_api",
                    "default": "当前图源（lolicon / mossia / anosu）",
                },
                "ui": {
                    "widget": "select",
                    "options": ["lolicon", "mossia", "anosu"],
                    "group": "basic",
                    "order": 1,
                },
            },
        )
        max_retries: int = field(
            default=10,
            metadata={
                "description": {
                    "i18n": "SeTu.config.max_retries",
                    "default": "随机图片获取的最大重试次数",
                },
                "min": 1,
                "max": 100,
                "ui": {"widget": "number", "group": "basic", "order": 2},
            },
        )
        r18_pass: bool = field(
            default=False,
            metadata={
                "description": {
                    "i18n": "SeTu.config.r18_pass",
                    "default": "是否允许搜索 R18 内容",
                },
                "ui": {"widget": "switch", "group": "basic", "order": 3},
            },
        )

    class I18nClass(BaseI18n):
        """SeTu 翻译键（五语）"""

        meta_description: I18nKey = I18nKey(
            key="SeTu.meta.description",
            default="多图源图片随机获取与搜索模块",
            zh_CN="多图源色图随机获取与搜索模块",
            zh_TW="多圖源色圖隨機取得與搜尋模組",
            en="Image random fetch and search module with multiple sources",
            ja="複数ソースからの画像ランダム取得・検索モジュール",
            ru="Модуль случайной выдачи и поиска изображений из нескольких источников",
        )
        service_get_status: I18nKey = I18nKey(
            key="SeTu.service.get_status",
            default="Query runtime status (current source, R18 switch and retry settings)",
            zh_CN="查询模块运行状态（当前图源、R18 开关与重试配置）",
            zh_TW="查詢模組執行狀態（目前圖源、R18 開關與重試設定）",
            en="Query runtime status (current source, R18 switch and retry settings)",
            ja="実行状態の照会（現在のソース、R18 設定、リトライ設定）",
            ru="Запрос состояния модуля (текущий источник, R18, повторы)",
        )
        config_current_api: I18nKey = I18nKey(
            key="SeTu.config.current_api",
            default="当前图源（lolicon / mossia / anosu）",
            zh_CN="当前图源（lolicon / mossia / anosu）",
            zh_TW="目前圖源（lolicon / mossia / anosu）",
            en="Current image source (lolicon / mossia / anosu)",
            ja="現在の画像ソース（lolicon / mossia / anosu）",
            ru="Текущий источник изображений (lolicon / mossia / anosu)",
        )
        config_max_retries: I18nKey = I18nKey(
            key="SeTu.config.max_retries",
            default="随机图片获取的最大重试次数",
            zh_CN="随机图片获取的最大重试次数",
            zh_TW="隨機圖片取得的最大重試次數",
            en="Maximum retries for random image fetching",
            ja="ランダム画像取得の最大リトライ回数",
            ru="Максимальное число повторов при получении изображения",
        )
        config_r18_pass: I18nKey = I18nKey(
            key="SeTu.config.r18_pass",
            default="是否允许搜索 R18 内容",
            zh_CN="是否允许搜索 R18 内容",
            zh_TW="是否允許搜尋 R18 內容",
            en="Allow R18 content in search",
            ja="検索で R18 コンテンツを許可する",
            ru="Разрешить поиск контента R18",
        )
        command_random_help: I18nKey = I18nKey(
            key="SeTu.command.random_help",
            default="Fetch a random image",
            zh_CN="随机获取一张色图",
            zh_TW="隨機取得一張色圖",
            en="Fetch a random image",
            ja="ランダム画像を1枚取得",
            ru="Получить случайное изображение",
        )
        command_search_help: I18nKey = I18nKey(
            key="SeTu.command.search_help",
            default="Search images interactively",
            zh_CN="交互式搜索色图",
            zh_TW="互動式搜尋色圖",
            en="Search images interactively",
            ja="対話形式で画像を検索",
            ru="Интерактивный поиск изображений",
        )
        command_switch_help: I18nKey = I18nKey(
            key="SeTu.command.switch_help",
            default="Switch the image source API",
            zh_CN="切换图源 API",
            zh_TW="切換圖源 API",
            en="Switch the image source API",
            ja="画像ソース API を切り替える",
            ru="Переключить API источника",
        )
        command_switch_usage: I18nKey = I18nKey(
            key="SeTu.command.switch_usage",
            default="切换api [name]",
            zh_CN="切换api [名称]",
            zh_TW="切換api [名稱]",
            en="切换api [name]",
            ja="切换api [名前]",
            ru="切换api [имя]",
        )
        command_status_help: I18nKey = I18nKey(
            key="SeTu.command.status_help",
            default="Show the module status panel",
            zh_CN="查看模块状态面板",
            zh_TW="檢視模組狀態面板",
            en="Show the module status panel",
            ja="モジュール状態パネルを表示",
            ru="Показать панель состояния модуля",
        )
        common_on: I18nKey = I18nKey(
            key="SeTu.common.on",
            default="On",
            zh_CN="开启",
            zh_TW="開啟",
            en="On",
            ja="オン",
            ru="Вкл",
        )
        common_off: I18nKey = I18nKey(
            key="SeTu.common.off",
            default="Off",
            zh_CN="关闭",
            zh_TW="關閉",
            en="Off",
            ja="オフ",
            ru="Выкл",
        )
        msg_untitled: I18nKey = I18nKey(
            key="SeTu.msg.untitled",
            default="Untitled",
            zh_CN="无标题",
            zh_TW="無標題",
            en="Untitled",
            ja="無題",
            ru="Без названия",
        )
        msg_unknown_author: I18nKey = I18nKey(
            key="SeTu.msg.unknown_author",
            default="Unknown author",
            zh_CN="未知作者",
            zh_TW="未知作者",
            en="Unknown author",
            ja="不明な作者",
            ru="Неизвестный автор",
        )
        msg_random_ack: I18nKey = I18nKey(
            key="SeTu.msg.random_ack",
            default="Got it! Preparing the image for you...",
            zh_CN="收到了喵~正在为您准备图片喵~",
            zh_TW="收到了喵~正在為您準備圖片喵~",
            en="Got it! Preparing the image for you...",
            ja="了解だにゃ〜画像を準備中だにゃ〜",
            ru="Принято! Готовлю изображение...",
        )
        msg_random_failed: I18nKey = I18nKey(
            key="SeTu.msg.random_failed",
            default="Failed to fetch the image after the maximum number of retries",
            zh_CN="图片获取失败，已达到最大重试次数",
            zh_TW="圖片取得失敗，已達到最大重試次數",
            en="Failed to fetch the image after the maximum number of retries",
            ja="画像の取得に失敗しました（最大リトライ回数に到達）",
            ru="Не удалось получить изображение: достигнут лимит повторов",
        )
        msg_image_link: I18nKey = I18nKey(
            key="SeTu.msg.image_link",
            default="Image link: {url}",
            zh_CN="图片链接: {url}",
            zh_TW="圖片連結: {url}",
            en="Image link: {url}",
            ja="画像リンク: {url}",
            ru="Ссылка на изображение: {url}",
        )
        msg_process_failed: I18nKey = I18nKey(
            key="SeTu.msg.process_failed",
            default="Image processing failed: {error}",
            zh_CN="图片处理失败: {error}",
            zh_TW="圖片處理失敗: {error}",
            en="Image processing failed: {error}",
            ja="画像処理に失敗しました: {error}",
            ru="Ошибка обработки изображения: {error}",
        )
        msg_switch_usage: I18nKey = I18nKey(
            key="SeTu.msg.switch_usage",
            default='Current API: {current}\nAvailable APIs: {available}\nUse "切换api [api name]" to switch',
            zh_CN="当前API: {current}\n可用API: {available}\n请使用'切换api [api名称]'来切换",
            zh_TW="目前API: {current}\n可用API: {available}\n請使用「切換api [api名稱]」來切換",
            en='Current API: {current}\nAvailable APIs: {available}\nUse "切换api [api name]" to switch',
            ja="現在のAPI: {current}\n利用可能なAPI: {available}\n「切换api [api名]」で切り替えます",
            ru='Текущий API: {current}\nДоступные API: {available}\nПереключение: "切换api [имя api]"',
        )
        msg_switch_invalid: I18nKey = I18nKey(
            key="SeTu.msg.switch_invalid",
            default="Invalid API name. Available options: {available}",
            zh_CN="无效的API名称，可用选项: {available}",
            zh_TW="無效的API名稱，可用選項: {available}",
            en="Invalid API name. Available options: {available}",
            ja="無効なAPI名です。利用可能な選択肢: {available}",
            ru="Неверное имя API. Доступные варианты: {available}",
        )
        msg_switch_done: I18nKey = I18nKey(
            key="SeTu.msg.switch_done",
            default="Switched to the {api} API",
            zh_CN="已切换至 {api} API",
            zh_TW="已切換至 {api} API",
            en="Switched to the {api} API",
            ja="{api} API に切り替えました",
            ru="Переключено на API {api}",
        )
        msg_status_title: I18nKey = I18nKey(
            key="SeTu.msg.status_title",
            default="=== SeTu module status ===",
            zh_CN="=== 色图模块状态面板 ===",
            zh_TW="=== 色圖模組狀態面板 ===",
            en="=== SeTu module status ===",
            ja="=== 画像モジュール状態パネル ===",
            ru="=== Панель состояния модуля SeTu ===",
        )
        msg_status_current_api: I18nKey = I18nKey(
            key="SeTu.msg.status_current_api",
            default="Current API: {api}",
            zh_CN="当前API: {api}",
            zh_TW="目前API: {api}",
            en="Current API: {api}",
            ja="現在のAPI: {api}",
            ru="Текущий API: {api}",
        )
        msg_status_features: I18nKey = I18nKey(
            key="SeTu.msg.status_features",
            default="Supported features:\n  - Tag search: {tags}\n  - PID search: {pid}\n  - Author search: {author}",
            zh_CN="支持功能:\n  - 标签搜索: {tags}\n  - PID搜索: {pid}\n  - 作者搜索: {author}",
            zh_TW="支援功能:\n  - 標籤搜尋: {tags}\n  - PID搜尋: {pid}\n  - 作者搜尋: {author}",
            en="Supported features:\n  - Tag search: {tags}\n  - PID search: {pid}\n  - Author search: {author}",
            ja="対応機能:\n  - タグ検索: {tags}\n  - PID検索: {pid}\n  - 作者検索: {author}",
            ru="Поддерживаемые функции:\n  - Поиск по тегам: {tags}\n  - Поиск по PID: {pid}\n  - Поиск по автору: {author}",
        )
        msg_status_r18: I18nKey = I18nKey(
            key="SeTu.msg.status_r18",
            default="R18 content: {state}",
            zh_CN="R18内容: {state}",
            zh_TW="R18內容: {state}",
            en="R18 content: {state}",
            ja="R18コンテンツ: {state}",
            ru="Контент R18: {state}",
        )
        msg_status_max_retries: I18nKey = I18nKey(
            key="SeTu.msg.status_max_retries",
            default="Maximum retries: {count}",
            zh_CN="最大重试次数: {count}",
            zh_TW="最大重試次數: {count}",
            en="Maximum retries: {count}",
            ja="最大リトライ回数: {count}",
            ru="Максимум повторов: {count}",
        )
        msg_status_available: I18nKey = I18nKey(
            key="SeTu.msg.status_available",
            default="Available APIs:",
            zh_CN="可用API列表:",
            zh_TW="可用API列表:",
            en="Available APIs:",
            ja="利用可能なAPI一覧:",
            ru="Доступные API:",
        )
        msg_status_api_line: I18nKey = I18nKey(
            key="SeTu.msg.status_api_line",
            default="- {name}: tags {tags} | PID {pid} | author {author}",
            zh_CN="- {name}: 标签{tags} | PID{pid} | 作者{author}",
            zh_TW="- {name}: 標籤{tags} | PID{pid} | 作者{author}",
            en="- {name}: tags {tags} | PID {pid} | author {author}",
            ja="- {name}: タグ{tags} | PID{pid} | 作者{author}",
            ru="- {name}: теги {tags} | PID {pid} | автор {author}",
        )
        msg_status_hint: I18nKey = I18nKey(
            key="SeTu.msg.status_hint",
            default='Use "切换api [name]" to change the current API',
            zh_CN="使用'切换api [名称]'来更改当前API",
            zh_TW="使用「切換api [名稱]」來變更目前API",
            en='Use "切换api [name]" to change the current API',
            ja="「切换api [名前]」で現在のAPIを変更します",
            ru='Для смены текущего API используйте "切换api [имя]"',
        )
        msg_search_in_progress: I18nKey = I18nKey(
            key="SeTu.msg.search_in_progress",
            default="You already have a search in progress. Finish it or wait for the timeout",
            zh_CN="您已经有一个进行中的搜索，请先完成或等待超时",
            zh_TW="您已經有一個進行中的搜尋，請先完成或等待逾時",
            en="You already have a search in progress. Finish it or wait for the timeout",
            ja="進行中の検索があります。完了するかタイムアウトまでお待ちください",
            ru="У вас уже есть активный поиск. Завершите его или дождитесь тайм-аута",
        )
        msg_search_choose_type: I18nKey = I18nKey(
            key="SeTu.msg.search_choose_type",
            default="Choose a search method:\n{options}\n\nReply with a number",
            zh_CN="请选择搜索方式：\n{options}\n\n回复数字选择",
            zh_TW="請選擇搜尋方式：\n{options}\n\n回覆數字選擇",
            en="Choose a search method:\n{options}\n\nReply with a number",
            ja="検索方法を選択してください：\n{options}\n\n番号で返信してください",
            ru="Выберите способ поиска:\n{options}\n\nОтветьте номером",
        )
        msg_search_type_tags: I18nKey = I18nKey(
            key="SeTu.msg.search_type_tags",
            default="1. Search by tag",
            zh_CN="1. 按标签搜索",
            zh_TW="1. 按標籤搜尋",
            en="1. Search by tag",
            ja="1. タグで検索",
            ru="1. Поиск по тегу",
        )
        msg_search_type_pid: I18nKey = I18nKey(
            key="SeTu.msg.search_type_pid",
            default="2. Search by PID",
            zh_CN="2. 按PID搜索",
            zh_TW="2. 按PID搜尋",
            en="2. Search by PID",
            ja="2. PIDで検索",
            ru="2. Поиск по PID",
        )
        msg_search_type_author: I18nKey = I18nKey(
            key="SeTu.msg.search_type_author",
            default="3. Search by author",
            zh_CN="3. 按作者搜索",
            zh_TW="3. 按作者搜尋",
            en="3. Search by author",
            ja="3. 作者で検索",
            ru="3. Поиск по автору",
        )
        msg_search_unsupported_all: I18nKey = I18nKey(
            key="SeTu.msg.search_unsupported_all",
            default="The current API supports no search method",
            zh_CN="当前API不支持任何搜索方式",
            zh_TW="目前API不支援任何搜尋方式",
            en="The current API supports no search method",
            ja="現在のAPIはどの検索方法にも対応していません",
            ru="Текущий API не поддерживает ни один способ поиска",
        )
        msg_search_prompt_tags: I18nKey = I18nKey(
            key="SeTu.msg.search_prompt_tags",
            default="Enter tags separated by spaces:",
            zh_CN="请输入要搜索的标签，多个标签用空格分隔：",
            zh_TW="請輸入要搜尋的標籤，多個標籤用空格分隔：",
            en="Enter tags separated by spaces:",
            ja="検索するタグを入力してください（複数はスペース区切り）：",
            ru="Введите теги через пробел:",
        )
        msg_search_prompt_pid: I18nKey = I18nKey(
            key="SeTu.msg.search_prompt_pid",
            default="Enter PIDs separated by spaces:",
            zh_CN="请输入要搜索的PID，多个PID用空格分隔：",
            zh_TW="請輸入要搜尋的PID，多個PID用空格分隔：",
            en="Enter PIDs separated by spaces:",
            ja="検索するPIDを入力してください（複数はスペース区切り）：",
            ru="Введите PID через пробел:",
        )
        msg_search_prompt_author: I18nKey = I18nKey(
            key="SeTu.msg.search_prompt_author",
            default="Enter the author name:",
            zh_CN="请输入作者名称：",
            zh_TW="請輸入作者名稱：",
            en="Enter the author name:",
            ja="作者名を入力してください：",
            ru="Введите имя автора:",
        )
        msg_search_invalid_option: I18nKey = I18nKey(
            key="SeTu.msg.search_invalid_option",
            default="Enter a valid numeric option",
            zh_CN="请输入有效的数字选项",
            zh_TW="請輸入有效的數字選項",
            en="Enter a valid numeric option",
            ja="有効な数字の選択肢を入力してください",
            ru="Введите корректный числовой вариант",
        )
        msg_search_invalid_tag_count: I18nKey = I18nKey(
            key="SeTu.msg.search_invalid_tag_count",
            default="At most {max} tags are supported",
            zh_CN="最多支持{max}个标签组合",
            zh_TW="最多支援{max}個標籤組合",
            en="At most {max} tags are supported",
            ja="タグの組み合わせは最大{max}個までです",
            ru="Поддерживается не более {max} тегов",
        )
        msg_search_prompt_r18: I18nKey = I18nKey(
            key="SeTu.msg.search_prompt_r18",
            default="Include R18 content? (yes/no)",
            zh_CN="是否包含R18内容？(是/否)",
            zh_TW="是否包含R18內容？(是/否)",
            en="Include R18 content? (yes/no)",
            ja="R18コンテンツを含めますか？(はい/いいえ)",
            ru="Включить контент R18? (да/нет)",
        )
        msg_search_r18_denied: I18nKey = I18nKey(
            key="SeTu.msg.search_r18_denied",
            default="R18 content is disabled for this module. Try non-R18 images instead.",
            zh_CN="小孩子不能看这些哦！看点小孩子该看的捏~",
            zh_TW="小孩子不能看這些哦！看點小孩子該看的捏~",
            en="R18 content is disabled for this module. Try non-R18 images instead.",
            ja="R18コンテンツは無効です。通常の画像をお楽しみください。",
            ru="Контент R18 отключён. Попробуйте изображения без R18.",
        )
        msg_search_prompt_num: I18nKey = I18nKey(
            key="SeTu.msg.search_prompt_num",
            default="How many images? (1-20)",
            zh_CN="要返回多少张图片？(1-20)",
            zh_TW="要傳回多少張圖片？(1-20)",
            en="How many images? (1-20)",
            ja="画像を何枚返しますか？(1-20)",
            ru="Сколько изображений вернуть? (1-20)",
        )
        msg_search_invalid_num_range: I18nKey = I18nKey(
            key="SeTu.msg.search_invalid_num_range",
            default="The count must be between {min} and {max}",
            zh_CN="数量必须在{min}-{max}之间",
            zh_TW="數量必須在{min}-{max}之間",
            en="The count must be between {min} and {max}",
            ja="枚数は{min}〜{max}の範囲で指定してください",
            ru="Количество должно быть от {min} до {max}",
        )
        msg_search_invalid_input: I18nKey = I18nKey(
            key="SeTu.msg.search_invalid_input",
            default="Enter a valid number",
            zh_CN="请输入有效的数字",
            zh_TW="請輸入有效的數字",
            en="Enter a valid number",
            ja="有効な数字を入力してください",
            ru="Введите корректное число",
        )
        msg_search_invalid_pid: I18nKey = I18nKey(
            key="SeTu.msg.search_invalid_pid",
            default="PID must be numeric. Try again",
            zh_CN="PID必须是数字，请重新输入",
            zh_TW="PID必須是數字，請重新輸入",
            en="PID must be numeric. Try again",
            ja="PIDは数字で入力してください",
            ru="PID должен быть числом. Повторите ввод",
        )
        msg_search_unsupported_feature: I18nKey = I18nKey(
            key="SeTu.msg.search_unsupported_feature",
            default="The current API does not support {feature}",
            zh_CN="当前API不支持{feature}",
            zh_TW="目前API不支援{feature}",
            en="The current API does not support {feature}",
            ja="現在のAPIは{feature}に対応していません",
            ru="Текущий API не поддерживает {feature}",
        )
        msg_feature_tags: I18nKey = I18nKey(
            key="SeTu.msg.feature_tags",
            default="tag search",
            zh_CN="标签搜索",
            zh_TW="標籤搜尋",
            en="tag search",
            ja="タグ検索",
            ru="поиск по тегам",
        )
        msg_feature_pid: I18nKey = I18nKey(
            key="SeTu.msg.feature_pid",
            default="PID search",
            zh_CN="PID搜索",
            zh_TW="PID搜尋",
            en="PID search",
            ja="PID検索",
            ru="поиск по PID",
        )
        msg_feature_author: I18nKey = I18nKey(
            key="SeTu.msg.feature_author",
            default="author search",
            zh_CN="作者搜索",
            zh_TW="作者搜尋",
            en="author search",
            ja="作者検索",
            ru="поиск по автору",
        )
        msg_search_searching: I18nKey = I18nKey(
            key="SeTu.msg.search_searching",
            default="Searching images, please wait...",
            zh_CN="正在搜索图片，请稍候...",
            zh_TW="正在搜尋圖片，請稍候...",
            en="Searching images, please wait...",
            ja="画像を検索中です。お待ちください...",
            ru="Идёт поиск изображений, подождите...",
        )
        msg_search_no_results: I18nKey = I18nKey(
            key="SeTu.msg.search_no_results",
            default="No matching images found",
            zh_CN="没有找到符合条件的图片",
            zh_TW="沒有找到符合條件的圖片",
            en="No matching images found",
            ja="条件に合う画像が見つかりませんでした",
            ru="Подходящих изображений не найдено",
        )
        msg_search_results_header: I18nKey = I18nKey(
            key="SeTu.msg.search_results_header",
            default="Images found. Select the ones to view (multiple allowed, space-separated):",
            zh_CN="找到以下图片，请选择要查看的图片(可多选，用空格分隔)：",
            zh_TW="找到以下圖片，請選擇要檢視的圖片(可多選，用空格分隔)：",
            en="Images found. Select the ones to view (multiple allowed, space-separated):",
            ja="画像が見つかりました。表示する画像を選択してください（複数可、スペース区切り）：",
            ru="Найдены изображения. Выберите нужные (можно несколько, через пробел):",
        )
        msg_search_result_item: I18nKey = I18nKey(
            key="SeTu.msg.search_result_item",
            default="{index}. {title} by {author} (PID: {pid})",
            zh_CN="{index}. {title} by {author} (PID: {pid})",
            zh_TW="{index}. {title} by {author} (PID: {pid})",
            en="{index}. {title} by {author} (PID: {pid})",
            ja="{index}. {title}（作者: {author}、PID: {pid}）",
            ru="{index}. {title} — {author} (PID: {pid})",
        )
        msg_search_select_invalid: I18nKey = I18nKey(
            key="SeTu.msg.search_select_invalid",
            default="No valid image selected",
            zh_CN="没有选择有效的图片",
            zh_TW="沒有選擇有效的圖片",
            en="No valid image selected",
            ja="有効な画像が選択されていません",
            ru="Не выбрано ни одного корректного изображения",
        )
        msg_search_timeout: I18nKey = I18nKey(
            key="SeTu.msg.search_timeout",
            default="The search interaction timed out. Send the search command again",
            zh_CN="搜索交互已超时，请重新发送搜索命令",
            zh_TW="搜尋互動已逾時，請重新傳送搜尋命令",
            en="The search interaction timed out. Send the search command again",
            ja="検索の対話がタイムアウトしました。検索コマンドを再送してください",
            ru="Время ожидания поиска истекло. Отправьте команду поиска снова",
        )
        msg_search_failed: I18nKey = I18nKey(
            key="SeTu.msg.search_failed",
            default="Search failed: {error}",
            zh_CN="搜索失败: {error}",
            zh_TW="搜尋失敗: {error}",
            en="Search failed: {error}",
            ja="検索に失敗しました: {error}",
            ru="Ошибка поиска: {error}",
        )
        msg_search_send_failed: I18nKey = I18nKey(
            key="SeTu.msg.search_send_failed",
            default="Failed to send image: {title}",
            zh_CN="图片发送失败: {title}",
            zh_TW="圖片傳送失敗: {title}",
            en="Failed to send image: {title}",
            ja="画像の送信に失敗しました: {title}",
            ru="Не удалось отправить изображение: {title}",
        )

    def __init__(self, sdk: SDK = None):
        self.sdk = sdk
        self.logger = sdk.logger.get_child("SeTu")
        self.client = sdk.client
        self._active_searches: set[str] = set()

        self.logger.info("SeTu 模块初始化完成")

    @staticmethod
    def get_meta() -> ModuleMeta:
        """
        返回模块介绍元信息

        :return: 模块元信息
        """
        return ModuleMeta(
            name="SeTu",
            description={"i18n": "SeTu.meta.description", "default": "多图源图片随机获取与搜索模块"},
            version="1.3.0",
            author="ShanFish",
            group="娱乐",
            tags=["色图", "图片", "搜索"],
            min_sdk_version="2.10.0",
            services=[
                {
                    "name": "get_status",
                    "description": {"i18n": "SeTu.service.get_status", "default": "查询模块运行状态"},
                },
            ],
        )

    @staticmethod
    def get_load_strategy():
        """
        返回模块加载策略

        :return: 立即加载策略
        """
        from ErisPulse.loaders import ModuleLoadStrategy

        return ModuleLoadStrategy(lazy_load=False, priority=0)

    async def on_load(self, event: dict[str, Any]) -> bool:
        """
        模块加载时注册命令与消息处理器

        :param event: 加载事件内容
        :return: 处理结果
        """
        self._register_commands()
        self._register_message_handlers()
        self.logger.info(f"SeTu 模块已加载: {event}")
        return True

    async def on_unload(self, event: dict[str, Any]) -> bool:
        """
        模块卸载时清空搜索交互状态

        :param event: 卸载事件内容
        :return: 处理结果
        """
        self._active_searches.clear()
        self.logger.info(f"SeTu 模块已卸载: {event}")
        return True

    async def get_status(self) -> dict[str, Any]:
        """
        对外服务：返回模块运行状态快照

        :return: 含当前图源、R18 开关、最大重试次数与各图源能力的状态字典
        """
        source = self._current_source()
        return {
            "current_api": source.name,
            "r18_pass": self._r18_allowed(),
            "max_retries": self._max_retries(),
            "apis": {
                name: {
                    "url": item.url,
                    "supports_tags": item.supports_tags,
                    "supports_pid": item.supports_pid,
                    "supports_author": item.supports_author,
                }
                for name, item in self.API_SOURCES.items()
            },
        }

    def _register_commands(self) -> None:
        """注册斜杠命令（命令名与别名沿用 1.2.x）"""

        @command("色图", aliases=["随机色图"], help=i18n.t("SeTu.command.random_help"))
        async def random_image_command(event: Event) -> None:
            await self._handle_random_image(event)

        @command("搜索色图", help=i18n.t("SeTu.command.search_help"))
        async def search_command(event: Event) -> None:
            await self._handle_search(event)

        @command(
            "切换api",
            aliases=["切换API"],
            help=i18n.t("SeTu.command.switch_help"),
            usage=i18n.t("SeTu.command.switch_usage"),
        )
        async def switch_api_command(event: Event) -> None:
            args = event.get_command_args()
            await self._handle_switch_api(event, args[0] if args else "")

        @command("色图状态面板", help=i18n.t("SeTu.command.status_help"))
        async def status_command(event: Event) -> None:
            await self._handle_status_panel(event)

    def _register_message_handlers(self) -> None:
        """注册无前缀文本处理器（兼容 1.2.x 裸文本触发方式）"""

        @message.on_message(regex=r"(?i)^(?:色图|随机色图)$")
        async def random_image_text(event: Event) -> None:
            await self._handle_random_image(event)

        @message.on_message(regex=r"(?i)^搜索色图")
        async def search_text(event: Event) -> None:
            await self._handle_search(event)

        @message.on_message(regex=r"(?i)^切换api")
        async def switch_api_text(event: Event) -> None:
            parts = event.get_text().strip().split()
            await self._handle_switch_api(event, parts[1] if len(parts) > 1 else "")

        @message.on_message(regex=r"(?i)^色图状态面板$")
        async def status_text(event: Event) -> None:
            await self._handle_status_panel(event)

    def _current_source(self) -> APISource:
        """
        当前图源；配置值非法时回退默认图源并记录警告

        :return: 图源描述
        """
        raw = getattr(self.cfg, "current_api", self.DEFAULT_API_NAME)
        name = str(raw or "").strip().lower()
        if name in self.API_SOURCES:
            return self.API_SOURCES[name]
        if name:
            self.logger.warning(f"未知图源 {name!r}，回退 {self.DEFAULT_API_NAME}")
        return self.API_SOURCES[self.DEFAULT_API_NAME]

    def _max_retries(self) -> int:
        """
        随机图片最大重试次数（配置值非法时回退 1）

        :return: 重试次数
        """
        try:
            return max(1, int(self.cfg.max_retries))
        except (TypeError, ValueError):
            return 1

    def _r18_allowed(self) -> bool:
        """
        R18 内容开关

        :return: 是否允许
        """
        return bool(getattr(self.cfg, "r18_pass", False))

    @staticmethod
    def _mark(enabled: bool) -> str:
        """能力标记符号"""
        return "✓" if enabled else "✗"

    def _search_key(self, event: Event) -> str:
        """
        搜索交互的会话键

        :param event: 触发事件
        :return: 会话键
        """
        get_session = getattr(event, "get_session_id", None)
        if callable(get_session):
            return str(get_session())
        return f"{event.get_user_id()}:{event.get_group_id()}"

    async def _reply_text(self, event: Event, text: str) -> None:
        """
        发送文本回复

        :param event: 触发事件
        :param text: 回复内容
        """
        try:
            await event.reply(text)
        except Exception as e:
            self.logger.warning(f"文本发送失败: {e}")

    async def _prompt_and_wait(self, event: Event, prompt: str) -> Event | None:
        """
        发送提示并等待同一会话的用户回复

        :param event: 触发事件
        :param prompt: 提示文本
        :return: 用户回复事件；超时返回 None
        """
        return await event.wait_reply(prompt=prompt, timeout=self.INTERACTION_TIMEOUT_SECS)

    async def _handle_random_image(self, event: Event) -> None:
        """
        随机图片：拉取图片 URL 并按平台能力发送

        :param event: 触发事件
        """
        await self._reply_text(event, i18n.t("SeTu.msg.random_ack"))
        for _ in range(self._max_retries()):
            image_url = await self._fetch_random_image_url()
            if not image_url:
                continue
            if await self._send_image_url(event, image_url):
                return
        await self._reply_text(event, i18n.t("SeTu.msg.random_failed"))

    async def _send_image_url(self, event: Event, image_url: str) -> bool:
        """
        按平台能力发送图片：Html → Markdown → Image（下载后发送）→ 文本链接

        :param event: 触发事件
        :param image_url: 图片 URL
        :return: 是否发送成功
        """
        try:
            if event.supports("Html"):
                await event.reply(f'<img src="{image_url}" />', method="Html")
                return True
            if event.supports("Markdown"):
                await event.reply(f"![]({image_url})", method="Markdown")
                return True
            if event.supports("Image"):
                image_data = await self._download_image(image_url)
                if image_data is None:
                    return False
                await event.reply(image_data, method="Image")
                return True
            await self._reply_text(event, i18n.t("SeTu.msg.image_link", url=image_url))
            return True
        except Exception as e:
            self.logger.warning(f"图片发送失败: {e}")
            return False

    async def _send_selected_images(
        self, event: Event, results: list[dict[str, Any]], selected: list[int]
    ) -> None:
        """
        按选择顺序发送搜索结果中的图片

        :param event: 触发事件
        :param results: 搜索结果列表
        :param selected: 已校验的结果下标
        """
        for index in selected:
            item = results[index]
            if not await self._send_image_url(event, item["url"]):
                await self._reply_text(
                    event,
                    i18n.t("SeTu.msg.search_send_failed", title=item["title"]),
                )
            await asyncio.sleep(self.SEND_INTERVAL_SECS)

    async def _handle_status_panel(self, event: Event) -> None:
        """
        输出模块状态面板

        :param event: 触发事件
        """
        status = await self.get_status()
        source = self.API_SOURCES[status["current_api"]]
        r18_state = i18n.t("SeTu.common.on" if status["r18_pass"] else "SeTu.common.off")
        lines = [
            i18n.t("SeTu.msg.status_title"),
            i18n.t("SeTu.msg.status_current_api", api=source.name),
            i18n.t(
                "SeTu.msg.status_features",
                tags=self._mark(source.supports_tags),
                pid=self._mark(source.supports_pid),
                author=self._mark(source.supports_author),
            ),
            i18n.t("SeTu.msg.status_r18", state=r18_state),
            i18n.t("SeTu.msg.status_max_retries", count=status["max_retries"]),
            "",
            i18n.t("SeTu.msg.status_available"),
            *[
                i18n.t(
                    "SeTu.msg.status_api_line",
                    name=name,
                    tags=self._mark(item.supports_tags),
                    pid=self._mark(item.supports_pid),
                    author=self._mark(item.supports_author),
                )
                for name, item in self.API_SOURCES.items()
            ],
            "",
            i18n.t("SeTu.msg.status_hint"),
        ]
        await self._reply_text(event, "\n".join(lines))

    async def _handle_switch_api(self, event: Event, name: str = "") -> None:
        """
        切换图源并持久化到配置

        :param event: 触发事件
        :param name: 图源名称（空串表示查询用法）
        """
        available = ", ".join(self.API_SOURCES)
        new_name = (name or "").strip().lower()
        if not new_name:
            await self._reply_text(
                event,
                i18n.t(
                    "SeTu.msg.switch_usage",
                    current=self._current_source().name,
                    available=available,
                ),
            )
            return
        if new_name not in self.API_SOURCES:
            await self._reply_text(event, i18n.t("SeTu.msg.switch_invalid", available=available))
            return
        try:
            saved = bool(self.sdk.config.setConfig("SeTu.current_api", new_name))
        except Exception as e:
            self.logger.warning(f"图源配置写入失败: {e}")
            saved = False
        if not saved:
            await self._reply_text(event, i18n.t("SeTu.msg.process_failed", error=new_name))
            return
        await self._reply_text(event, i18n.t("SeTu.msg.switch_done", api=new_name))

    async def _handle_search(self, event: Event) -> None:
        """
        交互式搜索入口：同一会话已有进行中的搜索时仅提示

        :param event: 触发事件
        """
        key = self._search_key(event)
        if key in self._active_searches:
            await self._reply_text(event, i18n.t("SeTu.msg.search_in_progress"))
            return
        self._active_searches.add(key)
        try:
            await self._run_search_flow(event)
        except Exception as e:
            self.logger.error(f"交互搜索出错: {e}")
            await self._reply_text(event, i18n.t("SeTu.msg.search_failed", error=str(e)))
        finally:
            self._active_searches.discard(key)

    async def _run_search_flow(self, event: Event) -> None:
        """
        交互式搜索流程：选择方式 → 收集条件 → 选择结果 → 发送图片

        :param event: 触发事件
        """
        source = self._current_source()
        options = []
        if source.supports_tags:
            options.append(i18n.t("SeTu.msg.search_type_tags"))
        if source.supports_pid:
            options.append(i18n.t("SeTu.msg.search_type_pid"))
        if source.supports_author:
            options.append(i18n.t("SeTu.msg.search_type_author"))
        if not options:
            await self._reply_text(event, i18n.t("SeTu.msg.search_unsupported_all"))
            return

        prompt = i18n.t("SeTu.msg.search_choose_type", options="\n".join(options))
        search_kind = None
        while search_kind is None:
            reply = await self._prompt_and_wait(event, prompt)
            if reply is None:
                await self._reply_text(event, i18n.t("SeTu.msg.search_timeout"))
                return
            text = reply.get_text().strip()
            if text == "1" and source.supports_tags:
                search_kind = "tags"
            elif text == "2" and source.supports_pid:
                search_kind = "pid"
            elif text == "3" and source.supports_author:
                search_kind = "author"
            else:
                prompt = i18n.t("SeTu.msg.search_invalid_option")

        params: dict[str, Any] = {"r18": 0, "num": 1}
        if search_kind == "tags":
            tags = await self._collect_tags(event)
            if tags is _TIMEOUT:
                await self._reply_text(event, i18n.t("SeTu.msg.search_timeout"))
                return
            params["tag"] = tags
            r18 = await self._ask_r18(event)
            if r18 is None:
                await self._reply_text(event, i18n.t("SeTu.msg.search_timeout"))
                return
            params["r18"] = r18
        elif search_kind == "pid":
            pid = await self._collect_pid(event, source)
            if pid is _TIMEOUT:
                await self._reply_text(event, i18n.t("SeTu.msg.search_timeout"))
                return
            if pid is not None:
                params["pid"] = pid
        else:
            reply = await self._prompt_and_wait(event, i18n.t("SeTu.msg.search_prompt_author"))
            if reply is None:
                await self._reply_text(event, i18n.t("SeTu.msg.search_timeout"))
                return
            params["author"] = reply.get_text().strip()
            r18 = await self._ask_r18(event)
            if r18 is None:
                await self._reply_text(event, i18n.t("SeTu.msg.search_timeout"))
                return
            params["r18"] = r18

        num = await self._collect_num(event)
        if num is _TIMEOUT:
            await self._reply_text(event, i18n.t("SeTu.msg.search_timeout"))
            return
        params["num"] = num

        await self._reply_text(event, i18n.t("SeTu.msg.search_searching"))
        results = await self._search_images(params)
        if not results:
            await self._reply_text(event, i18n.t("SeTu.msg.search_no_results"))
            return

        listing = [i18n.t("SeTu.msg.search_results_header")]
        for index, item in enumerate(results, 1):
            listing.append(
                i18n.t(
                    "SeTu.msg.search_result_item",
                    index=index,
                    title=item["title"],
                    author=item["author"],
                    pid=item["pid"],
                )
            )
        reply = await self._prompt_and_wait(event, "\n".join(listing))
        if reply is None:
            await self._reply_text(event, i18n.t("SeTu.msg.search_timeout"))
            return
        selected = self._parse_selection(reply.get_text(), len(results))
        if not selected:
            await self._reply_text(event, i18n.t("SeTu.msg.search_select_invalid"))
            return
        await self._send_selected_images(event, results, selected)

    async def _collect_tags(self, event: Event) -> list[str] | object:
        """
        收集标签搜索条件

        :param event: 触发事件
        :return: 标签列表；超时返回 _TIMEOUT
        """
        prompt = i18n.t("SeTu.msg.search_prompt_tags")
        while True:
            reply = await self._prompt_and_wait(event, prompt)
            if reply is None:
                return _TIMEOUT
            tags = reply.get_text().split()
            if len(tags) > self.MAX_SEARCH_TAGS:
                prompt = i18n.t("SeTu.msg.search_invalid_tag_count", max=self.MAX_SEARCH_TAGS)
                continue
            return tags

    async def _collect_pid(self, event: Event, source: APISource) -> int | list[int] | None | object:
        """
        收集 PID 搜索条件

        :param event: 触发事件
        :param source: 当前图源
        :return: lolicon 返回单个 PID，其余图源返回列表；空输入返回 None；超时返回 _TIMEOUT
        """
        prompt = i18n.t("SeTu.msg.search_prompt_pid")
        while True:
            reply = await self._prompt_and_wait(event, prompt)
            if reply is None:
                return _TIMEOUT
            try:
                pids = [int(token) for token in reply.get_text().split()]
            except ValueError:
                prompt = i18n.t("SeTu.msg.search_invalid_pid")
                continue
            if not pids:
                return None
            return pids[0] if source.name == "lolicon" else pids

    async def _ask_r18(self, event: Event) -> int | None:
        """
        询问是否包含 R18 内容

        :param event: 触发事件
        :return: 1 允许 / 0 不允许；超时返回 None
        """
        reply = await self._prompt_and_wait(event, i18n.t("SeTu.msg.search_prompt_r18"))
        if reply is None:
            return None
        if reply.get_text().strip().lower() in ("是", "yes", "y"):
            if self._r18_allowed():
                return 1
            await self._reply_text(event, i18n.t("SeTu.msg.search_r18_denied"))
        return 0

    async def _collect_num(self, event: Event) -> int | object:
        """
        收集返回图片数量（1-20）

        :param event: 触发事件
        :return: 数量；超时返回 _TIMEOUT
        """
        prompt = i18n.t("SeTu.msg.search_prompt_num")
        while True:
            reply = await self._prompt_and_wait(event, prompt)
            if reply is None:
                return _TIMEOUT
            try:
                value = int(reply.get_text().strip())
            except ValueError:
                prompt = i18n.t("SeTu.msg.search_invalid_input")
                continue
            if not self.MIN_RESULT_COUNT <= value <= self.MAX_RESULT_COUNT:
                prompt = i18n.t(
                    "SeTu.msg.search_invalid_num_range",
                    min=self.MIN_RESULT_COUNT,
                    max=self.MAX_RESULT_COUNT,
                )
                continue
            return value

    def _parse_selection(self, text: str, total: int) -> list[int]:
        """
        解析用户选择的图片序号

        :param text: 用户回复文本
        :param total: 结果总数
        :return: 已校验的结果下标列表
        """
        selected = []
        for token in text.split():
            if not token.isdigit():
                continue
            index = int(token) - 1
            if 0 <= index < total:
                selected.append(index)
        return selected

    async def _search_images(self, params: dict[str, Any]) -> list[dict[str, Any]] | None:
        """
        按当前图源搜索图片（结果统一为 pid/title/author/url）

        :param params: 搜索条件（tag/pid/author/r18/num）
        :return: 结果列表；请求失败返回 None
        """
        source = self._current_source()
        if source.name == "lolicon":
            return await self._search_lolicon(source, params)
        if source.name == "mossia":
            return await self._search_mossia(source, params)
        if source.name == "anosu":
            return await self._search_anosu(source, params)
        self.logger.warning(f"未知图源: {source.name}")
        return None

    async def _fetch_random_image_url(self) -> str | None:
        """
        随机获取一张图片的 URL

        :return: 图片 URL；失败返回 None
        """
        results = await self._search_images({"r18": 0, "num": 1})
        if not results:
            return None
        url = results[0].get("url") or ""
        return url or None

    async def _request_json(self, method: str, url: str, **kwargs: Any) -> Any:
        """
        发送 HTTP 请求并解析 JSON

        :param method: GET / POST
        :param url: 请求地址
        :return: JSON 数据；请求失败返回 None
        """
        try:
            if method == "POST":
                response = await self.client.post(url, timeout=self.REQUEST_TIMEOUT_SECS, **kwargs)
            else:
                response = await self.client.get(url, timeout=self.REQUEST_TIMEOUT_SECS, **kwargs)
            if response.status != 200:
                self.logger.warning(f"请求失败({response.status}): {url}")
                return None
            return await response.json()
        except Exception as e:
            self.logger.warning(f"请求异常: {url}: {e}")
            return None

    async def _download_image(self, url: str) -> bytes | None:
        """
        下载图片内容

        :param url: 图片 URL
        :return: 图片字节；失败返回 None
        """
        try:
            response = await self.client.get(url, timeout=self.REQUEST_TIMEOUT_SECS)
            if response.status != 200:
                self.logger.warning(f"图片下载失败({response.status}): {url}")
                return None
            return await response.read()
        except Exception as e:
            self.logger.warning(f"图片下载异常: {url}: {e}")
            return None

    async def _search_lolicon(
        self, source: APISource, params: dict[str, Any]
    ) -> list[dict[str, Any]] | None:
        """
        lolicon 图源搜索

        :param source: 图源描述
        :param params: 搜索条件
        :return: 结果列表；请求失败返回 None
        """
        query: dict[str, Any] = {
            "r18": int(params.get("r18", 0)),
            "num": int(params.get("num", 1)),
            "size": "original",
        }
        if params.get("tag"):
            query["tag"] = list(params["tag"])
        if params.get("pid") is not None:
            query["pid"] = params["pid"]
        if params.get("author"):
            query["keyword"] = params["author"]
        payload = await self._request_json("GET", source.url, params=query)
        if not isinstance(payload, dict):
            return None
        if payload.get("error"):
            self.logger.warning(f"图源返回错误: {payload.get('error')}")
            return None
        results = []
        for item in payload.get("data") or []:
            urls = item.get("urls") or {}
            results.append(
                {
                    "pid": item.get("pid", 0),
                    "title": item.get("title") or i18n.t("SeTu.msg.untitled"),
                    "author": item.get("author") or i18n.t("SeTu.msg.unknown_author"),
                    "url": urls.get("original", ""),
                }
            )
        return results

    async def _search_mossia(
        self, source: APISource, params: dict[str, Any]
    ) -> list[dict[str, Any]] | None:
        """
        mossia 图源搜索

        :param source: 图源描述
        :param params: 搜索条件
        :return: 结果列表；请求失败返回 None
        """
        body: dict[str, Any] = {
            "r18Type": int(params.get("r18", 0)),
            "num": int(params.get("num", 1)),
            "sizeList": ["original"],
        }
        if params.get("pid") is not None:
            body["pid"] = params["pid"]
        if params.get("author"):
            body["author"] = params["author"]
        payload = await self._request_json("POST", source.url, json=body)
        if not isinstance(payload, dict):
            return None
        if not payload.get("success"):
            self.logger.warning(f"图源返回错误: {payload.get('message', '未知错误')}")
            return None
        results = []
        for item in payload.get("data") or []:
            url = ""
            for url_info in item.get("urlsList") or []:
                if url_info.get("urlSize") == "original":
                    url = url_info.get("url", "")
                    break
            results.append(
                {
                    "pid": item.get("pid", 0),
                    "title": item.get("title") or i18n.t("SeTu.msg.untitled"),
                    "author": item.get("author") or i18n.t("SeTu.msg.unknown_author"),
                    "url": url,
                }
            )
        return results

    async def _search_anosu(
        self, source: APISource, params: dict[str, Any]
    ) -> list[dict[str, Any]] | None:
        """
        anosu 图源搜索

        :param source: 图源描述
        :param params: 搜索条件
        :return: 结果列表；请求失败返回 None
        """
        query: dict[str, Any] = {
            "num": int(params.get("num", 1)),
            "r18": int(params.get("r18", 0)),
            "proxy": "i.pixiv.re",
        }
        if params.get("tag"):
            query["keyword"] = " ".join(str(tag) for tag in params["tag"])
        payload = await self._request_json("GET", source.url, params=query)
        if not isinstance(payload, list):
            return None
        return [
            {
                "pid": item.get("pid", 0),
                "title": item.get("title") or i18n.t("SeTu.msg.untitled"),
                "author": item.get("author") or i18n.t("SeTu.msg.unknown_author"),
                "url": item.get("url", ""),
            }
            for item in payload
            if isinstance(item, dict)
        ]
