"""离线测试桩：假 SDK / 假事件 / 假 HTTP 客户端，不触网、不读用户配置。"""

import types


class FakeResponse:
    """HTTP 响应桩"""

    def __init__(self, status: int = 200, payload=None, content: bytes = b""):
        self.status = status
        self._payload = payload
        self._content = content

    async def json(self, **kwargs):
        return self._payload

    async def read(self) -> bytes:
        return self._content


class FakeClient:
    """离线 HTTP 客户端桩：按 (method, url) 返回预置响应并记录调用"""

    def __init__(self):
        self.routes = {}
        self.calls = []

    def add(self, method: str, url: str, response):
        self.routes[(method.upper(), url)] = response

    async def _request(self, method: str, url: str, **kwargs):
        self.calls.append((method.upper(), url, kwargs))
        response = self.routes.get((method.upper(), url))
        if response is None:
            raise RuntimeError(f"unexpected request: {method} {url}")
        if isinstance(response, Exception):
            raise response
        return response

    async def get(self, url: str, **kwargs):
        return await self._request("GET", url, **kwargs)

    async def post(self, url: str, **kwargs):
        return await self._request("POST", url, **kwargs)


class FakeLogger:
    """日志桩"""

    def __init__(self):
        self.records = []

    def get_child(self, name: str):
        return self

    def _log(self, level: str, message: str):
        self.records.append((level, message))

    def trace(self, message):
        self._log("trace", message)

    def debug(self, message):
        self._log("debug", message)

    def info(self, message):
        self._log("info", message)

    def warning(self, message):
        self._log("warning", message)

    def error(self, message):
        self._log("error", message)


class FakeConfigStore:
    """配置存储桩"""

    def __init__(self, values=None):
        self.values = dict(values or {})
        self.writes = []

    def getConfig(self, key, default=None):
        return self.values.get(key, default)

    def setConfig(self, key, value, immediate=False):
        self.values[key] = value
        self.writes.append((key, value))
        return True


class FakeSDK:
    """SDK 桩"""

    def __init__(self, client=None, config=None):
        self.logger = FakeLogger()
        self.client = client or FakeClient()
        self.config = config or FakeConfigStore()
        self.adapter = types.SimpleNamespace()


class FakeEvent:
    """事件桩：记录发送内容，按脚本返回 wait_reply 结果"""

    def __init__(self, text="", user_id="user-1", group_id="", replies=None, supported=("Text",)):
        self.text = text
        self.user_id = user_id
        self.group_id = group_id
        self.scripted_replies = list(replies or [])
        self.supported = set(supported)
        self.sent = []
        self.waits = []

    def get_text(self):
        return self.text

    def get_user_id(self):
        return self.user_id

    def get_group_id(self):
        return self.group_id

    def is_group_message(self):
        return bool(self.group_id)

    def get_session_id(self):
        kind = "group" if self.group_id else "private"
        return f"{kind}:{self.group_id or self.user_id}"

    def get_command_args(self):
        return self.text.split()[1:]

    def supports(self, method: str):
        return method in self.supported

    async def reply(self, content, method="Text", **kwargs):
        self.sent.append((method, content))
        return {"message_id": f"m{len(self.sent)}"}

    async def wait_reply(self, prompt=None, timeout=None, **kwargs):
        self.waits.append((prompt, timeout))
        if prompt is not None:
            self.sent.append(("Text", prompt))
        if not self.scripted_replies:
            return None
        reply = self.scripted_replies.pop(0)
        return FakeEvent(text=reply) if isinstance(reply, str) else reply


def sent_texts(event) -> str:
    """事件桩已发送的文本内容拼接"""
    return "\n".join(str(content) for method, content in event.sent if method == "Text")
