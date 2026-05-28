"""小红书笔记搜索脚本。

搜索小红书笔记，按收藏量倒排输出。

Usage:
    python .trae/scripts/xiaohongshu_search.py <搜索关键词>

Example:
    python .trae/scripts/xiaohongshu_search.py "Python 教程"
"""

import sys
import os
import io
import json
import time
import hashlib
import random
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path
from urllib.parse import quote

try:
    from xhshow import Xhshow
    HAS_XHSHOW = True
except ImportError:
    HAS_XHSHOW = False

# Windows 控制台编码设置
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def format_number(num_str: str) -> str:
    """格式化数字。

    Args:
        num_str: 数字字符串

    Returns:
        格式化后的字符串
    """
    if not num_str or num_str == '0':
        return "-"
    
    try:
        num = int(num_str)
    except (ValueError, TypeError):
        return num_str or "-"
    
    if num >= 100000000:
        return f"{num / 100000000:.1f}亿"
    elif num >= 10000:
        return f"{num / 10000:.1f}万"
    else:
        return str(num)


def format_timestamp(ts: int) -> str:
    """格式化时间戳。

    Args:
        ts: 时间戳（秒或毫秒）

    Returns:
        YYYY-MM-DD 格式
    """
    if not ts:
        return "-"
    
    try:
        # 如果是毫秒时间戳，转换为秒
        if ts > 1e12:
            ts = ts / 1000
        return datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
    except (ValueError, OSError, OverflowError):
        return "-"


def extract_note_info(item: Dict) -> Dict:
    """从搜索结果项中提取笔记信息。

    Args:
        item: 搜索结果项

    Returns:
        包含笔记信息的字典
    """
    # 笔记 ID
    note_id = item.get('id', '')
    
    # xsec_token（用于构建链接）
    xsec_token = item.get('xsec_token', '')
    
    # note_card 包含实际数据
    note_card = item.get('note_card', {})
    
    # 标题
    title = note_card.get('display_title', '') or '-'
    
    # 作者信息
    user = note_card.get('user', {})
    author = user.get('nickname', '') or user.get('nick_name', '') or '-'
    
    # 互动数据
    interact_info = note_card.get('interact_info', {})
    
    liked_count = interact_info.get('liked_count', '')
    collected_count = interact_info.get('collected_count', '')
    comment_count = interact_info.get('comment_count', '')
    
    # 时间信息：从 note_id 中提取（小红书 note_id 是 hex 格式，前 8 位是时间戳）
    time_value = 0
    if note_id and len(note_id) >= 8:
        try:
            # note_id 前 8 位字符转时间戳（需要特殊解码）
            # 实际上小红书 ID 格式复杂，这里使用近似方法
            # 尝试将 ID 作为 hex 解析
            timestamp_hex = note_id[:8]
            time_value = int(timestamp_hex, 16)
            # 如果是秒级时间戳，应该 > 1e9
            if time_value < 1e9:
                time_value = 0
        except (ValueError, TypeError):
            time_value = 0
    
    # 构建链接
    if note_id:
        if xsec_token:
            url = f"https://www.xiaohongshu.com/explore/{note_id}?xsec_token={xsec_token}"
        else:
            url = f"https://www.xiaohongshu.com/explore/{note_id}"
    else:
        url = ''
    
    return {
        'note_id': note_id,
        'xsec_token': xsec_token,
        'title': title,
        'author': author,
        'liked_count': liked_count,
        'collected_count': collected_count,
        'comment_count': comment_count,
        'time': time_value,
        'url': url,
    }


def filter_by_time(notes: List[Dict], months: int = 24) -> List[Dict]:
    """过滤最近 N 个月内的笔记。

    Args:
        notes: 笔记列表
        months: 月份范围

    Returns:
        过滤后的笔记列表
    """
    cutoff_date = datetime.now() - timedelta(days=months * 30)
    cutoff_timestamp = cutoff_date.timestamp()
    
    filtered = []
    for note in notes:
        time_value = note.get('time', 0)
        
        # 如果是毫秒时间戳，转换为秒
        if time_value and time_value > 1e12:
            time_value = time_value / 1000
        
        if time_value and time_value >= cutoff_timestamp:
            filtered.append(note)
    
    return filtered


def format_output(notes: List[Dict], keyword: str) -> str:
    """格式化输出。

    Args:
        notes: 笔记列表
        keyword: 搜索关键词

    Returns:
        格式化的 Markdown 文本
    """
    lines = [f"## 搜索结果：{keyword}\n"]
    lines.append(f"共找到 {len(notes)} 个笔记（最近两年）\n")
    
    # 表头
    lines.append("| 排名 | 标题 | 作者 | 创建时间 | 点赞数 | 收藏数 | 评论数 |")
    lines.append("|------|------|------|----------|--------|--------|--------|")

    for i, note in enumerate(notes, 1):
        title = note.get('title', '-') or '-'
        author = note.get('author', '-') or '-'
        url = note.get('url', '')
        
        # 格式化时间
        time_value = note.get('time', 0)
        date_str = format_timestamp(time_value) if time_value else '-'
        
        # 格式化数字
        liked_str = format_number(note.get('liked_count', ''))
        collected_str = format_number(note.get('collected_count', ''))
        comment_str = format_number(note.get('comment_count', ''))
        
        # 构建链接
        if url and title:
            title_link = f"[{title}]({url})"
        elif title:
            title_link = title
        else:
            title_link = '-'
        
        # 表格行
        line = f"| {i} | {title_link} | {author} | {date_str} | {liked_str} | {collected_str} | {comment_str} |"
        lines.append(line)

    return '\n'.join(lines)


class XiaohongshuSearcher:
    """小红书搜索器。"""

    def __init__(self, cookie_file: Optional[str] = None):
        """初始化搜索器。

        Args:
            cookie_file: Cookie 文件路径（JSON 格式）
        """
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.xiaohongshu.com',
            'Origin': 'https://www.xiaohongshu.com',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        })
        
        self.cookie_dict = {}
        self.a1_value = ""
        self.xs_client = None
        
        # 加载 cookie
        if cookie_file and os.path.exists(cookie_file):
            self._load_cookies(cookie_file)
        else:
            # 尝试默认路径
            default_cookie_path = os.path.join(os.path.dirname(__file__), '.xhs_cookies.json')
            if os.path.exists(default_cookie_path):
                self._load_cookies(default_cookie_path)
        
        # 初始化 xhshow 签名器
        if HAS_XHSHOW and self.a1_value:
            try:
                self.xs_client = Xhshow()
            except Exception as e:
                print(f"xhshow 初始化失败: {e}")

    def _load_cookies(self, cookie_file: str) -> None:
        """从文件加载 cookie。

        Args:
            cookie_file: Cookie 文件路径
        """
        try:
            with open(cookie_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            
            if isinstance(cookies, dict):
                self.cookie_dict = cookies
                for name, value in cookies.items():
                    self.session.cookies.set(name, value)
                    if name == 'a1':
                        self.a1_value = value
            elif isinstance(cookies, list):
                for cookie in cookies:
                    if isinstance(cookie, dict):
                        name = cookie.get('name', '')
                        value = cookie.get('value', '')
                        self.session.cookies.set(name, value)
                        self.cookie_dict[name] = value
                        if name == 'a1':
                            self.a1_value = value
            
            print(f"已加载 Cookie 文件: {cookie_file}")
        except Exception as e:
            print(f"加载 Cookie 失败: {e}")

    def search(self, keyword: str, page: int = 1, page_size: int = 20) -> List[Dict]:
        """搜索笔记。

        Args:
            keyword: 搜索关键词
            page: 页码
            page_size: 每页数量

        Returns:
            笔记列表
        """
        uri = "/api/sns/web/v1/search/notes"
        
        payload = {
            "keyword": keyword,
            "page": page,
            "page_size": page_size,
            "search_id": self._generate_search_id(),
            "sort": "general",
            "note_type": 0,
            "ext_flags": [],
            "image_formats": ["jpg", "webp", "avif"]
        }
        
        try:
            # 生成签名
            timestamp = time.time()
            timestamp_str = str(int(timestamp * 1000))
            
            if self.xs_client and self.cookie_dict:
                # 使用 xhshow 生成完整签名 headers
                sign_headers = self.xs_client.sign_headers_post(
                    uri=uri,
                    cookies=self.cookie_dict,
                    payload=payload
                )
                # 合并 headers
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Referer': 'https://www.xiaohongshu.com',
                    'Origin': 'https://www.xiaohongshu.com',
                    'Accept': 'application/json, text/plain, */*',
                    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                    'Content-Type': 'application/json;charset=UTF-8',
                }
                headers.update(sign_headers)
                
                # 构建 cookie 字符串
                cookie_str = "; ".join([f"{k}={v}" for k, v in self.cookie_dict.items()])
                headers['Cookie'] = cookie_str
            else:
                # 备用签名（简化版）
                headers = {
                    'X-S': self._generate_simple_sign(timestamp_str),
                    'X-T': timestamp_str,
                }
            
            # 发送请求
            payload_str = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
            response = requests.post(
                f"https://edith.xiaohongshu.com{uri}",
                data=payload_str.encode('utf-8'),
                headers=headers,
                timeout=10
            )
            
            response.raise_for_status()
            data = response.json()
            
            # 调试输出
            if data.get('code') != 0:
                error_msg = data.get('msg', '未知错误')
                if '登录' in error_msg or 'login' in error_msg.lower():
                    print(f"需要登录：{error_msg}")
                    print("请提供 Cookie 文件（使用 --cookie 参数或放置在 .trae/scripts/.xhs_cookies.json）")
                elif '异常' in error_msg or '风控' in error_msg:
                    print(f"账号异常/风控：{error_msg}")
                    print("建议：更换 Cookie 或稍后再试")
                else:
                    print(f"API 错误: {error_msg}")
                return []
            
            items = data.get('data', {}).get('items', [])
            if not items:
                # 打印响应以便调试
                print(f"API 返回空结果，响应: {json.dumps(data, ensure_ascii=False)[:200]}")
            return items
        except Exception as e:
            print(f"搜索失败: {e}")
            return []

    def _generate_simple_sign(self, timestamp: str) -> str:
        """生成简化版签名（备用）。"""
        sign_str = f"timestamp={timestamp}&device_id=xhs-pc-web"
        return hashlib.md5(sign_str.encode()).hexdigest()

    def _generate_search_id(self) -> str:
        """生成搜索 ID。
        
        参考小红书搜索 ID 生成算法：时间戳 << 64 + 随机数，然后转为 base36
        """
        import base64
        
        # 生成时间戳（毫秒）左移 64 位 + 随机数
        e = int(time.time() * 1000) << 64
        t = int(random.uniform(0, 2147483646))
        value = e + t
        
        # 转为 base36
        return self._base36_encode(value).lower()
    
    def _base36_encode(self, number: int, alphabet: str = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ') -> str:
        """将整数转为 base36 字符串。"""
        if not isinstance(number, int):
            raise TypeError('number must be an integer')
        
        base36 = ''
        sign = ''
        
        if number < 0:
            sign = '-'
            number = -number
        
        if 0 <= number < len(alphabet):
            return sign + alphabet[number]
        
        while number != 0:
            number, i = divmod(number, len(alphabet))
            base36 = alphabet[i] + base36
        
        return sign + base36

    def search_and_output(self, keyword: str, max_results: int = 20, months: int = 24) -> str:
        """搜索并输出结果。

        Args:
            keyword: 搜索关键词
            max_results: 最大结果数量
            months: 时间范围（月）

        Returns:
            格式化的输出
        """
        print(f"正在搜索: {keyword}")
        
        all_notes = []
        page = 1
        
        while len(all_notes) < max_results * 2:
            items = self.search(keyword, page=page, page_size=20)
            if not items:
                break
            
            for item in items:
                # 跳过非笔记项
                if item.get('model_type') != 'note':
                    continue
                
                note_info = extract_note_info(item)
                if note_info['note_id']:
                    all_notes.append(note_info)
            
            page += 1
            if page > 5:
                break
        
        if not all_notes:
            return f"未找到相关笔记：{keyword}"
        
        # 过滤时间范围
        filtered_notes = filter_by_time(all_notes, months)
        
        if not filtered_notes:
            return f"最近 {months} 个月内未找到相关笔记：{keyword}"
        
        # 按收藏量排序（降序）
        def sort_key(note):
            try:
                collected = int(note.get('collected_count', 0) or 0)
            except (ValueError, TypeError):
                collected = 0
            return collected
        
        filtered_notes.sort(key=sort_key, reverse=True)
        
        # 限制结果数量
        result_notes = filtered_notes[:max_results]
        
        return format_output(result_notes, keyword)


def main():
    """主函数。"""
    import argparse
    
    parser = argparse.ArgumentParser(description='小红书笔记搜索')
    parser.add_argument('keyword', help='搜索关键词')
    parser.add_argument('output_file', nargs='?', help='输出文件路径（可选）')
    parser.add_argument('--cookie', help='Cookie 文件路径（JSON 格式）')
    
    args = parser.parse_args()

    searcher = XiaohongshuSearcher(cookie_file=args.cookie)
    result = searcher.search_and_output(args.keyword)
    print("\n" + result)

    # 如果没有指定输出文件，自动生成文件名
    output_file = args.output_file
    if not output_file:
        # 使用关键词作为文件名（替换特殊字符）
        safe_keyword = "".join(c for c in args.keyword if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_keyword = safe_keyword.replace(' ', '_')
        output_file = f"xiaohongshu_search_{safe_keyword}.md"

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(result)
    print(f"\n结果已保存到: {output_file}")


if __name__ == "__main__":
    main()
