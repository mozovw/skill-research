#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""微信公众号文章搜索 - Markdown 列表输出版

通过 Sogou Weixin 搜索页抓取文章列表，以 Markdown 列表格式输出。

用法:
    python .trae/scripts/wechat_article_search.py <搜索关键词>
    python .trae/scripts/wechat_article_search.py <搜索关键词> -n 20
"""

import argparse
import datetime
import json
import re
import time
import urllib.parse
from typing import Dict, List, Optional, Tuple

import requests
from bs4 import BeautifulSoup

SEARCH_URL = "https://weixin.sogou.com/weixin"
DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)
UA_POOL = [
    DEFAULT_UA,
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Edg/124.0.2478.97",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.3 Safari/605.1.15",
]


def _safe_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())


def _normalize_result_url(href: str) -> str:
    h = (href or "").strip()
    if h.startswith("/"):
        return "https://weixin.sogou.com" + h
    return h


def _ua_candidates(ua: str, ua_rotate: bool) -> List[str]:
    fixed = (ua or "").strip()
    if fixed:
        return [fixed]
    if ua_rotate:
        return UA_POOL[:]
    return [DEFAULT_UA]


def _request_with_retry(
    url: str,
    *,
    params: Optional[Dict[str, str]] = None,
    timeout: float = 15.0,
    allow_redirects: bool = True,
    ua_candidates: Optional[List[str]] = None,
    retries: int = 1,
    retry_delay: float = 0.3,
) -> Tuple[Optional[requests.Response], str]:
    uas = ua_candidates[:] if ua_candidates else [DEFAULT_UA]
    tries = max(1, int(retries))
    last_error = ""

    for i in range(tries):
        ua = uas[i % len(uas)]
        headers = {"User-Agent": ua, "Referer": "https://weixin.sogou.com/"}
        try:
            r = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=timeout,
                allow_redirects=allow_redirects,
            )
            r.raise_for_status()
            return r, ua
        except Exception as e:
            last_error = str(e)
            if i < tries - 1:
                time.sleep(max(0.0, float(retry_delay)))
    return None, last_error


def _extract_real_from_url(u: str) -> Optional[str]:
    if not u:
        return None
    p = urllib.parse.urlparse(u)
    qs = urllib.parse.parse_qs(p.query)
    for k in ("url", "target", "target_url"):
        if k in qs and qs[k]:
            v = (qs[k][0] or "").strip()
            if v.startswith("http://") or v.startswith("https://"):
                return v
    return None


def _resolve_real_url(
    url: str,
    timeout: float = 10.0,
    ua_candidates: Optional[List[str]] = None,
    sleep_s: float = 0.2,
    retries: int = 1,
    retry_delay: float = 0.3,
) -> Optional[str]:
    direct = _extract_real_from_url(url)
    if direct:
        return direct

    r, _ = _request_with_retry(
        url,
        timeout=timeout,
        allow_redirects=False,
        ua_candidates=ua_candidates,
        retries=retries,
        retry_delay=retry_delay,
    )
    if not r:
        return None
    time.sleep(max(0.0, sleep_s))
    loc = r.headers.get("Location", "").strip()
    if not loc:
        return None
    if loc.startswith("/"):
        loc = "https://weixin.sogou.com" + loc
    out = _extract_real_from_url(loc) or loc
    return _normalize_result_url(out)


def _parse_publish_time(li: BeautifulSoup) -> str:
    t = _safe_text((li.select_one("span.s2") or li).get_text(" ", strip=True))
    if t and "document.write" not in t:
        return t

    script_node = li.select_one("div.s-p span.s2 script")
    raw = (script_node.get_text(" ", strip=True) if script_node else "") or ""
    m = re.search(r"timeConvert\(\s*'?(\d{9,13})'?\s*\)", raw)
    if not m:
        return ""
    ts = int(m.group(1))
    if ts > 10_000_000_000:
        ts = ts // 1000
    try:
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return ""


def _parse_search_html(html: str, limit: int) -> List[Dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    out: List[Dict[str, str]] = []
    seen = set()

    for li in soup.select(".news-box ul.news-list > li"):
        if len(out) >= limit:
            break
        a = li.select_one("div.txt-box h3 a")
        if not a:
            continue
        title = _safe_text(a.get_text(" ", strip=True))
        href = _normalize_result_url(a.get("href") or "")
        summary = _safe_text((li.select_one("p.txt-info") or li).get_text(" ", strip=True))
        source = _safe_text(
            (li.select_one("div.s-p .all-time-y2") or li.select_one("a.account") or li.select_one("span.s-p")).get_text(" ", strip=True)
            if (li.select_one("div.s-p .all-time-y2") or li.select_one("a.account") or li.select_one("span.s-p"))
            else ""
        )
        pub = _parse_publish_time(li)

        if not title or not href:
            continue
        k = (title.lower(), href)
        if k in seen:
            continue
        seen.add(k)
        out.append(
            {
                "title": title,
                "url": href,
                "summary": summary,
                "publish_time": pub,
                "source_account": source,
            }
        )

    if not out:
        for a in soup.select("h3 a"):
            if len(out) >= limit:
                break
            href = _normalize_result_url(a.get("href") or "")
            title = _safe_text(a.get_text(" ", strip=True))
            if not href or not title:
                continue
            if (
                "weixin.sogou.com/link" not in href
                and "mp.weixin.qq.com" not in href
                and not href.startswith("https://weixin.sogou.com/link?")
            ):
                continue
            k = (title.lower(), href)
            if k in seen:
                continue
            seen.add(k)
            out.append(
                {
                    "title": title,
                    "url": href,
                    "summary": "",
                    "publish_time": "",
                    "source_account": "",
                }
            )
    return out


def search_wechat(
    query: str,
    num: int = 10,
    resolve_url: bool = False,
    timeout: float = 15.0,
    ua: str = "",
    ua_rotate: bool = False,
    retries: int = 1,
    retry_delay: float = 0.3,
) -> List[Dict[str, str]]:
    n = max(1, min(int(num), 50))
    ua_cands = _ua_candidates(ua, ua_rotate)
    
    all_items = []
    max_pages = 5  # 最多翻 5 页
    items_per_page = 10  # 搜狗微信每页固定 10 条
    
    # 翻页获取所有结果
    for page in range(1, max_pages + 1):
        if len(all_items) >= n:
            break
            
        params = {"type": "2", "query": query, "page": str(page)}
        r, err = _request_with_retry(
            SEARCH_URL,
            params=params,
            timeout=timeout,
            allow_redirects=True,
            ua_candidates=ua_cands,
            retries=retries,
            retry_delay=retry_delay,
        )
        if not r:
            if page == 1:
                raise RuntimeError("搜索请求失败: %s" % (err or "unknown"))
            break  # 后续页面失败则停止
        
        items = _parse_search_html(r.text, n)
        if not items:
            break  # 没有更多结果
        
        all_items.extend(items)
        
        # 页间延迟避免触发反爬
        if page < max_pages:
            time.sleep(1.0)
    
    # 按创建时间倒序排序
    def parse_time(item):
        pub_time = item.get("publish_time", "")
        if pub_time:
            try:
                return datetime.datetime.strptime(pub_time, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                pass
        return datetime.datetime.min
    
    all_items.sort(key=parse_time, reverse=True)
    
    # 只返回前 n 条
    all_items = all_items[:n]

    if resolve_url:
        for it in all_items:
            real = _resolve_real_url(
                it.get("url", ""),
                timeout=timeout,
                ua_candidates=ua_cands,
                retries=retries,
                retry_delay=retry_delay,
            ) or ""
            if real:
                it["url"] = real

    return all_items


def filter_by_time(items: List[Dict[str, str]], months: int = 24) -> List[Dict[str, str]]:
    """过滤最近 N 个月内的文章。

    Args:
        items: 文章列表
        months: 月份范围

    Returns:
        过滤后的文章列表
    """
    cutoff_date = datetime.datetime.now() - datetime.timedelta(days=months * 30)

    filtered = []
    for item in items:
        pub_time = item.get("publish_time", "")
        if pub_time:
            try:
                dt = datetime.datetime.strptime(pub_time, "%Y-%m-%d %H:%M:%S")
                if dt >= cutoff_date:
                    filtered.append(item)
            except ValueError:
                filtered.append(item)
        else:
            filtered.append(item)

    return filtered


def format_markdown(items: List[Dict[str, str]], query: str) -> str:
    items_with_time = []
    for item in items:
        pub_time = item.get("publish_time", "")
        if pub_time:
            try:
                dt = datetime.datetime.strptime(pub_time, "%Y-%m-%d %H:%M:%S")
                items_with_time.append((dt, item))
            except ValueError:
                items_with_time.append((datetime.datetime.min, item))
        else:
            items_with_time.append((datetime.datetime.min, item))

    items_with_time.sort(key=lambda x: x[0], reverse=True)

    lines = [f"## 搜索结果：{query}\n"]
    lines.append(f"共找到 {len(items)} 条结果（最近两年）\n")
    lines.append("| 序号 | 标题 | 公众号 | 摘要 | 发布时间 |")
    lines.append("|------|------|--------|------|----------|")

    for i, (_, item) in enumerate(items_with_time, 1):
        title = item.get("title", "")
        url = item.get("url", "")
        source = item.get("source_account", "")
        summary = item.get("summary", "")
        pub_time = item.get("publish_time", "")

        title_link = f"[{title}]({url})" if url else title
        summary_short = summary[:50] + "..." if len(summary) > 50 else summary

        lines.append(f"| {i} | {title_link} | {source} | {summary_short} | {pub_time} |")

    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="搜索微信公众号文章，以 Markdown 列表格式输出")
    ap.add_argument("query", help="搜索关键词")
    ap.add_argument("-n", "--num", type=int, default=20, help="返回条数（默认 20，最大 50）")
    ap.add_argument("-o", "--output", default="", help="输出文件路径（可选）")
    ap.add_argument("-r", "--resolve-url", action="store_true", help="尝试解析微信真实文章链接")
    ap.add_argument("--ua", default="", help="自定义 User-Agent")
    ap.add_argument("--ua-rotate", action="store_true", help="启用内置 User-Agent 轮换")
    ap.add_argument("--retries", type=int, default=1, help="每个请求最大重试次数（默认 1）")
    ap.add_argument("--retry-delay", type=float, default=0.3, help="重试间隔秒数（默认 0.3）")
    ap.add_argument("--timeout", type=float, default=15.0, help="请求超时秒数（默认 15）")
    args = ap.parse_args()

    try:
        items = search_wechat(
            query=args.query.strip(),
            num=args.num,
            resolve_url=bool(args.resolve_url),
            timeout=float(args.timeout),
            ua=args.ua,
            ua_rotate=bool(args.ua_rotate),
            retries=max(1, int(args.retries)),
            retry_delay=max(0.0, float(args.retry_delay)),
        )
        items = filter_by_time(items, months=24)
    except Exception as e:
        print(f"搜索失败: {e}")
        raise SystemExit(1)

    result = format_markdown(items, args.query)
    print(result)

    output_file = args.output
    if not output_file:
        safe_keyword = "".join(c for c in args.query if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_keyword = safe_keyword.replace(' ', '_')
        output_file = f"wechat_search_{safe_keyword}.md"

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(result)
    print(f"\n结果已保存到: {output_file}")


if __name__ == "__main__":
    main()
