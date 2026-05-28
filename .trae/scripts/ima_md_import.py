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

# Windows 控制台 UTF-8 编码支持
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 自定义 MIME 类型映射
CUSTOM_MIME_TYPES = {
    '.md': 'text/markdown',
    '.markdown': 'text/markdown',
    '.xmind': 'application/x-xmind',
    '.m4a': 'audio/x-m4a',
    '.wav': 'audio/wav',
    '.aac': 'audio/aac',
    '.mp3': 'audio/mpeg',
    '.pdf': 'application/pdf',
    '.doc': 'application/msword',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.ppt': 'application/vnd.ms-powerpoint',
    '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    '.xls': 'application/vnd.ms-excel',
    '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    '.csv': 'text/csv',
    '.txt': 'text/plain',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.webp': 'image/webp',
}

def get_content_type(file_path: Path) -> str:
    """获取文件的 MIME 类型"""
    ext = file_path.suffix.lower()
    return CUSTOM_MIME_TYPES.get(ext, 'application/octet-stream')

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
            if kb.get("kb_name") == name:
                return kb.get("kb_id")
        
        # 如果没找到精确匹配，返回第一个结果
        return info_list[0].get("kb_id")
    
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
        content_type = get_content_type(file_path)
        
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
                content_type = get_content_type(file_path)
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
