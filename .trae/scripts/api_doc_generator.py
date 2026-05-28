"""API 文档生成器 - 从技能包 ZIP 文件自动生成 API 接口文档。

Usage:
    python .trae/scripts/api_doc_generator.py <zip_path>

Example:
    python .trae/scripts/api_doc_generator.py bilibili-all-in-one-1.0.12.zip
"""

import os
import sys
import re
import json
import zipfile
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


class APIDocGenerator:
    """从技能包 ZIP 文件生成 API 接口文档。"""

    def __init__(self, zip_path: str):
        """初始化生成器。

        Args:
            zip_path: ZIP 压缩包的完整路径。
        """
        self.zip_path = os.path.abspath(zip_path)
        if not os.path.exists(self.zip_path):
            raise FileNotFoundError(f"文件不存在: {self.zip_path}")

        self.base_dir = os.path.dirname(self.zip_path)
        self.zip_filename = os.path.basename(self.zip_path)
        self.zip_name = os.path.splitext(self.zip_filename)[0]

        # 提取基础名称（去掉版本号如 -1.0.12）
        self.base_name = re.sub(r'-\d+\.\d+\.\d+$', '', self.zip_name)
        self.main_folder = os.path.join(self.base_dir, self.base_name)
        self.extracted_folder = os.path.join(self.main_folder, self.zip_name)

        # 存储提取的接口信息
        self.api_info = {
            "base_urls": [],
            "headers": {},
            "auth_methods": [],
            "endpoints": [],
            "constants": {},
            "error_codes": [],
        }

    def run(self) -> str:
        """执行完整的文档生成流程。

        Returns:
            生成的 API.md 文件路径。
        """
        print(f"开始处理: {self.zip_filename}")

        # 1. 解压 ZIP 文件
        print("步骤 1: 解压 ZIP 文件...")
        self.extract_zip()

        # 2. 创建目录结构
        print("步骤 2: 创建目录结构...")
        self.create_directory_structure()

        # 3. 扫描源代码
        print("步骤 3: 扫描源代码...")
        self.scan_source_code()

        # 4. 生成 API 文档
        print("步骤 4: 生成 API 文档...")
        api_doc_path = self.generate_api_doc()

        print(f"完成! API 文档已生成: {api_doc_path}")
        return api_doc_path

    def _is_project_folder(self, folder_path: str) -> bool:
        """检查文件夹是否包含项目文件。"""
        return any(
            os.path.exists(os.path.join(folder_path, f))
            for f in ['SKILL.md', 'skill.md', 'main.py', 'package.json', 'README.md', 'src', '_meta.json', 'skill.json']
        )

    def extract_zip(self) -> None:
        """解压 ZIP 文件到临时目录。"""
        # 检查主文件夹中是否已有解压内容
        if os.path.exists(self.main_folder):
            for item in os.listdir(self.main_folder):
                item_path = os.path.join(self.main_folder, item)
                if os.path.isdir(item_path) and self._is_project_folder(item_path):
                    self.extracted_folder = item_path
                    print(f"  找到已解压文件夹: {self.extracted_folder}")
                    return

        # 创建临时解压目录
        temp_extract_dir = os.path.join(self.base_dir, f"_temp_extract_{self.zip_name}")
        os.makedirs(temp_extract_dir, exist_ok=True)

        with zipfile.ZipFile(self.zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_extract_dir)

        # 查找解压后的项目文件夹
        extracted_items = os.listdir(temp_extract_dir)

        # 情况1: ZIP 内部有单个文件夹
        if len(extracted_items) == 1:
            single_item = os.path.join(temp_extract_dir, extracted_items[0])
            if os.path.isdir(single_item):
                self.extracted_folder = single_item
                print(f"  解压完成: {self.extracted_folder}")
                return

        # 情况2: ZIP 内部有多个文件/文件夹，找到包含项目文件的文件夹
        for item in extracted_items:
            item_path = os.path.join(temp_extract_dir, item)
            if os.path.isdir(item_path) and self._is_project_folder(item_path):
                self.extracted_folder = item_path
                print(f"  解压完成: {self.extracted_folder}")
                return

        # 情况3: 文件直接解压到根目录（扁平结构）
        self.extracted_folder = temp_extract_dir
        print(f"  解压完成（扁平结构）: {self.extracted_folder}")

    def create_directory_structure(self) -> None:
        """创建规范的目录结构。

        目标结构:
        <base_name>/                    # 主文件夹（去掉版本号）
        ├── <zip_name>/                 # 原始解压内容
        │   ├── src/
        │   ├── main.py
        │   └── ...
        └── API.md                      # 生成的 API 文档
        """
        # 创建主文件夹
        os.makedirs(self.main_folder, exist_ok=True)

        # 目标解压文件夹
        dest_folder = os.path.join(self.main_folder, self.zip_name)

        # 如果解压文件夹已经在正确位置，无需移动
        if os.path.abspath(self.extracted_folder) == os.path.abspath(dest_folder):
            print(f"  目录结构已正确: {dest_folder}")
            return

        # 移动解压内容到目标位置
        if os.path.exists(self.extracted_folder):
            if not os.path.exists(dest_folder):
                shutil.move(self.extracted_folder, dest_folder)
                print(f"  移动解压内容到: {dest_folder}")
            else:
                # 目标已存在，合并内容
                for item in os.listdir(self.extracted_folder):
                    src_item = os.path.join(self.extracted_folder, item)
                    dest_item = os.path.join(dest_folder, item)
                    if not os.path.exists(dest_item):
                        shutil.move(src_item, dest_item)
                print(f"  合并内容到: {dest_folder}")

        self.extracted_folder = dest_folder

        # 清理临时解压目录
        temp_dirs = [d for d in os.listdir(self.base_dir)
                     if d.startswith('_temp_extract_') and os.path.isdir(os.path.join(self.base_dir, d))]
        for temp_dir in temp_dirs:
            try:
                shutil.rmtree(os.path.join(self.base_dir, temp_dir))
            except Exception:
                pass

    def scan_source_code(self) -> None:
        """扫描并分析源代码文件。"""
        source_dir = self.extracted_folder

        if not os.path.exists(source_dir):
            print(f"  源代码目录不存在: {source_dir}")
            return

        # 扫描所有相关文件
        files_to_scan = []
        for root, dirs, files in os.walk(source_dir):
            # 跳过隐藏目录和测试目录
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'tests' and d != '__pycache__']

            for file in files:
                if file.endswith(('.py', '.js', '.ts', '.md', '.json', '.yaml', '.yml')):
                    files_to_scan.append(os.path.join(root, file))

        print(f"  找到 {len(files_to_scan)} 个文件")

        # 分析每个文件
        for file_path in files_to_scan:
            self.analyze_file(file_path)

    def analyze_file(self, file_path: str) -> None:
        """分析单个文件，提取 API 信息。

        Args:
            file_path: 文件路径。
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            print(f"  读取文件失败: {file_path} ({e})")
            return

        # 提取 API 基础地址
        self.extract_base_urls(content)

        # 提取请求头
        self.extract_headers(content)

        # 提取认证方式
        self.extract_auth_methods(content)

        # 提取接口端点
        self.extract_endpoints(content, file_path)

        # 提取常量
        self.extract_constants(content)

        # 提取错误码
        self.extract_error_codes(content)

    def extract_base_urls(self, content: str) -> None:
        """提取 API 基础地址。"""
        patterns = [
            r'(?:API_BASE|BASE_URL|API_URL|SEARCH_URL)\s*=\s*["\']([^"\']+)["\']',
            r'(?:api_base|base_url|api_url|search_url)\s*[:=]\s*["\']([^"\']+)["\']',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if match not in self.api_info["base_urls"]:
                    self.api_info["base_urls"].append(match)

    def extract_headers(self, content: str) -> None:
        """提取默认请求头。"""
        patterns = [
            r'(?:DEFAULT_HEADERS|HEADERS|DEFAULT_UA|UA_POOL)\s*=\s*\{([^}]+)\}',
            r'(?:default_headers|headers)\s*[:=]\s*\{([^}]+)\}',
            r'(?:DEFAULT_UA|USER_AGENT)\s*=\s*["\']([^"\']+)["\']',
        ]

        for pattern in patterns:
            match = re.search(pattern, content, re.DOTALL)
            if match:
                headers_str = match.group(1)
                # 解析键值对
                kv_pattern = r'["\']([^"\']+)["\']\s*:\s*["\']([^"\']+)["\']'
                for k, v in re.findall(kv_pattern, headers_str):
                    self.api_info["headers"][k] = v

    def extract_auth_methods(self, content: str) -> None:
        """提取认证方式。"""
        auth_keywords = [
            'SESSDATA', 'API_KEY', 'TOKEN', 'AUTH', 'COOKIE',
            'Authorization', 'api_key', 'token', 'auth', 'cookie'
        ]

        for keyword in auth_keywords:
            if keyword in content:
                auth_type = {
                    'keyword': keyword,
                    'context': self._get_context(content, keyword)
                }
                if auth_type not in self.api_info["auth_methods"]:
                    self.api_info["auth_methods"].append(auth_type)

    def extract_endpoints(self, content: str, file_path: str) -> None:
        """提取接口端点。"""
        # 匹配 API 端点
        patterns = [
            r'(?:GET|POST|PUT|DELETE|PATCH)\s+["\']([^"\']+)["\']',
            r'(?:get|post|put|delete|patch)\s*\(\s*["\']([^"\']+)["\']',
            r'["\'](/openapi/[^"\']+)["\']',
            r'["\'](/api/[^"\']+)["\']',
            r'["\'](/otn/[^"\']+)["\']',
            r'["\'](https?://[^"\']{10,})["\']',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                # 过滤掉明显的非 URL 字符串
                if len(match) < 5:
                    continue
                endpoint = {
                    "url": match,
                    "file": os.path.relpath(file_path, self.base_dir),
                    "context": self._get_context(content, match)
                }
                # 检查是否已存在
                if not any(e["url"] == match for e in self.api_info.get("endpoints", [])):
                    if "endpoints" not in self.api_info:
                        self.api_info["endpoints"] = []
                    self.api_info["endpoints"].append(endpoint)

    def extract_constants(self, content: str) -> None:
        """提取常量定义。"""
        # 匹配大写字母常量
        pattern = r'^([A-Z_][A-Z0-9_]*)\s*=\s*(.+)$'
        matches = re.findall(pattern, content, re.MULTILINE)

        for name, value in matches:
            # 过滤掉太长的值
            if len(value.strip()) < 100:
                self.api_info["constants"][name] = value.strip()

    def extract_error_codes(self, content: str) -> None:
        """提取错误码。"""
        # 匹配错误码映射
        patterns = [
            r'(\d+)\s*:\s*["\']([^"\']+)["\']',
            r'["\']code["\']\s*:\s*(\d+)',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if len(match) == 2:
                    code, msg = match
                    if not any(c["code"] == code for c in self.api_info["error_codes"]):
                        self.api_info["error_codes"].append({
                            "code": code,
                            "message": msg
                        })

    def _get_context(self, content: str, keyword: str, lines_before: int = 2, lines_after: int = 5) -> str:
        """获取关键词的上下文。

        Args:
            content: 文件内容。
            keyword: 关键词。
            lines_before: 前面行数。
            lines_after: 后面行数。

        Returns:
            上下文字符串。
        """
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if keyword in line:
                start = max(0, i - lines_before)
                end = min(len(lines), i + lines_after + 1)
                return '\n'.join(lines[start:end])
        return ""

    def generate_api_doc(self) -> str:
        """生成 API.md 文档。

        Returns:
            生成的文件路径。
        """
        api_doc_path = os.path.join(self.main_folder, "API.md")

        with open(api_doc_path, 'w', encoding='utf-8') as f:
            # 标题
            f.write(f"# {self.base_name} API 接口文档\n\n")
            f.write(f"本文档详细描述了 {self.base_name} 技能中使用的所有 API 接口。\n\n")

            # 基础信息
            f.write("---\n\n")
            f.write("## 基础信息\n\n")

            # API 基础地址
            if self.api_info["base_urls"]:
                f.write("### API 基础地址\n\n")
                f.write("| 域名 | 用途 |\n")
                f.write("|------|------|\n")
                for url in self.api_info["base_urls"]:
                    f.write(f"| `{url}` | - |\n")
                f.write("\n")

            # 默认请求头
            if self.api_info["headers"]:
                f.write("### 默认请求头\n\n")
                f.write("```\n")
                for key, value in self.api_info["headers"].items():
                    f.write(f"{key}: {value}\n")
                f.write("```\n\n")

            # 认证方式
            if self.api_info["auth_methods"]:
                f.write("### 认证方式\n\n")
                f.write("| 认证类型 | 说明 |\n")
                f.write("|----------|------|\n")
                for auth in self.api_info["auth_methods"]:
                    f.write(f"| {auth['keyword']} | {auth['context'][:50]}... |\n")
                f.write("\n")

            # 接口列表
            if "endpoints" in self.api_info and self.api_info["endpoints"]:
                f.write("---\n\n")
                f.write("## 接口列表\n\n")

                # 按文件分组
                endpoints_by_file = {}
                for endpoint in self.api_info["endpoints"]:
                    file = endpoint["file"]
                    if file not in endpoints_by_file:
                        endpoints_by_file[file] = []
                    endpoints_by_file[file].append(endpoint)

                for file, endpoints in endpoints_by_file.items():
                    f.write(f"### {os.path.basename(file)}\n\n")

                    for i, endpoint in enumerate(endpoints, 1):
                        f.write(f"#### {i}. {endpoint['url']}\n\n")
                        f.write(f"**接口地址**: `{endpoint['url']}`\n\n")
                        f.write(f"**来源文件**: `{endpoint['file']}`\n\n")

                        if endpoint["context"]:
                            f.write("**代码上下文**:\n\n")
                            f.write("```\n")
                            f.write(endpoint["context"])
                            f.write("\n```\n\n")

            # 常量定义
            if self.api_info["constants"]:
                f.write("---\n\n")
                f.write("## 常量定义\n\n")
                f.write("| 常量名 | 值 |\n")
                f.write("|--------|-----|\n")
                for name, value in list(self.api_info["constants"].items())[:50]:
                    f.write(f"| `{name}` | `{value}` |\n")
                f.write("\n")

            # 错误码
            if self.api_info["error_codes"]:
                f.write("---\n\n")
                f.write("## 错误码说明\n\n")
                f.write("| 错误码 | 说明 |\n")
                f.write("|--------|------|\n")
                for error in self.api_info["error_codes"]:
                    f.write(f"| {error['code']} | {error['message']} |\n")
                f.write("\n")

            # 文档信息
            f.write("---\n\n")
            f.write(f"**文档版本**: 1.0.0  \n")
            f.write(f"**最后更新**: {datetime.now().strftime('%Y-%m-%d')}  \n")
            f.write(f"**基于版本**: {self.zip_name}\n")

        return api_doc_path


def main():
    """主函数。"""
    if len(sys.argv) < 2:
        print("用法: python api_doc_generator.py <zip_path>")
        print("示例: python api_doc_generator.py bilibili-all-in-one-1.0.12.zip")
        sys.exit(1)

    zip_path = sys.argv[1]

    try:
        generator = APIDocGenerator(zip_path)
        api_doc_path = generator.run()
        print(f"\n成功! API 文档已生成: {api_doc_path}")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
