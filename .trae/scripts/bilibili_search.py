"""B站视频搜索脚本。

搜索 B站视频，过滤最近两年数据，按收藏量/点赞量/播放量倒排输出。

Usage:
    python .trae/scripts/bilibili_search.py <搜索关键词>

Example:
    python .trae/scripts/bilibili_search.py "Python 教程"
"""

import sys
import json
import re
import time
import io
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import requests

# Windows 控制台编码设置
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


class BilibiliSearcher:
    """B站视频搜索器。"""

    def __init__(self):
        """初始化搜索器。"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.bilibili.com',
            'Origin': 'https://www.bilibili.com',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        })
        # 获取初始 cookie
        try:
            self.session.get('https://www.bilibili.com', timeout=5)
        except:
            pass

    def search(self, keyword: str, page: int = 1, page_size: int = 20) -> List[Dict]:
        """搜索视频。

        Args:
            keyword: 搜索关键词
            page: 页码
            page_size: 每页数量

        Returns:
            视频列表
        """
        url = "https://api.bilibili.com/x/web-interface/search/type"
        params = {
            'search_type': 'video',
            'keyword': keyword,
            'page': page,
            'pagesize': page_size,
            'order': 'totalrank'
        }

        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('code') != 0:
                print(f"API 错误: {data.get('message')}")
                return []

            return data.get('data', {}).get('result', [])
        except Exception as e:
            print(f"搜索失败: {e}")
            return []

    def filter_and_sort(self, videos: List[Dict], months: int = 24) -> List[Dict]:
        """过滤和排序视频。

        Args:
            videos: 视频列表
            months: 月份范围

        Returns:
            过滤排序后的视频列表
        """
        cutoff_date = datetime.now() - timedelta(days=months * 30)
        cutoff_timestamp = cutoff_date.timestamp()

        filtered = []
        for video in videos:
            pubdate = video.get('pubdate', 0)
            if pubdate >= cutoff_timestamp:
                filtered.append(video)

        def sort_key(v):
            favorites = v.get('favorites', 0) or 0
            like = v.get('like', 0) or 0
            play = v.get('play', 0) or 0
            return (favorites, like, play)

        filtered.sort(key=sort_key, reverse=True)
        return filtered

    def format_number(self, num: int) -> str:
        """格式化数字。

        Args:
            num: 数字

        Returns:
            格式化后的字符串
        """
        if not num or num == 0:
            return "-"
        
        if num >= 100000000:
            return f"{num / 100000000:.1f}亿"
        elif num >= 10000:
            return f"{num / 10000:.1f}万"
        else:
            return str(num)

    def clean_title(self, title: str) -> str:
        """清理标题中的 HTML 标签。

        Args:
            title: 原始标题

        Returns:
            清理后的标题
        """
        clean = re.sub(r'<[^>]+>', '', title)
        clean = clean.replace('&quot;', '"').replace('&amp;', '&')
        clean = clean.replace('&lt;', '<').replace('&gt;', '>')
        return clean.strip()

    def format_output(self, videos: List[Dict], keyword: str) -> str:
        """格式化输出。

        Args:
            videos: 视频列表
            keyword: 搜索关键词

        Returns:
            格式化的 Markdown 文本
        """
        lines = [f"## 搜索结果：{keyword}\n"]
        lines.append(f"共找到 {len(videos)} 个视频（最近两年）\n")
        
        lines.append("| 排名 | 标题 | 作者 | 创建时间 | 播放量 | 点赞量 | 收藏量 |")
        lines.append("|------|------|------|----------|--------|--------|--------|")

        for i, video in enumerate(videos, 1):
            title = self.clean_title(video.get('title', ''))
            author = video.get('author', '-')
            bvid = video.get('bvid', '')
            pubdate = video.get('pubdate', 0)
            play = video.get('play', 0) or 0
            like = video.get('like', 0) or 0
            favorites = video.get('favorites', 0) or 0

            if pubdate:
                date_str = datetime.fromtimestamp(pubdate).strftime('%Y-%m-%d')
            else:
                date_str = "-"

            play_str = self.format_number(play)
            like_str = self.format_number(like)
            fav_str = self.format_number(favorites)

            video_url = f"https://www.bilibili.com/video/{bvid}"

            line = f"| {i} | [{title}]({video_url}) | {author} | {date_str} | {play_str} | {like_str} | {fav_str} |"
            lines.append(line)

        print()
        return '\n'.join(lines)

    def search_and_output(self, keyword: str, months: int = 24, min_results: int = 20) -> str:
        """搜索并输出结果。

        Args:
            keyword: 搜索关键词
            months: 月份范围
            min_results: 最少展示数量

        Returns:
            格式化的输出
        """
        print(f"正在搜索: {keyword}")
        
        all_videos = []
        page = 1
        while len(all_videos) < min_results:
            videos = self.search(keyword, page=page, page_size=20)
            if not videos:
                break
            all_videos.extend(videos)
            page += 1
            if page > 5:
                break

        if not all_videos:
            return f"未找到相关视频：{keyword}"

        print(f"找到 {len(all_videos)} 个视频，正在过滤和排序...")
        filtered = self.filter_and_sort(all_videos, months)

        if not filtered:
            return f"最近 {months} 个月内未找到相关视频：{keyword}"

        return self.format_output(filtered, keyword)


def main():
    """主函数。"""
    if len(sys.argv) < 2:
        print("用法: python bilibili_search.py <搜索关键词> [输出文件]")
        print("示例: python bilibili_search.py 'Python 教程'")
        print("示例: python bilibili_search.py 'Python 教程' output.md")
        sys.exit(1)

    keyword = sys.argv[1]
    months = 24
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    searcher = BilibiliSearcher()
    result = searcher.search_and_output(keyword, months)
    print("\n" + result)

    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
        print(f"\n结果已保存到: {output_file}")


if __name__ == "__main__":
    main()
