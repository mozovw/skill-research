#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""多平台搜索聚合工具

聚合微信公众号、B站、小红书三个平台的搜索结果，输出到单个 Markdown 文件。

用法:
    python .trae/scripts/multi_platform_search.py <搜索关键词>
    python .trae/scripts/multi_platform_search.py <搜索关键词> -o output.md
"""

import argparse
import datetime
import os
import subprocess
import sys
from pathlib import Path

# Windows 控制台编码设置
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def run_search(script_name: str, args: list, keyword: str, output_file: str, output_arg_format: str = "-o") -> str:
    """运行搜索脚本并读取结果文件。
    
    Args:
        script_name: 脚本文件名
        args: 其他参数列表
        keyword: 搜索关键词
        output_file: 输出文件路径
        output_arg_format: 输出文件参数格式，"-o" 表示使用 -o 选项，"positional" 表示使用位置参数
    """
    script_path = os.path.join(os.path.dirname(__file__), script_name)

    if not os.path.exists(script_path):
        return f"⚠️ 脚本不存在: {script_name}"

    # 根据输出参数格式构建命令
    if output_arg_format == "positional":
        cmd = [sys.executable, script_path, keyword, output_file] + args
    else:
        cmd = [sys.executable, script_path, keyword] + args + ["-o", output_file]

    # Windows 下强制子进程使用 UTF-8 编码
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    if sys.platform == 'win32':
        env['PYTHONUTF8'] = '1'

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=60,
            env=env
        )

        if result.returncode == 0 and os.path.exists(output_file):
            with open(output_file, 'r', encoding='utf-8') as f:
                return f.read().strip()
        else:
            return f"⚠️ 搜索失败: {result.stderr.strip()}"
    except subprocess.TimeoutExpired:
        return "⚠️ 搜索超时"
    except Exception as e:
        return f"⚠️ 执行错误: {str(e)}"


def generate_aggregated_report(
    keyword: str,
    wechat_result: str,
    bilibili_result: str,
    xiaohongshu_result: str
) -> str:
    """生成聚合报告。"""
    lines = [
        f"# 多平台搜索结果：{keyword}",
        f"",
        f"搜索时间：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"",
        f"---",
        f""
    ]

    # 微信公众号
    lines.append("## 📱 微信公众号文章")
    lines.append("")
    if wechat_result and "⚠️" not in wechat_result:
        lines.append(wechat_result)
    else:
        lines.append(wechat_result or "无结果")
    lines.append("")
    lines.append("---")
    lines.append("")

    # B站视频
    lines.append("## 📺 B站视频")
    lines.append("")
    if bilibili_result and "⚠️" not in bilibili_result:
        lines.append(bilibili_result)
    else:
        lines.append(bilibili_result or "无结果")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 小红书笔记
    lines.append("## 📕 小红书笔记")
    lines.append("")
    if xiaohongshu_result and "⚠️" not in xiaohongshu_result:
        lines.append(xiaohongshu_result)
    else:
        lines.append(xiaohongshu_result or "无结果")
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="多平台搜索聚合工具")
    ap.add_argument("keyword", help="搜索关键词")
    ap.add_argument("-o", "--output", default="", help="输出文件路径（可选）")
    ap.add_argument("--skip-wechat", action="store_true", help="跳过微信公众号搜索")
    ap.add_argument("--skip-bilibili", action="store_true", help="跳过B站搜索")
    ap.add_argument("--skip-xiaohongshu", action="store_true", help="跳过小红书搜索")
    ap.add_argument("--wechat-num", type=int, default=20, help="微信公众号返回条数")
    ap.add_argument("--bilibili-num", type=int, default=20, help="B站返回条数")
    ap.add_argument("--xhs-num", type=int, default=20, help="小红书返回条数")
    args = ap.parse_args()

    print(f"🔍 开始搜索: {args.keyword}")
    print("")

    # 微信公众号搜索
    if not args.skip_wechat:
        print("📱 正在搜索微信公众号文章...")
        wechat_temp = f"temp_wechat_{args.keyword.replace(' ', '_')}.md"
        wechat_result = run_search(
            "wechat_article_search.py",
            ["-n", str(args.wechat_num), "--ua-rotate"],
            args.keyword,
            wechat_temp,
            output_arg_format="-o"
        )
        if os.path.exists(wechat_temp):
            os.remove(wechat_temp)
        print("✅ 微信公众号搜索完成")
    else:
        wechat_result = ""
        print("⏭️ 跳过微信公众号搜索")

    print("")

    # B站搜索
    if not args.skip_bilibili:
        print("📺 正在搜索B站视频...")
        bilibili_temp = f"temp_bilibili_{args.keyword.replace(' ', '_')}.md"
        bilibili_result = run_search(
            "bilibili_search.py",
            [],
            args.keyword,
            bilibili_temp,
            output_arg_format="positional"
        )
        if os.path.exists(bilibili_temp):
            os.remove(bilibili_temp)
        print("✅ B站搜索完成")
    else:
        bilibili_result = ""
        print("⏭️ 跳过B站搜索")

    print("")

    # 小红书搜索
    if not args.skip_xiaohongshu:
        print("📕 正在搜索小红书笔记...")
        xiaohongshu_temp = f"temp_xiaohongshu_{args.keyword.replace(' ', '_')}.md"
        xiaohongshu_result = run_search(
            "xiaohongshu_search.py",
            [],
            args.keyword,
            xiaohongshu_temp,
            output_arg_format="positional"
        )
        if os.path.exists(xiaohongshu_temp):
            os.remove(xiaohongshu_temp)
        print("✅ 小红书搜索完成")
    else:
        xiaohongshu_result = ""
        print("⏭️ 跳过小红书搜索")

    print("")

    # 生成聚合报告
    print("📝 正在生成聚合报告...")
    report = generate_aggregated_report(
        args.keyword,
        wechat_result,
        bilibili_result,
        xiaohongshu_result
    )

    # 输出到文件
    output_file = args.output
    if not output_file:
        safe_keyword = "".join(c for c in args.keyword if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_keyword = safe_keyword.replace(' ', '_')
        output_file = f"multi_platform_search_{safe_keyword}.md"

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"✅ 聚合报告已保存到: {output_file}")
    print("")
    print(report)


if __name__ == "__main__":
    main()
