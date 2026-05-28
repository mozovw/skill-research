# xiaohongshu-skills API 接口文档

本文档详细描述了 xiaohongshu-skills 技能中使用的所有 API 接口。

---

## 基础信息

### 认证方式

| 认证类型 | 说明 |
|----------|------|
| cookie | - 文件路径必须使用绝对路径
- 敏感内容通过文件传递，不内联到命令行参数
- Chrome Pro... |
| TOKEN | ```bash
python scripts/cli.py get-feed-detail \
  ... |
| token | ```bash
python scripts/cli.py get-feed-detail \
  ... |
| auth | | 技能 | 说明 | 核心能力 |
|------|------|----------|
| **... |
| cookie | | `check-login` | 检查登录状态，返回用户昵称和小红书号 |
| `login` |... |
| TOKEN | # 5. 查看笔记详情
python scripts/cli.py get-feed-detail ... |
| token | # 5. 查看笔记详情
python scripts/cli.py get-feed-detail ... |
| auth | 按优先级判断用户意图，路由到对应子技能：

1. **认证相关**（"登录 / 检查登录 / 切换账... |
| cookie | | `cli.py send-code --phone <号码>` | 手机登录第一步：发送验证码 ... |
| token |             page,
            args.feed_id,
      ... |
| cookie | 

def cmd_delete_cookies(args: argparse.Namespace)... |
| token | 

def post_comment(page: Page, feed_id: str, xsec_... |
| COOKIE |     优先级：
    1. /tmp/cookies.json（向后兼容）
    2. COO... |
| cookie | """Cookie 文件持久化，对应 Go cookies/cookies.go。"""

from... |
| token |     page: Page,
    feed_id: str,
    xsec_token: ... |
| token | 

def _prepare_page(page: Page, feed_id: str, xsec... |
| auth |         page.wait_for_load()

    # 直接等待登录状态或登录容器出... |
| auth | PHONE_INPUT = "label.phone input"
GET_CODE_BUTTON ... |
| token | @dataclass
class Feed:
    xsec_token: str = ""
  ... |
| token | 

def make_feed_detail_url(feed_id: str, xsec_toke... |
| token | 

def get_user_profile(page: Page, user_id: str, x... |
| auth | ---
name: xhs-auth
description: |
  小红书认证管理技能。检查登录... |
| cookie | | `send-code --phone` | 发送手机验证码 |
| `verify-code -... |
| TOKEN | ```bash
python scripts/cli.py get-feed-detail \
  ... |
| token | ```bash
python scripts/cli.py get-feed-detail \
  ... |
| TOKEN | python scripts/cli.py get-feed-detail \
  --feed-i... |
| token | 
- 所有操作需要已登录的 Chrome 浏览器。
- `feed_id` 和 `xsec_toke... |
| auth | ## 失败处理

- **未登录**：提示用户先执行登录（参考 xhs-auth）。
- **搜索无... |
| TOKEN | python scripts/cli.py post-comment \
  --feed-id 6... |
| token | 
- **评论和回复内容必须经过用户确认后才能发送**。
- 所有互动操作需要 `feed_id` ... |
| auth | ## 失败处理

- **未登录**：提示先登录（参考 xhs-auth）。
- **笔记不可访问*... |
| auth | 
- **Exit code 0**：成功。输出 JSON 包含 `success`, `title... |

---

## 接口列表

### account_manager.py

#### 1. default

**接口地址**: `default`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\account_manager.py`

**代码上下文**:

```
    """加载账号配置。"""
    if not _ACCOUNTS_FILE.exists():
        return {"default": "", "accounts": {}}
    with open(_ACCOUNTS_FILE, encoding="utf-8") as f:
        return json.load(f)


def _save_config(config: dict) -> None:
```

#### 2. accounts

**接口地址**: `accounts`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\account_manager.py`

**代码上下文**:

```
# 账号配置文件路径
_CONFIG_DIR = Path.home() / ".xhs"
_ACCOUNTS_FILE = _CONFIG_DIR / "accounts.json"

# 命名账号端口起始值（默认账号使用 9222）
_NAMED_PORT_START = 9223


```

#### 3. description

**接口地址**: `description`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\account_manager.py`

**代码上下文**:

```
            {
                "name": name,
                "description": info.get("description", ""),
                "is_default": name == default,
                "profile_dir": get_profile_dir(name),
                "port": info.get("port", _NAMED_PORT_START),
            }
        )
```

#### 4. port

**接口地址**: `port`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\account_manager.py`

**代码上下文**:

```
"""多账号管理，对应独立的账号配置管理。"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
```

### chrome_launcher.py

#### 1. webSocketDebuggerUrl

**接口地址**: `webSocketDebuggerUrl`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\chrome_launcher.py`

**代码上下文**:

```
        resp = requests.get(f"http://127.0.0.1:{port}/json/version", timeout=2)
        if resp.status_code == 200:
            ws_url = resp.json().get("webSocketDebuggerUrl")
            if ws_url:
                import websockets.sync.client

                ws = websockets.sync.client.connect(ws_url)
                ws.send(json.dumps({"id": 1, "method": "Browser.close"}))
```

### cli.py

#### 1. 请输入验证码: 

**接口地址**: `请输入验证码: `

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\cli.py`

**代码上下文**:

```
        else:
            try:
                code = input("请输入验证码: ").strip()
            except EOFError:
                _output(
                    {"success": False, "error": "未收到验证码输入"},
                    exit_code=2,
                )
```

### publish_pipeline.py

#### 1. exit_code

**接口地址**: `exit_code`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\publish_pipeline.py`

**代码上下文**:

```
                        "action": "switched_to_headed",
                        "message": "已切换到有窗口模式，请在浏览器中扫码登录",
                        "exit_code": 1,
                    }

                return {
                    "success": False,
                    "error": "未登录",
```

### test_headless_login.py

#### 1. chrome_launcher.has_display

**接口地址**: `chrome_launcher.has_display`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\test_headless_login.py`

**代码上下文**:

```

        with (
            patch("chrome_launcher.has_display", return_value=False),
            patch("chrome_launcher.ensure_chrome", return_value=True) as mock_ensure,
            patch("xhs.cdp.Browser", return_value=mock_browser_inst),
        ):
            import cli
            cli._connect(_make_args())
```

#### 2. chrome_launcher.ensure_chrome

**接口地址**: `chrome_launcher.ensure_chrome`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\test_headless_login.py`

**代码上下文**:

```
        with (
            patch("chrome_launcher.has_display", return_value=False),
            patch("chrome_launcher.ensure_chrome", return_value=True) as mock_ensure,
            patch("xhs.cdp.Browser", return_value=mock_browser_inst),
        ):
            import cli
            cli._connect(_make_args())

```

#### 3. xhs.cdp.Browser

**接口地址**: `xhs.cdp.Browser`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\test_headless_login.py`

**代码上下文**:

```
            patch("chrome_launcher.has_display", return_value=False),
            patch("chrome_launcher.ensure_chrome", return_value=True) as mock_ensure,
            patch("xhs.cdp.Browser", return_value=mock_browser_inst),
        ):
            import cli
            cli._connect(_make_args())

        mock_ensure.assert_called_once_with(port=9222, headless=True)
```

#### 4. chrome_launcher.restart_chrome

**接口地址**: `chrome_launcher.restart_chrome`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\test_headless_login.py`

**代码上下文**:

```
            patch("chrome_launcher.has_display", return_value=has_display_value),
            patch("chrome_launcher.ensure_chrome", return_value=True),
            patch("chrome_launcher.restart_chrome") as mock_restart,
            patch("xhs.cdp.Browser", return_value=mock_browser_inst),
            patch("xhs.login.send_phone_code", side_effect=[RateLimitError(), True]),
            pytest.raises(SystemExit),  # _output 会 sys.exit
        ):
            import cli
```

#### 5. xhs.login.send_phone_code

**接口地址**: `xhs.login.send_phone_code`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\test_headless_login.py`

**代码上下文**:

```
            patch("chrome_launcher.restart_chrome") as mock_restart,
            patch("xhs.cdp.Browser", return_value=mock_browser_inst),
            patch("xhs.login.send_phone_code", side_effect=[RateLimitError(), True]),
            pytest.raises(SystemExit),  # _output 会 sys.exit
        ):
            import cli
            cli.cmd_send_code(_make_args(phone="13800138000"))

```

### cdp.py

#### 1. id

**接口地址**: `id`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```

from .errors import CDPError, ElementNotFoundError
from .stealth import STEALTH_JS, build_ua_override

logger = logging.getLogger(__name__)


class CDPClient:
```

#### 2. result

**接口地址**: `result`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
                if "error" in data:
                    raise CDPError(f"CDP 错误: {data['error']}")
                return data.get("result", {})
        raise CDPError(f"等待 CDP 响应超时 (id={msg_id})")

    def close(self) -> None:
        import contextlib

```

#### 3. value

**接口地址**: `value`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
            raise CDPError(f"JS 执行异常: {result['exceptionDetails']}")
        remote_obj = result.get("result", {})
        return remote_obj.get("value")

    def evaluate_function(self, function_body: str, *args: Any) -> Any:
        """执行 JavaScript 函数并返回结果。

        function_body 是一个完整的函数体，如 `() => { return 1; }`
```

#### 4. subtype

**接口地址**: `subtype`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
        )
        remote_obj = result.get("result", {})
        if remote_obj.get("subtype") == "null" or remote_obj.get("type") == "undefined":
            return None
        return remote_obj.get("objectId")

    def query_selector_all(self, selector: str) -> list[str]:
        """查找多个元素，返回 objectId 列表。"""
```

#### 5. type

**接口地址**: `type`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
        )
        remote_obj = result.get("result", {})
        if remote_obj.get("subtype") == "null" or remote_obj.get("type") == "undefined":
            return None
        return remote_obj.get("objectId")

    def query_selector_all(self, selector: str) -> list[str]:
        """查找多个元素，返回 objectId 列表。"""
```

#### 6. objectId

**接口地址**: `objectId`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```

    def query_selector(self, selector: str) -> str | None:
        """查找单个元素，返回 objectId 或 None。"""
        result = self._send_session(
            "Runtime.evaluate",
            {
                "expression": f"document.querySelector({json.dumps(selector)})",
                "returnByValue": False,
```

#### 7. nodeId

**接口地址**: `nodeId`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
    def set_file_input(self, selector: str, files: list[str]) -> None:
        """设置文件输入框的文件（通过 CDP DOM.setFileInputFiles）。"""
        # 先获取 nodeId
        doc = self._send_session("DOM.getDocument", {"depth": 0})
        root_node_id = doc["root"]["nodeId"]
        result = self._send_session(
            "DOM.querySelector",
            {"nodeId": root_node_id, "selector": selector},
```

#### 8. data

**接口地址**: `data`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
            except TimeoutError:
                break
            data = json.loads(raw)
            if data.get("id") == msg_id:
                if "error" in data:
                    raise CDPError(f"CDP 错误: {data['error']}")
                return data.get("result", {})
        raise CDPError(f"等待 CDP 响应超时 (id={msg_id})")
```

#### 9. Browser

**接口地址**: `Browser`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
"""CDP WebSocket 客户端（Browser, Page, Element），对应 Go browser/browser.go + go-rod API。

通过原生 WebSocket 与 Chrome DevTools Protocol 通信，实现浏览器自动化控制。
"""

from __future__ import annotations
```

#### 10. url

**接口地址**: `url`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
    """底层 CDP WebSocket 通信客户端。"""

    def __init__(self, ws_url: str) -> None:
        self._ws = ws_client.connect(ws_url, max_size=50 * 1024 * 1024)
        self._id = 0
        self._callbacks: dict[int, Any] = {}

    def send(self, method: str, params: dict | None = None) -> dict:
```

#### 11. sessionId

**接口地址**: `sessionId`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\cdp.py`

**代码上下文**:

```
            "id": self._id_counter,
            "method": method,
            "sessionId": self.session_id,
        }
        if params:
            msg["params"] = params
        self._ws.send(json.dumps(msg))
        return self._wait_session(self._id_counter)
```

### feed_detail.py

#### 1. note

**接口地址**: `note`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\feed_detail.py`

**代码上下文**:

```
(() => {
    if (window.__INITIAL_STATE__ &&
        window.__INITIAL_STATE__.note &&
        window.__INITIAL_STATE__.note.noteDetailMap) {
        return JSON.stringify(window.__INITIAL_STATE__.note.noteDetailMap);
    }
    return "";
})()
```

#### 2. comments

**接口地址**: `comments`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\feed_detail.py`

**代码上下文**:

```
    feed_id: str,
    xsec_token: str,
    load_all_comments: bool = False,
    config: CommentLoadConfig | None = None,
) -> FeedDetailResponse:
    """获取 Feed 详情（含评论）。

    Args:
```

### like_favorite.py

#### 1. interactInfo

**接口地址**: `interactInfo`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\like_favorite.py`

**代码上下文**:

```
        raise NoFeedDetailError()

    interact = detail.get("note", {}).get("interactInfo", {})
    return interact.get("liked", False), interact.get("collected", False)


def _prepare_page(page: Page, feed_id: str, xsec_token: str) -> None:
    """导航到 feed 详情页。"""
```

#### 2. liked

**接口地址**: `liked`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\like_favorite.py`

**代码上下文**:

```

    Returns:
        (liked, collected)

    Raises:
        NoFeedDetailError: 无法获取状态。
    """
    result = page.evaluate(_GET_INTERACT_STATE_JS)
```

#### 3. collected

**接口地址**: `collected`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\like_favorite.py`

**代码上下文**:

```

    Returns:
        (liked, collected)

    Raises:
        NoFeedDetailError: 无法获取状态。
    """
    result = page.evaluate(_GET_INTERACT_STATE_JS)
```

### types.py

#### 1. imageScene

**接口地址**: `imageScene`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    def from_dict(cls, d: dict) -> ImageInfo:
        return cls(
            image_scene=d.get("imageScene", ""),
            url=d.get("url", ""),
        )


@dataclass
```

#### 2. duration

**接口地址**: `duration`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
@dataclass
class VideoCapability:
    duration: int = 0  # 秒

    @classmethod
    def from_dict(cls, d: dict) -> VideoCapability:
        return cls(duration=d.get("duration", 0))

```

#### 3. capa

**接口地址**: `capa`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
@dataclass
class Video:
    capa: VideoCapability = field(default_factory=VideoCapability)

    @classmethod
    def from_dict(cls, d: dict) -> Video:
        return cls(capa=VideoCapability.from_dict(d.get("capa", {})))

```

#### 4. width

**接口地址**: `width`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
@dataclass
class Cover:
    width: int = 0
    height: int = 0
    url: str = ""
    file_id: str = ""
    url_pre: str = ""
    url_default: str = ""
```

#### 5. height

**接口地址**: `height`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
class Cover:
    width: int = 0
    height: int = 0
    url: str = ""
    file_id: str = ""
    url_pre: str = ""
    url_default: str = ""
    info_list: list[ImageInfo] = field(default_factory=list)
```

#### 6. fileId

**接口地址**: `fileId`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            height=d.get("height", 0),
            url=d.get("url", ""),
            file_id=d.get("fileId", ""),
            url_pre=d.get("urlPre", ""),
            url_default=d.get("urlDefault", ""),
            info_list=[ImageInfo.from_dict(i) for i in d.get("infoList", [])],
        )

```

#### 7. urlPre

**接口地址**: `urlPre`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            url=d.get("url", ""),
            file_id=d.get("fileId", ""),
            url_pre=d.get("urlPre", ""),
            url_default=d.get("urlDefault", ""),
            info_list=[ImageInfo.from_dict(i) for i in d.get("infoList", [])],
        )


```

#### 8. urlDefault

**接口地址**: `urlDefault`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            file_id=d.get("fileId", ""),
            url_pre=d.get("urlPre", ""),
            url_default=d.get("urlDefault", ""),
            info_list=[ImageInfo.from_dict(i) for i in d.get("infoList", [])],
        )


@dataclass
```

#### 9. infoList

**接口地址**: `infoList`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            url_pre=d.get("urlPre", ""),
            url_default=d.get("urlDefault", ""),
            info_list=[ImageInfo.from_dict(i) for i in d.get("infoList", [])],
        )


@dataclass
class User:
```

#### 10. userId

**接口地址**: `userId`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    def from_dict(cls, d: dict) -> User:
        return cls(
            user_id=d.get("userId", ""),
            nickname=d.get("nickname", ""),
            nick_name=d.get("nickName", ""),
            avatar=d.get("avatar", ""),
        )

```

#### 11. nickname

**接口地址**: `nickname`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
class User:
    user_id: str = ""
    nickname: str = ""
    nick_name: str = ""
    avatar: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> User:
```

#### 12. nickName

**接口地址**: `nickName`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            user_id=d.get("userId", ""),
            nickname=d.get("nickname", ""),
            nick_name=d.get("nickName", ""),
            avatar=d.get("avatar", ""),
        )


@dataclass
```

#### 13. avatar

**接口地址**: `avatar`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    nickname: str = ""
    nick_name: str = ""
    avatar: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> User:
        return cls(
            user_id=d.get("userId", ""),
```

#### 14. likedCount

**接口地址**: `likedCount`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
        return cls(
            liked=d.get("liked", False),
            liked_count=d.get("likedCount", ""),
            shared_count=d.get("sharedCount", ""),
            comment_count=d.get("commentCount", ""),
            collected_count=d.get("collectedCount", ""),
            collected=d.get("collected", False),
        )
```

#### 15. sharedCount

**接口地址**: `sharedCount`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            liked=d.get("liked", False),
            liked_count=d.get("likedCount", ""),
            shared_count=d.get("sharedCount", ""),
            comment_count=d.get("commentCount", ""),
            collected_count=d.get("collectedCount", ""),
            collected=d.get("collected", False),
        )

```

#### 16. commentCount

**接口地址**: `commentCount`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            liked_count=d.get("likedCount", ""),
            shared_count=d.get("sharedCount", ""),
            comment_count=d.get("commentCount", ""),
            collected_count=d.get("collectedCount", ""),
            collected=d.get("collected", False),
        )


```

#### 17. collectedCount

**接口地址**: `collectedCount`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            shared_count=d.get("sharedCount", ""),
            comment_count=d.get("commentCount", ""),
            collected_count=d.get("collectedCount", ""),
            collected=d.get("collected", False),
        )


@dataclass
```

#### 18. video

**接口地址**: `video`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    interact_info: InteractInfo = field(default_factory=InteractInfo)
    cover: Cover = field(default_factory=Cover)
    video: Video | None = None

    @classmethod
    def from_dict(cls, d: dict) -> NoteCard:
        video_data = d.get("video")
        return cls(
```

#### 19. displayTitle

**接口地址**: `displayTitle`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
        return cls(
            type=d.get("type", ""),
            display_title=d.get("displayTitle", ""),
            user=User.from_dict(d.get("user", {})),
            interact_info=InteractInfo.from_dict(d.get("interactInfo", {})),
            cover=Cover.from_dict(d.get("cover", {})),
            video=Video.from_dict(video_data) if video_data else None,
        )
```

#### 20. user

**接口地址**: `user`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
@dataclass
class User:
    user_id: str = ""
    nickname: str = ""
    nick_name: str = ""
    avatar: str = ""

    @classmethod
```

#### 21. cover

**接口地址**: `cover`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    user: User = field(default_factory=User)
    interact_info: InteractInfo = field(default_factory=InteractInfo)
    cover: Cover = field(default_factory=Cover)
    video: Video | None = None

    @classmethod
    def from_dict(cls, d: dict) -> NoteCard:
        video_data = d.get("video")
```

#### 22. xsecToken

**接口地址**: `xsecToken`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    def from_dict(cls, d: dict) -> Feed:
        return cls(
            xsec_token=d.get("xsecToken", ""),
            id=d.get("id", ""),
            model_type=d.get("modelType", ""),
            note_card=NoteCard.from_dict(d.get("noteCard", {})),
            index=d.get("index", 0),
        )
```

#### 23. modelType

**接口地址**: `modelType`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            xsec_token=d.get("xsecToken", ""),
            id=d.get("id", ""),
            model_type=d.get("modelType", ""),
            note_card=NoteCard.from_dict(d.get("noteCard", {})),
            index=d.get("index", 0),
        )

    def to_dict(self) -> dict:
```

#### 24. noteCard

**接口地址**: `noteCard`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            id=d.get("id", ""),
            model_type=d.get("modelType", ""),
            note_card=NoteCard.from_dict(d.get("noteCard", {})),
            index=d.get("index", 0),
        )

    def to_dict(self) -> dict:
        """序列化为 JSON 兼容的字典。"""
```

#### 25. index

**接口地址**: `index`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    model_type: str = ""
    note_card: NoteCard = field(default_factory=NoteCard)
    index: int = 0

    @classmethod
    def from_dict(cls, d: dict) -> Feed:
        return cls(
            xsec_token=d.get("xsecToken", ""),
```

#### 26. livePhoto

**接口地址**: `livePhoto`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            url_default=d.get("urlDefault", ""),
            url_pre=d.get("urlPre", ""),
            live_photo=d.get("livePhoto", False),
        )


@dataclass
class Comment:
```

#### 27. noteId

**接口地址**: `noteId`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
        return cls(
            id=d.get("id", ""),
            note_id=d.get("noteId", ""),
            content=d.get("content", ""),
            like_count=d.get("likeCount", ""),
            create_time=d.get("createTime", 0),
            ip_location=d.get("ipLocation", ""),
            liked=d.get("liked", False),
```

#### 28. content

**接口地址**: `content`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    id: str = ""
    note_id: str = ""
    content: str = ""
    like_count: str = ""
    create_time: int = 0
    ip_location: str = ""
    liked: bool = False
    user_info: User = field(default_factory=User)
```

#### 29. likeCount

**接口地址**: `likeCount`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            note_id=d.get("noteId", ""),
            content=d.get("content", ""),
            like_count=d.get("likeCount", ""),
            create_time=d.get("createTime", 0),
            ip_location=d.get("ipLocation", ""),
            liked=d.get("liked", False),
            user_info=User.from_dict(d.get("userInfo", {})),
            sub_comment_count=d.get("subCommentCount", ""),
```

#### 30. createTime

**接口地址**: `createTime`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            content=d.get("content", ""),
            like_count=d.get("likeCount", ""),
            create_time=d.get("createTime", 0),
            ip_location=d.get("ipLocation", ""),
            liked=d.get("liked", False),
            user_info=User.from_dict(d.get("userInfo", {})),
            sub_comment_count=d.get("subCommentCount", ""),
            sub_comments=[cls.from_dict(c) for c in d.get("subComments", []) or []],
```

#### 31. ipLocation

**接口地址**: `ipLocation`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            like_count=d.get("likeCount", ""),
            create_time=d.get("createTime", 0),
            ip_location=d.get("ipLocation", ""),
            liked=d.get("liked", False),
            user_info=User.from_dict(d.get("userInfo", {})),
            sub_comment_count=d.get("subCommentCount", ""),
            sub_comments=[cls.from_dict(c) for c in d.get("subComments", []) or []],
            show_tags=d.get("showTags", []) or [],
```

#### 32. userInfo

**接口地址**: `userInfo`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            ip_location=d.get("ipLocation", ""),
            liked=d.get("liked", False),
            user_info=User.from_dict(d.get("userInfo", {})),
            sub_comment_count=d.get("subCommentCount", ""),
            sub_comments=[cls.from_dict(c) for c in d.get("subComments", []) or []],
            show_tags=d.get("showTags", []) or [],
        )

```

#### 33. subCommentCount

**接口地址**: `subCommentCount`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            liked=d.get("liked", False),
            user_info=User.from_dict(d.get("userInfo", {})),
            sub_comment_count=d.get("subCommentCount", ""),
            sub_comments=[cls.from_dict(c) for c in d.get("subComments", []) or []],
            show_tags=d.get("showTags", []) or [],
        )

    def to_dict(self) -> dict:
```

#### 34. subComments

**接口地址**: `subComments`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            user_info=User.from_dict(d.get("userInfo", {})),
            sub_comment_count=d.get("subCommentCount", ""),
            sub_comments=[cls.from_dict(c) for c in d.get("subComments", []) or []],
            show_tags=d.get("showTags", []) or [],
        )

    def to_dict(self) -> dict:
        result: dict = {
```

#### 35. showTags

**接口地址**: `showTags`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            sub_comment_count=d.get("subCommentCount", ""),
            sub_comments=[cls.from_dict(c) for c in d.get("subComments", []) or []],
            show_tags=d.get("showTags", []) or [],
        )

    def to_dict(self) -> dict:
        result: dict = {
            "id": self.id,
```

#### 36. list

**接口地址**: `list`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    url_pre: str = ""
    url_default: str = ""
    info_list: list[ImageInfo] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict) -> Cover:
        return cls(
            width=d.get("width", 0),
```

#### 37. cursor

**接口地址**: `cursor`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
class CommentList:
    list_: list[Comment] = field(default_factory=list)
    cursor: str = ""
    has_more: bool = False

    @classmethod
    def from_dict(cls, d: dict) -> CommentList:
        return cls(
```

#### 38. hasMore

**接口地址**: `hasMore`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            list_=[Comment.from_dict(c) for c in d.get("list", []) or []],
            cursor=d.get("cursor", ""),
            has_more=d.get("hasMore", False),
        )


@dataclass
class FeedDetail:
```

#### 39. title

**接口地址**: `title`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
class NoteCard:
    type: str = ""
    display_title: str = ""
    user: User = field(default_factory=User)
    interact_info: InteractInfo = field(default_factory=InteractInfo)
    cover: Cover = field(default_factory=Cover)
    video: Video | None = None

```

#### 40. desc

**接口地址**: `desc`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    xsec_token: str = ""
    title: str = ""
    desc: str = ""
    type: str = ""
    time: int = 0
    ip_location: str = ""
    user: User = field(default_factory=User)
    interact_info: InteractInfo = field(default_factory=InteractInfo)
```

#### 41. time

**接口地址**: `time`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    content: str = ""
    like_count: str = ""
    create_time: int = 0
    ip_location: str = ""
    liked: bool = False
    user_info: User = field(default_factory=User)
    sub_comment_count: str = ""
    sub_comments: list[Comment] = field(default_factory=list)
```

#### 42. imageList

**接口地址**: `imageList`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            user=User.from_dict(d.get("user", {})),
            interact_info=InteractInfo.from_dict(d.get("interactInfo", {})),
            image_list=[DetailImageInfo.from_dict(i) for i in d.get("imageList", []) or []],
        )

    def to_dict(self) -> dict:
        return {
            "noteId": self.note_id,
```

#### 43. gender

**接口地址**: `gender`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
@dataclass
class UserBasicInfo:
    gender: int = 0
    ip_location: str = ""
    desc: str = ""
    imageb: str = ""
    nickname: str = ""
    images: str = ""
```

#### 44. imageb

**接口地址**: `imageb`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    ip_location: str = ""
    desc: str = ""
    imageb: str = ""
    nickname: str = ""
    images: str = ""
    red_id: str = ""

    @classmethod
```

#### 45. images

**接口地址**: `images`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
    imageb: str = ""
    nickname: str = ""
    images: str = ""
    red_id: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> UserBasicInfo:
        return cls(
```

#### 46. redId

**接口地址**: `redId`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
            nickname=d.get("nickname", ""),
            images=d.get("images", ""),
            red_id=d.get("redId", ""),
        )


@dataclass
class UserInteraction:
```

#### 47. name

**接口地址**: `name`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
class User:
    user_id: str = ""
    nickname: str = ""
    nick_name: str = ""
    avatar: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> User:
```

#### 48. count

**接口地址**: `count`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\types.py`

**代码上下文**:

```
class InteractInfo:
    liked: bool = False
    liked_count: str = ""
    shared_count: str = ""
    comment_count: str = ""
    collected_count: str = ""
    collected: bool = False

```

### user_profile.py

#### 1. basicInfo

**接口地址**: `basicInfo`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\user_profile.py`

**代码上下文**:

```
    # 解析用户信息
    user_page_data = json.loads(user_data_result)
    basic_info = UserBasicInfo.from_dict(user_page_data.get("basicInfo", {}))
    interactions = [UserInteraction.from_dict(i) for i in user_page_data.get("interactions", [])]

    # 解析帖子（双重数组，展平）
    notes_feeds_raw = json.loads(notes_result)
    feeds: list[Feed] = []
```

#### 2. interactions

**接口地址**: `interactions`

**来源文件**: `xiaohongshu-skills\skills-autoclaw-cc.xiaohongshu-skills-master-6767107a1041ba3f6730584038be6fe6606fc47e\scripts\xhs\user_profile.py`

**代码上下文**:

```
    user_page_data = json.loads(user_data_result)
    basic_info = UserBasicInfo.from_dict(user_page_data.get("basicInfo", {}))
    interactions = [UserInteraction.from_dict(i) for i in user_page_data.get("interactions", [])]

    # 解析帖子（双重数组，展平）
    notes_feeds_raw = json.loads(notes_result)
    feeds: list[Feed] = []
    for feed_group in notes_feeds_raw:
```

---

## 常量定义

| 常量名 | 值 |
|--------|-----|
| `_CONFIG_DIR` | `Path.home() / ".xhs"` |
| `_ACCOUNTS_FILE` | `_CONFIG_DIR / "accounts.json"` |
| `_NAMED_PORT_START` | `9223` |
| `DEFAULT_PORT` | `9222` |
| `_USER_AGENT` | `(` |
| `_IMAGE_EXTENSIONS` | `{".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"}` |
| `_DEFAULT_LOCK_FILE` | `os.path.join(os.path.expanduser("~"), ".xhs", "run.lock")` |
| `MAX_TITLE_LENGTH` | `20` |
| `_EXTRACT_FEEDS_JS` | `"""` |
| `_INACCESSIBLE_KEYWORDS` | `[` |
| `_SCAN_QRCODE_KEYWORDS` | `[` |
| `_REPLY_COUNT_RE` | `re.compile(r"展开\s*(\d+)\s*条回复")` |
| `_TOTAL_COMMENT_RE` | `re.compile(r"共(\d+)条评论")` |
| `_EXTRACT_DETAIL_JS` | `"""` |
| `DEFAULT_MAX_ATTEMPTS` | `500` |
| `STAGNANT_LIMIT` | `20` |
| `MIN_SCROLL_DELTA` | `10` |
| `MAX_CLICK_PER_ROUND` | `3` |
| `STAGNANT_CHECK_THRESHOLD` | `2` |
| `LARGE_SCROLL_TRIGGER` | `5` |
| `BUTTON_CLICK_INTERVAL` | `3` |
| `FINAL_SPRINT_PUSH_COUNT` | `15` |
| `HUMAN_DELAY` | `(300, 700)` |
| `REACTION_TIME` | `(300, 800)` |
| `HOVER_TIME` | `(100, 300)` |
| `READ_TIME` | `(500, 1200)` |
| `SHORT_READ` | `(600, 1200)` |
| `SCROLL_WAIT` | `(100, 200)` |
| `POST_SCROLL` | `(300, 500)` |
| `INACCESSIBLE_KEYWORDS` | `[` |
| `_GET_INTERACT_STATE_JS` | `"""` |
| `_QR_DIR` | `os.path.join(tempfile.gettempdir(), "xhs")` |
| `_QR_FILE` | `os.path.join(_QR_DIR, "login_qrcode.png")` |
| `_AUTO_FORMAT_WAIT` | `3.0` |
| `_TEMPLATE_WAIT_ROUNDS` | `15` |
| `_PAGE_LOAD_WAIT` | `3.0` |
| `_EXTRACT_SEARCH_JS` | `"""` |
| `LOGIN_STATUS` | `".main-container .user .link-wrapper .channel"` |
| `QRCODE_IMG` | `".qrcode-img"` |
| `LOGIN_CONTAINER` | `".login-container"` |
| `PHONE_INPUT` | `"label.phone input"` |
| `GET_CODE_BUTTON` | `"span.code-button"` |
| `CODE_INPUT` | `"label.auth-code input"` |
| `PHONE_LOGIN_SUBMIT` | `".input-container button.submit"` |
| `AGREE_CHECKBOX` | `".agree-icon .icon-wrapper"` |
| `AGREE_CHECKBOX_CHECKED` | `".agree-icon .icon-wrapper.agreed"` |
| `LOGIN_ERR_MSG` | `".err-msg"` |
| `FILTER_BUTTON` | `"div.filter"` |
| `FILTER_PANEL` | `"div.filter-panel"` |
| `COMMENTS_CONTAINER` | `".comments-container"` |

---

**文档版本**: 1.0.0  
**最后更新**: 2026-05-12  
**基于版本**: xiaohongshu-skills
