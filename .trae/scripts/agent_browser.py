"""agent-browser Python 封装模块。

提供 Python API 来控制 agent-browser CLI 工具。

Usage:
    from agent_browser import Browser

    browser = Browser()
    browser.open("https://example.com")
    refs = browser.snapshot()
    browser.fill(refs["email"], "user@example.com")
    browser.click(refs["submit"])
    browser.close()
"""

import subprocess
import json
import re
from typing import Dict, List, Optional, Any
from pathlib import Path


class BrowserError(Exception):
    """浏览器操作异常。"""
    pass


class Browser:
    """agent-browser Python 封装类。"""

    def __init__(self, session_name: Optional[str] = None, 
                 profile: Optional[str] = None,
                 auto_connect: bool = False,
                 download_path: Optional[str] = None):
        """初始化浏览器。

        Args:
            session_name: 会话名称（用于持久化）
            profile: 配置文件路径
            auto_connect: 自动连接到运行中的 Chrome
            download_path: 下载目录
        """
        self.session_name = session_name
        self.profile = profile
        self.auto_connect = auto_connect
        self.download_path = download_path
        self._base_cmd = self._build_base_cmd()

    def _build_base_cmd(self) -> List[str]:
        """构建基础命令。"""
        cmd = ["agent-browser"]
        
        if self.session_name:
            cmd.extend(["--session-name", self.session_name])
        if self.profile:
            cmd.extend(["--profile", self.profile])
        if self.auto_connect:
            cmd.append("--auto-connect")
        if self.download_path:
            cmd.extend(["--download-path", self.download_path])
            
        return cmd

    def _run(self, args: List[str], check: bool = True) -> subprocess.CompletedProcess:
        """执行命令。

        Args:
            args: 命令参数
            check: 是否检查返回码

        Returns:
            命令执行结果

        Raises:
            BrowserError: 命令执行失败
        """
        cmd = self._base_cmd + args
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            if check and result.returncode != 0:
                raise BrowserError(f"命令执行失败: {result.stderr}")
            return result
        except subprocess.TimeoutExpired:
            raise BrowserError("命令执行超时")

    def open(self, url: str) -> str:
        """打开网页。

        Args:
            url: 网页地址

        Returns:
            命令输出
        """
        result = self._run(["open", url])
        return result.stdout

    def close(self) -> str:
        """关闭浏览器。

        Returns:
            命令输出
        """
        result = self._run(["close"])
        return result.stdout

    def snapshot(self, interactive: bool = True, 
                 include_cursor: bool = False,
                 selector: Optional[str] = None,
                 as_json: bool = False) -> Dict[str, Any]:
        """获取页面快照。

        Args:
            interactive: 是否只获取可交互元素
            include_cursor: 是否包含鼠标可交互元素
            selector: CSS 选择器（只获取特定元素）
            as_json: 是否返回 JSON 格式

        Returns:
            快照数据
        """
        args = ["snapshot"]
        if interactive:
            args.append("-i")
        if include_cursor:
            args.append("-C")
        if selector:
            args.extend(["-s", selector])
        if as_json:
            args.append("--json")

        result = self._run(args)
        
        if as_json:
            try:
                return json.loads(result.stdout)
            except json.JSONDecodeError:
                return {"raw": result.stdout}
        else:
            # 解析引用
            refs = {}
            for line in result.stdout.split('\n'):
                match = re.match(r'@(\w+)\s+\[([^\]]+)\]\s*(.*)', line)
                if match:
                    ref_id = f"@{match.group(1)}"
                    element_type = match.group(2)
                    label = match.group(3).strip()
                    refs[ref_id] = {
                        "type": element_type,
                        "label": label
                    }
            return {"refs": refs, "raw": result.stdout}

    def click(self, ref: str, new_tab: bool = False) -> str:
        """点击元素。

        Args:
            ref: 元素引用（如 @e1）
            new_tab: 是否在新标签页打开

        Returns:
            命令输出
        """
        args = ["click", ref]
        if new_tab:
            args.append("--new-tab")
        result = self._run(args)
        return result.stdout

    def fill(self, ref: str, text: str) -> str:
        """填写文本（清空后输入）。

        Args:
            ref: 元素引用
            text: 要填写的文本

        Returns:
            命令输出
        """
        result = self._run(["fill", ref, text])
        return result.stdout

    def type_text(self, ref: str, text: str) -> str:
        """输入文本（不清空）。

        Args:
            ref: 元素引用
            text: 要输入的文本

        Returns:
            命令输出
        """
        result = self._run(["type", ref, text])
        return result.stdout

    def select(self, ref: str, option: str) -> str:
        """选择下拉选项。

        Args:
            ref: 元素引用
            option: 选项文本

        Returns:
            命令输出
        """
        result = self._run(["select", ref, option])
        return result.stdout

    def check(self, ref: str) -> str:
        """勾选复选框。

        Args:
            ref: 元素引用

        Returns:
            命令输出
        """
        result = self._run(["check", ref])
        return result.stdout

    def press(self, key: str) -> str:
        """按键。

        Args:
            key: 键名（如 Enter, Tab, Escape）

        Returns:
            命令输出
        """
        result = self._run(["press", key])
        return result.stdout

    def scroll(self, direction: str = "down", amount: int = 500, 
               selector: Optional[str] = None) -> str:
        """滚动页面。

        Args:
            direction: 滚动方向（up/down/left/right）
            amount: 滚动距离（像素）
            selector: CSS 选择器（在特定容器内滚动）

        Returns:
            命令输出
        """
        args = ["scroll", direction, str(amount)]
        if selector:
            args.extend(["--selector", selector])
        result = self._run(args)
        return result.stdout

    def get_text(self, ref: str) -> str:
        """获取元素文本。

        Args:
            ref: 元素引用

        Returns:
            元素文本内容
        """
        result = self._run(["get", "text", ref])
        return result.stdout.strip()

    def get_url(self) -> str:
        """获取当前 URL。

        Returns:
            当前页面 URL
        """
        result = self._run(["get", "url"])
        return result.stdout.strip()

    def get_title(self) -> str:
        """获取页面标题。

        Returns:
            页面标题
        """
        result = self._run(["get", "title"])
        return result.stdout.strip()

    def wait(self, ref: Optional[str] = None, 
             load: Optional[str] = None,
             url_pattern: Optional[str] = None,
             text: Optional[str] = None,
             timeout_ms: Optional[int] = None,
             js_condition: Optional[str] = None) -> str:
        """等待条件满足。

        Args:
            ref: 等待元素出现
            load: 等待加载状态（如 networkidle）
            url_pattern: 等待 URL 匹配
            text: 等待文本出现
            timeout_ms: 等待毫秒数
            js_condition: 等待 JS 条件

        Returns:
            命令输出
        """
        args = ["wait"]
        
        if ref:
            args.append(ref)
        elif load:
            args.extend(["--load", load])
        elif url_pattern:
            args.extend(["--url", url_pattern])
        elif text:
            args.extend(["--text", text])
        elif timeout_ms:
            args.append(str(timeout_ms))
        elif js_condition:
            args.extend(["--fn", js_condition])
            
        result = self._run(args)
        return result.stdout

    def screenshot(self, output_path: Optional[str] = None,
                   full_page: bool = False,
                   annotate: bool = False,
                   format: str = "png",
                   quality: int = 80) -> str:
        """截图。

        Args:
            output_path: 输出文件路径
            full_page: 是否截取全页
            annotate: 是否添加元素标注
            format: 图片格式（png/jpeg）
            quality: 图片质量（jpeg 格式）

        Returns:
            输出文件路径
        """
        args = ["screenshot"]
        
        if output_path:
            args.append(output_path)
        if full_page:
            args.append("--full")
        if annotate:
            args.append("--annotate")
        if format:
            args.extend(["--screenshot-format", format])
        if quality:
            args.extend(["--screenshot-quality", str(quality)])
            
        result = self._run(args)
        return result.stdout.strip()

    def pdf(self, output_path: str) -> str:
        """保存为 PDF。

        Args:
            output_path: 输出文件路径

        Returns:
            命令输出
        """
        result = self._run(["pdf", output_path])
        return result.stdout

    def set_viewport(self, width: int, height: int, scale: int = 1) -> str:
        """设置视口大小。

        Args:
            width: 宽度
            height: 高度
            scale: 像素比例（1=普通，2=Retina）

        Returns:
            命令输出
        """
        args = ["set", "viewport", str(width), str(height)]
        if scale > 1:
            args.append(str(scale))
        result = self._run(args)
        return result.stdout

    def set_device(self, device_name: str) -> str:
        """设置设备模拟。

        Args:
            device_name: 设备名称（如 "iPhone 14"）

        Returns:
            命令输出
        """
        result = self._run(["set", "device", device_name])
        return result.stdout

    def eval_js(self, js_code: str, use_stdin: bool = True) -> str:
        """执行 JavaScript。

        Args:
            js_code: JavaScript 代码
            use_stdin: 是否使用 stdin 输入（避免转义问题）

        Returns:
            执行结果
        """
        if use_stdin:
            result = subprocess.run(
                self._base_cmd + ["eval", "--stdin"],
                input=js_code,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stdout.strip()
        else:
            result = self._run(["eval", js_code])
            return result.stdout.strip()

    def state_save(self, path: str) -> str:
        """保存浏览器状态。

        Args:
            path: 状态文件路径

        Returns:
            命令输出
        """
        result = self._run(["state", "save", path])
        return result.stdout

    def state_load(self, path: str) -> str:
        """加载浏览器状态。

        Args:
            path: 状态文件路径

        Returns:
            命令输出
        """
        result = self._run(["state", "load", path])
        return result.stdout

    def session_list(self) -> str:
        """列出所有会话。

        Returns:
            会话列表
        """
        result = self._run(["session", "list"])
        return result.stdout

    def chain(self, commands: List[str]) -> str:
        """链式执行命令。

        Args:
            commands: 命令列表

        Returns:
            命令输出
        """
        cmd_str = " && ".join(commands)
        result = subprocess.run(
            cmd_str,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode != 0:
            raise BrowserError(f"链式命令执行失败: {result.stderr}")
        return result.stdout


class AuthManager:
    """认证管理器。"""

    def __init__(self):
        """初始化认证管理器。"""
        pass

    def save(self, name: str, url: str, username: str, password: str) -> str:
        """保存认证信息。

        Args:
            name: 认证名称
            url: 登录 URL
            username: 用户名
            password: 密码

        Returns:
            命令输出
        """
        result = subprocess.run(
            ["agent-browser", "auth", "save", name, 
             "--url", url, "--username", username],
            input=password,
            capture_output=True,
            text=True
        )
        return result.stdout

    def login(self, name: str) -> str:
        """使用保存的认证登录。

        Args:
            name: 认证名称

        Returns:
            命令输出
        """
        result = subprocess.run(
            ["agent-browser", "auth", "login", name],
            capture_output=True,
            text=True
        )
        return result.stdout

    def list(self) -> str:
        """列出所有认证。

        Returns:
            认证列表
        """
        result = subprocess.run(
            ["agent-browser", "auth", "list"],
            capture_output=True,
            text=True
        )
        return result.stdout

    def delete(self, name: str) -> str:
        """删除认证。

        Args:
            name: 认证名称

        Returns:
            命令输出
        """
        result = subprocess.run(
            ["agent-browser", "auth", "delete", name],
            capture_output=True,
            text=True
        )
        return result.stdout
