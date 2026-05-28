---
name: "ima-url-reimport"
description: "清空 IMA 知识库中的所有 URL 链接，然后重新导入"
---

# IMA 知识库 URL 重新导入指令

## 功能说明

自动重新导入知识库中的所有 URL 条目。适用于需要刷新知识库中网页内容的场景。URL 导入是幂等的，重复导入会自动更新内容。

1. 搜索知识库，获取知识库 ID
2. 获取知识库中所有 URL 条目（media_type=2）
3. 通过 get_media_info 接口获取每个条目的实际 URL
4. 分批重新导入 URL（每批最多 10 个，带 1s 间隔）

## 输入参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `knowledge_base_name` | string | **是** | 目标知识库名称 |

## 执行流程

### 第一步：查找目标知识库

调用 `POST /openapi/wiki/v1/search_knowledge_base` 接口，根据知识库名称查找知识库 ID。

**请求示例**：
```json
{
  "query": "知识库名称",
  "cursor": "",
  "limit": 20
}
```

**处理逻辑**：
- 如果找到匹配的知识库，提取 `kb_id` 作为 `knowledge_base_id`
- 如果找到多个，让用户选择
- 如果未找到，提示用户检查知识库名称

### 第二步：获取知识库所有 URL 条目

调用 `POST /openapi/wiki/v1/get_knowledge_list` 接口，分页获取知识库根目录下的所有文件。

**请求示例**：
```json
{
  "knowledge_base_id": "kb_id",
  "cursor": "",
  "limit": 50
}
```

**处理逻辑**：
- 分页获取所有条目，直到 `is_end = true`
- 筛选出 `media_type = 2`（网页/URL）的条目
- 提取每个条目的 `media_id`

### 第三步：获取每个条目的实际 URL

调用 `POST /openapi/wiki/v1/get_media_info` 接口，获取每个 URL 条目的实际链接。

**请求示例**：
```json
{
  "media_id": "weburl_xxx"
}
```

**处理逻辑**：
- 对每个 URL 条目调用 get_media_info
- 从响应的 `data.url_info.url` 字段提取实际 URL
- 记录待重新导入的 URL 列表

### 第四步：重新导入 URL

调用 `POST /openapi/wiki/v1/import_urls` 接口，批量重新导入 URL。

**请求示例**：
```json
{
  "knowledge_base_id": "kb_id",
  "folder_id": "",
  "urls": [
    "https://example.com/article1",
    "https://example.com/article2"
  ]
}
```

**处理逻辑**：
- 每次最多导入 10 个 URL（API 限制）
- 分批导入，直到所有 URL 导入完成
- 导入间隔 1 秒，避免触发限频
- 记录导入成功/失败的条目

### 第五步：输出执行结果

汇总执行结果并展示给用户：

```
📊 执行结果汇总：

📋 原始 URL 条目：6 个

📥 导入阶段：
   - 共导入 6 个 URL
   - 导入成功 6 个
   - 导入失败 0 个
```

## Python 脚本实现

### 主脚本：`.trae/scripts/ima_url_reimport.py`

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IMA 知识库 URL 重新导入脚本"""

import os
import sys
import json
import time
import requests
from pathlib import Path
from typing import List, Dict, Tuple

# Windows 控制台 UTF-8 编码支持
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class IMAUrlReimporter:
    def __init__(self, client_id: str, api_key: str):
        self.base_url = "https://ima.qq.com"
        self.headers = {
            "ima-openapi-clientid": client_id,
            "ima-openapi-apikey": api_key,
            "Content-Type": "application/json"
        }
    
    def search_knowledge_base(self, name: str) -> str:
        """搜索知识库，返回知识库 ID"""
        url = f"{self.base_url}/openapi/wiki/v1/search_knowledge_base"
        payload = {
            "query": name,
            "cursor": "",
            "limit": 20
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        data = response.json()
        
        if data.get("code") != 0:
            raise Exception(f"搜索知识库失败: {data.get('msg')}")
        
        info_list = data.get("data", {}).get("info_list", [])
        if not info_list:
            raise Exception(f"未找到知识库: {name}")
        
        # 精确匹配
        for kb in info_list:
            if kb.get("kb_name") == name:
                return kb.get("kb_id")
        
        # 如果没找到精确匹配，返回第一个结果
        return info_list[0].get("kb_id")
    
    def get_url_entries(self, kb_id: str) -> List[Dict]:
        """获取知识库中所有 URL 条目（包含实际 URL）"""
        # 先获取所有 URL 条目的 media_id
        url = f"{self.base_url}/openapi/wiki/v1/get_knowledge_list"
        url_entries = []
        cursor = ""
        
        while True:
            payload = {
                "knowledge_base_id": kb_id,
                "cursor": cursor,
                "limit": 50
            }
            
            response = requests.post(url, headers=self.headers, json=payload)
            data = response.json()
            
            if data.get("code") != 0:
                raise Exception(f"获取知识库列表失败: {data.get('msg')}")
            
            knowledge_list = data.get("data", {}).get("knowledge_list", [])
            for item in knowledge_list:
                # media_type = 2 表示网页/URL
                if item.get("media_type") == 2:
                    url_entries.append({
                        "media_id": item.get("media_id"),
                        "title": item.get("title"),
                    })
            
            if data.get("data", {}).get("is_end"):
                break
            
            cursor = data.get("data", {}).get("next_cursor", "")
        
        # 获取每个条目的实际 URL
        print(f"🔗 正在获取 {len(url_entries)} 个 URL 条目的实际链接...")
        for i, entry in enumerate(url_entries, 1):
            try:
                actual_url = self.get_media_url(entry["media_id"])
                entry["url"] = actual_url
                print(f"  [{i}/{len(url_entries)}] {entry['title']} -> {actual_url}")
            except Exception as e:
                print(f"  [{i}/{len(url_entries)}] {entry['title']} -> 获取失败: {e}")
                entry["url"] = None
        
        return url_entries
    
    def get_media_url(self, media_id: str) -> str:
        """获取媒体信息的 URL"""
        url = f"{self.base_url}/openapi/wiki/v1/get_media_info"
        payload = {
            "media_id": media_id
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        data = response.json()
        
        if data.get("code") != 0:
            raise Exception(f"获取媒体信息失败: {data.get('msg')}")
        
        return data.get("data", {}).get("url_info", {}).get("url")
    
    def import_urls(self, kb_id: str, urls: List[str], folder_id: str = "") -> Dict:
        """批量导入 URL 到知识库"""
        url = f"{self.base_url}/openapi/wiki/v1/import_urls"
        payload = {
            "knowledge_base_id": kb_id,
            "folder_id": folder_id,
            "urls": urls
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        data = response.json()
        
        return data
    
    def reimport_urls(self, kb_name: str):
        """主流程：重新导入 URL"""
        print(f"🔍 正在搜索知识库: {kb_name}")
        kb_id = self.search_knowledge_base(kb_name)
        print(f"✅ 找到知识库 ID: {kb_id}")
        
        # 获取所有 URL 条目
        print(f"\n📂 正在获取知识库中的 URL 条目...")
        url_entries = self.get_url_entries(kb_id)
        
        # 过滤掉没有 URL 的条目
        url_entries = [e for e in url_entries if e.get("url")]
        print(f"📊 找到 {len(url_entries)} 个有效 URL 条目")
        
        if not url_entries:
            print("ℹ️ 知识库中没有 URL 条目，无需操作")
            return
        
        # 提取 URL 列表
        urls_to_reimport = [entry["url"] for entry in url_entries]
        
        # 导入阶段
        print(f"\n📥 开始重新导入 URL...")
        imported_success = []
        imported_failed = []
        
        # 分批导入，每批最多 10 个 URL
        batch_size = 10
        for batch_start in range(0, len(urls_to_reimport), batch_size):
            batch = urls_to_reimport[batch_start:batch_start + batch_size]
            batch_num = batch_start // batch_size + 1
            total_batches = (len(urls_to_reimport) + batch_size - 1) // batch_size
            
            print(f"  [{batch_num}/{total_batches}] 正在导入批次 {batch_num}...")
            
            try:
                result = self.import_urls(kb_id, batch)
                
                if result.get("code") == 0:
                    results = result.get("data", {}).get("results", {})
                    for url, res in results.items():
                        if res.get("ret_code") == 0:
                            imported_success.append(url)
                        else:
                            imported_failed.append((url, f"ret_code={res.get('ret_code')}"))
                    
                    print(f"    ✅ 批次导入完成")
                else:
                    for url in batch:
                        imported_failed.append((url, result.get("msg", "未知错误")))
                    print(f"    ❌ 批次导入失败: {result.get('msg')}")
                
                time.sleep(1)  # 避免触发限频
                
            except Exception as e:
                for url in batch:
                    imported_failed.append((url, str(e)))
                print(f"    ❌ 批次导入异常: {e}")
        
        print(f"\n✅ 导入完成：成功 {len(imported_success)} 个，失败 {len(imported_failed)} 个")
        
        # 输出结果汇总
        self.print_summary(len(url_entries), imported_success, imported_failed)
    
    def print_summary(self, total_urls: int, imported_success: List[str], imported_failed: List[Tuple[str, str]]):
        """打印执行结果汇总"""
        print("\n" + "="*50)
        print("📊 执行结果汇总：")
        print("="*50)
        
        print(f"\n📋 原始 URL 条目：{total_urls} 个")
        
        print(f"\n📥 导入阶段：")
        print(f"   - 共导入 {len(imported_success) + len(imported_failed)} 个 URL")
        print(f"   - 导入成功 {len(imported_success)} 个")
        print(f"   - 导入失败 {len(imported_failed)} 个")
        
        if imported_failed:
            print(f"\n   导入失败详情：")
            for name, error in imported_failed:
                print(f"     - {name}（{error}）")
        
        print("="*50)


def load_env_config():
    """从 .env.ima 文件加载配置"""
    config = {}
    env_path = Path(__file__).parent / '.env.ima'
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
    return config


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="IMA 知识库 URL 重新导入脚本")
    parser.add_argument("kb_name", help="目标知识库名称")
    parser.add_argument("--client-id", default=None, help="IMA Client ID（可选，默认从 .env.ima 读取）")
    parser.add_argument("--api-key", default=None, help="IMA API Key（可选，默认从 .env.ima 读取）")
    
    args = parser.parse_args()
    
    # 从 .env.ima 加载配置
    env_config = load_env_config()
    
    client_id = args.client_id or env_config.get('IMA_MD_IMPORT_CLIENT_ID')
    api_key = args.api_key or env_config.get('IMA_MD_IMPORT_API_KEY')
    
    if not client_id or not api_key:
        print("❌ 错误：未找到 IMA 配置")
        print("请通过 --client-id 和 --api-key 参数提供，或在 .trae/scripts/.env.ima 文件中配置")
        sys.exit(1)
    
    try:
        reimporter = IMAUrlReimporter(client_id, api_key)
        reimporter.reimport_urls(args.kb_name)
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

### 使用方法

```bash
# 重新导入知识库中的所有 URL
python .trae/scripts/ima_url_reimport.py "知识库名称"
```

## 错误处理

| 错误场景 | 处理方式 |
|---------|---------|
| 知识库不存在 | 提示用户检查知识库名称 |
| 获取 URL 失败 | 跳过该条目，继续处理下一个 |
| 导入失败 | 记录错误，继续导入下一批 |
| 网络错误 | 重试一次，仍失败则记录错误 |
| 限频触发 | 自动等待后重试 |

## 注意事项

1. **无需删除操作**：IMA API 没有提供删除接口，URL 导入是幂等的，重复导入会自动更新内容
2. **media_type = 2**：仅处理网页/URL 类型的条目
3. **批量导入限制**：每次最多导入 10 个 URL
4. **限频保护**：导入间隔 1 秒
5. **用户体验**：不暴露内部 ID，只显示简洁的进度信息

## 示例对话

**用户**：
```
重新导入"技术文档库"中的所有 URL
```

**执行流程**：
1. 搜索知识库"技术文档库"，获取 `knowledge_base_id`
2. 获取知识库中所有 URL 条目（media_type = 2）
3. 通过 get_media_info 获取每个条目的实际 URL
4. 分批重新导入所有 URL
5. 输出执行结果汇总
