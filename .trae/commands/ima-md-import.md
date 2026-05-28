---
name: "ima-md-import"
description: "将文件或文件夹导入到 IMA 知识库"
---

# IMA 知识库导入指令

## 功能说明

将用户提供的文件或文件夹导入到指定的 IMA 知识库中。导入前会自动检查知识库中是否已存在同名文件，若存在则跳过导入。

## 输入参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `source` | string | **是** | 文件路径或文件夹路径 |
| `knowledge_base_name` | string | **是** | 目标知识库名称 |

## 执行流程

### 第一步：解析输入源

1. **判断 source 类型**：
   - 如果是**文件路径**：直接获取该文件
   - 如果是**文件夹路径**：遍历文件夹，获取所有支持的文件

2. **支持的文件类型**：
   - PDF (`.pdf`)
   - Word (`.doc`, `.docx`)
   - PPT (`.ppt`, `.pptx`)
   - Excel (`.xls`, `.xlsx`, `.csv`)
   - Markdown (`.md`, `.markdown`)
   - 图片 (`.png`, `.jpg`, `.jpeg`, `.webp`)
   - TXT (`.txt`)
   - Xmind (`.xmind`)
   - 音频 (`.mp3`, `.m4a`, `.wav`, `.aac`)

3. **不支持的文件类型**（直接跳过并提示用户）：
   - 视频文件
   - `file://` 协议的 URL

### 第二步：查找目标知识库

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
- 如果找到匹配的知识库，提取 `id` 作为 `knowledge_base_id`
- 如果找到多个，让用户选择
- 如果未找到，提示用户检查知识库名称

### 第三步：获取知识库现有文件列表

调用 `POST /openapi/wiki/v1/get_knowledge_list` 接口，获取知识库根目录下的所有文件。

**请求示例**：
```json
{
  "knowledge_base_id": "kb_id",
  "cursor": "",
  "limit": 50
}
```

**处理逻辑**：
- 分页获取所有文件，直到 `is_end = true`
- 提取所有文件的 `title` 字段，构建已存在文件名集合
- 用于后续去重检查

### 第四步：检查文件是否已存在

对于每个待导入的文件：

1. **提取文件名**（包含扩展名）
2. **检查是否已存在于知识库**：
   - 如果文件名已存在 → 跳过该文件，记录为"已存在"
   - 如果文件名不存在 → 加入待导入列表

### 第五步：上传文件到知识库

对于每个待导入的文件，执行以下流程：

#### 5.1 获取文件信息

- 文件名（`file_name`）
- 文件大小（`file_size`，字节）
- 文件扩展名（`file_ext`，无点号，如 `pdf`）
- MIME 类型（`content_type`）

#### 5.2 创建媒体凭证

调用 `POST /openapi/wiki/v1/create_media` 接口获取 COS 上传凭证。

**请求示例**：
```json
{
  "file_name": "文件名.pdf",
  "file_size": 123456,
  "content_type": "application/pdf",
  "knowledge_base_id": "kb_id",
  "file_ext": "pdf"
}
```

**响应提取**：
- `media_id`
- `cos_credential`（包含 COS 上传所需的所有凭证信息）

#### 5.3 上传文件到 COS

使用 Python 脚本上传文件到腾讯云 COS。

**命令示例**：
```bash
python .trae/scripts/ima_md_import.py "文件路径" "知识库名称"
```

#### 5.4 添加知识到知识库

调用 `POST /openapi/wiki/v1/add_knowledge` 接口将文件添加到知识库。

**请求示例**：
```json
{
  "media_type": 1,
  "media_id": "media_id",
  "title": "文件名.pdf",
  "knowledge_base_id": "kb_id",
  "file_info": {
    "cos_key": "cos_credential.cos_key",
    "file_size": 123456,
    "file_name": "文件名.pdf"
  }
}
```

**注意**：`title` 必须与 `file_name` 完全一致，不能修改文件名。

### 第六步：输出导入结果

汇总导入结果并展示给用户：

```
📊 导入结果汇总：

✅ 成功导入：3 个文件
   - 文件1.pdf
   - 文件2.docx
   - 文件3.xlsx

⏭️ 已存在（跳过）：2 个文件
   - 文件4.pdf
   - 文件5.md

❌ 导入失败：1 个文件
   - 文件6.pptx（错误原因）

总计：6 个文件，成功 3 个，跳过 2 个，失败 1 个
```

## Python 脚本实现

### 主脚本：`.trae/scripts/ima_md_import.py`

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IMA 知识库导入脚本"""

import os
import sys
import json
import requests
import mimetypes
from pathlib import Path
from typing import List, Dict, Tuple

# 支持的文件扩展名
SUPPORTED_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.ppt', '.pptx',
    '.xls', '.xlsx', '.csv', '.md', '.markdown',
    '.png', '.jpg', '.jpeg', '.webp', '.txt',
    '.xmind', '.mp3', '.m4a', '.wav', '.aac'
}

# 媒体类型映射
MEDIA_TYPE_MAP = {
    '.pdf': 1,
    '.doc': 3, '.docx': 3,
    '.ppt': 4, '.pptx': 4,
    '.xls': 5, '.xlsx': 5, '.csv': 5,
    '.md': 7, '.markdown': 7,
    '.png': 9, '.jpg': 9, '.jpeg': 9, '.webp': 9,
    '.txt': 13,
    '.xmind': 14,
    '.mp3': 15, '.m4a': 15, '.wav': 15, '.aac': 15,
}

class IMAImporter:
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
            if kb.get("name") == name:
                return kb.get("id")
        
        # 如果没找到精确匹配，返回第一个结果
        return info_list[0].get("id")
    
    def get_existing_files(self, kb_id: str) -> set:
        """获取知识库中已存在的文件名列表"""
        url = f"{self.base_url}/openapi/wiki/v1/get_knowledge_list"
        existing_files = set()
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
                existing_files.add(item.get("title"))
            
            if data.get("data", {}).get("is_end"):
                break
            
            cursor = data.get("data", {}).get("next_cursor", "")
        
        return existing_files
    
    def collect_files(self, source: str) -> List[Path]:
        """收集待导入的文件"""
        source_path = Path(source)
        
        if source_path.is_file():
            if source_path.suffix.lower() in SUPPORTED_EXTENSIONS:
                return [source_path]
            else:
                print(f"⚠️ 不支持的文件类型: {source_path.name}")
                return []
        
        elif source_path.is_dir():
            files = []
            for ext in SUPPORTED_EXTENSIONS:
                files.extend(source_path.glob(f"**/*{ext}"))
                files.extend(source_path.glob(f"**/*{ext.upper()}"))
            return sorted(set(files))
        
        else:
            raise Exception(f"路径不存在: {source}")
    
    def create_media(self, kb_id: str, file_path: Path) -> dict:
        """创建媒体，获取 COS 上传凭证"""
        url = f"{self.base_url}/openapi/wiki/v1/create_media"
        
        file_name = file_path.name
        file_size = file_path.stat().st_size
        file_ext = file_path.suffix.lstrip('.')
        content_type = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        
        payload = {
            "file_name": file_name,
            "file_size": file_size,
            "content_type": content_type,
            "knowledge_base_id": kb_id,
            "file_ext": file_ext
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        data = response.json()
        
        if data.get("code") != 0:
            raise Exception(f"创建媒体失败: {data.get('msg')}")
        
        return data.get("data", {})
    
    def upload_to_cos(self, file_path: Path, cos_credential: dict, content_type: str):
        """上传文件到腾讯云 COS"""
        try:
            from qcloud_cos import CosConfig, CosS3Client
        except ImportError:
            raise Exception("请安装 COS SDK: pip install cos-python-sdk-v5")
        
        # 配置 COS
        config = CosConfig(
            Region=cos_credential.get("region"),
            SecretId=cos_credential.get("secret_id"),
            SecretKey=cos_credential.get("secret_key"),
            Token=cos_credential.get("token"),
            Scheme="https"
        )
        
        client = CosS3Client(config)
        
        # 上传文件
        cos_key = cos_credential.get("cos_key")
        bucket = cos_credential.get("bucket_name")
        
        with open(file_path, 'rb') as fp:
            response = client.put_object(
                Bucket=bucket,
                Body=fp,
                Key=cos_key,
                ContentType=content_type,
                EnableMD5=False
            )
        
        if response.get('ETag') is None:
            raise Exception("COS 上传失败")
    
    def add_knowledge(self, kb_id: str, media_data: dict, file_path: Path) -> str:
        """添加知识到知识库"""
        url = f"{self.base_url}/openapi/wiki/v1/add_knowledge"
        
        file_name = file_path.name
        file_size = file_path.stat().st_size
        file_ext = file_path.suffix.lower()
        media_type = MEDIA_TYPE_MAP.get(file_ext, 1)
        
        payload = {
            "media_type": media_type,
            "media_id": media_data.get("media_id"),
            "title": file_name,
            "knowledge_base_id": kb_id,
            "file_info": {
                "cos_key": media_data.get("cos_credential", {}).get("cos_key"),
                "file_size": file_size,
                "file_name": file_name
            }
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        data = response.json()
        
        if data.get("code") != 0:
            raise Exception(f"添加知识失败: {data.get('msg')}")
        
        return data.get("data", {}).get("media_id")
    
    def import_files(self, source: str, kb_name: str):
        """主导入流程"""
        print(f"🔍 正在搜索知识库: {kb_name}")
        kb_id = self.search_knowledge_base(kb_name)
        print(f"✅ 找到知识库 ID: {kb_id}")
        
        print(f"📂 正在获取知识库现有文件列表...")
        existing_files = self.get_existing_files(kb_id)
        print(f"📊 知识库已有 {len(existing_files)} 个文件")
        
        print(f"📁 正在收集待导入文件...")
        files = self.collect_files(source)
        print(f"📊 找到 {len(files)} 个支持的文件")
        
        # 检查重复
        new_files = []
        skipped_files = []
        
        for file_path in files:
            if file_path.name in existing_files:
                skipped_files.append(file_path.name)
            else:
                new_files.append(file_path)
        
        print(f"⏭️ 跳过 {len(skipped_files)} 个已存在的文件")
        print(f"📤 准备上传 {len(new_files)} 个新文件\n")
        
        # 上传文件
        success_files = []
        failed_files = []
        
        for i, file_path in enumerate(new_files, 1):
            try:
                print(f"[{i}/{len(new_files)}] 正在上传: {file_path.name}")
                
                # 创建媒体
                media_data = self.create_media(kb_id, file_path)
                
                # 上传到 COS
                content_type = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
                self.upload_to_cos(file_path, media_data.get("cos_credential", {}), content_type)
                
                # 添加到知识库
                self.add_knowledge(kb_id, media_data, file_path)
                
                success_files.append(file_path.name)
                print(f"  ✅ 成功")
                
            except Exception as e:
                failed_files.append((file_path.name, str(e)))
                print(f"  ❌ 失败: {e}")
        
        # 输出结果
        self.print_summary(success_files, skipped_files, failed_files)
    
    def print_summary(self, success: List[str], skipped: List[str], failed: List[Tuple[str, str]]):
        """打印导入结果汇总"""
        print("\n" + "="*50)
        print("📊 导入结果汇总：")
        print("="*50)
        
        if success:
            print(f"\n✅ 成功导入：{len(success)} 个文件")
            for name in success:
                print(f"   - {name}")
        
        if skipped:
            print(f"\n⏭️ 已存在（跳过）：{len(skipped)} 个文件")
            for name in skipped:
                print(f"   - {name}")
        
        if failed:
            print(f"\n❌ 导入失败：{len(failed)} 个文件")
            for name, error in failed:
                print(f"   - {name}（{error}）")
        
        total = len(success) + len(skipped) + len(failed)
        print(f"\n总计：{total} 个文件，成功 {len(success)} 个，跳过 {len(skipped)} 个，失败 {len(failed)} 个")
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
    
    parser = argparse.ArgumentParser(description="IMA 知识库导入脚本")
    parser.add_argument("source", help="文件路径或文件夹路径")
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
        importer = IMAImporter(client_id, api_key)
        importer.import_files(args.source, args.kb_name)
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

### 使用方法

```bash
# 安装依赖
pip install requests cos-python-sdk-v5

# 导入单个文件
python .trae/scripts/ima_md_import.py "D:\Documents\报告.pdf" "产品文档库"

# 导入整个文件夹
python .trae/scripts/ima_md_import.py "D:\Documents\项目资料" "产品文档库"
```

## 错误处理

| 错误场景 | 处理方式 |
|---------|---------|
| 知识库不存在 | 提示用户检查知识库名称 |
| 文件类型不支持 | 跳过并提示用户 |
| 文件上传失败 | 记录错误，继续处理下一个文件 |
| COS 上传失败 | 捕获异常，记录错误信息 |
| 网络错误 | 重试一次，仍失败则记录错误 |

## 注意事项

1. **文件名匹配规则**：
   - 仅根据文件名（含扩展名）判断是否重复
   - 不比较文件内容或文件大小
   - 区分大小写

2. **文件命名规范**：
   - 上传时 `title` 必须等于 `file_name`（含扩展名）
   - 不允许重命名、缩短、翻译或修改原始文件名

3. **批量处理**：
   - 逐个文件处理，一个文件失败不影响其他文件
   - 大文件上传时设置更长的超时时间

4. **用户体验**：
   - 不要暴露内部 ID（`knowledge_base_id`、`media_id` 等）
   - 只显示简洁的进度信息
   - 失败时展示具体错误原因

## 示例对话

**用户**：
```
将 D:\Documents\项目资料 文件夹下的所有文件导入到"产品文档库"知识库
```

**执行流程**：
1. 遍历 `D:\Documents\项目资料` 文件夹，获取所有支持的文件
2. 搜索知识库"产品文档库"，获取 `knowledge_base_id`
3. 获取知识库现有文件列表
4. 对比文件名，跳过已存在的文件
5. 逐个上传新文件到知识库
6. 输出导入结果汇总
