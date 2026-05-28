# Skill Research Tools

一套实用的搜索与知识库管理工具集，支持多平台内容搜索、IMA 知识库导入、API 文档生成等功能。

## 工具列表

| 工具 | 功能 |
|------|------|
| **IMA 知识库导入** | 批量导入文件到 IMA 知识库（ima.qq.com） |
| **IMA URL 重新导入** | 刷新知识库中的 URL 条目（幂等更新） |
| **API 文档生成器** | 从技能包 ZIP 自动生成 API 接口文档 |
| **微信公众号文章搜索** | 通过搜狗微信搜索抓取公众号文章 |
| **B站视频搜索** | 搜索 B站视频并按互动数据排序 |
| **小红书笔记搜索** | 搜索小红书笔记并按收藏量排序 |
| **多平台搜索聚合** | 同时搜索微信、B站、小红书，聚合到单个 Markdown 文件 |
| **Agent Browser** | 网页自动化工具（控制 agent-browser CLI） |

## 快速开始

### 安装依赖

```bash
pip install -r .trae/scripts/requirements.txt
```

### 配置凭证

**IMA API 凭证**：编辑 `.trae/scripts/.env.ima` 文件

```
IMA_MD_IMPORT_CLIENT_ID=你的client_id
IMA_MD_IMPORT_API_KEY=你的api_key
```

**小红书 Cookie**：编辑 `.trae/scripts/.xhs_cookies.json` 文件

```json
{
  "web_session": "你的web_session值",
  "a1": "你的a1值"
}
```

## 使用方法

### IMA 知识库导入

```bash
# 导入单个文件或文件夹
python .trae/scripts/ima_md_import.py "文件路径" "知识库名称"

# 指定凭证
python .trae/scripts/ima_md_import.py "文件路径" "知识库名称" --client-id xxx --api-key xxx
```

**支持的文件类型**：PDF, Word, PPT, Excel, CSV, Markdown, TXT, 图片, Xmind, 音频

### IMA URL 重新导入

```bash
python .trae/scripts/ima_url_reimport.py "知识库名称"
```

### API 文档生成器

```bash
python .trae/scripts/api_doc_generator.py <zip_path>
```

自动解压 ZIP → 扫描源代码 → 提取 API 信息 → 生成 `API.md`

### 微信公众号文章搜索

```bash
# 基础搜索
python .trae/scripts/wechat_article_search.py <搜索关键词>

# 自定义条数
python .trae/scripts/wechat_article_search.py <搜索关键词> -n 30

# 指定输出文件
python .trae/scripts/wechat_article_search.py <搜索关键词> -o output.md

# 启用反爬
python .trae/scripts/wechat_article_search.py <搜索关键词> --ua-rotate
```

**搜索参数**：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `-n, --num` | 20 | 返回条数（最大 50） |
| `-o, --output` | - | 输出文件路径 |
| `-r, --resolve-url` | False | 解析真实微信文章链接 |
| `--ua-rotate` | False | 启用 User-Agent 轮换 |

### B站视频搜索

```bash
python .trae/scripts/bilibili_search.py <搜索关键词>
```

### 小红书笔记搜索

```bash
python .trae/scripts/xiaohongshu_search.py <搜索关键词>

# 指定 Cookie 文件
python .trae/scripts/xiaohongshu_search.py <搜索关键词> --cookie cookies.json
```

### 多平台搜索聚合

```bash
# 搜索所有平台
python .trae/scripts/multi_platform_search.py <搜索关键词>

# 跳过某个平台
python .trae/scripts/multi_platform_search.py <搜索关键词> --skip-xiaohongshu

# 自定义条数
python .trae/scripts/multi_platform_search.py <搜索关键词> --wechat-num 30 --bilibili-num 15 --xhs-num 20
```

### Agent Browser 网页自动化

```python
from agent_browser import Browser

browser = Browser()
browser.open("https://example.com")
refs = browser.snapshot()
browser.fill(refs["email"], "user@example.com")
browser.click(refs["submit"])
browser.close()
```

## 项目结构

```
.
├── .trae/
│   ├── commands/          # Trae 指令文档
│   └── scripts/           # Python 脚本
│       ├── .env.ima       # IMA API 凭证（已忽略）
│       ├── .xhs_cookies.json  # 小红书 Cookie（已忽略）
│       ├── ima_md_import.py
│       ├── ima_url_reimport.py
│       ├── api_doc_generator.py
│       ├── wechat_article_search.py
│       ├── bilibili_search.py
│       ├── xiaohongshu_search.py
│       ├── multi_platform_search.py
│       └── agent_browser.py
├── zips/                  # 技能包 ZIP（已忽略）
├── ima-skill/             # IMA 技能 + 接口文档
├── bilibili-all-in-one/   # B站技能 + 接口文档
├── agent-browser/         # Agent Browser 技能 + 接口文档
├── jisu-wechat-article/   # 极速微信文章技能 + 接口文档
├── xiaohongshu-skills/    # 小红书技能 + 接口文档
├── xiaohongshutools/      # 小红书工具技能 + 接口文档
├── mds/                   # 生成的 Markdown 文件（已忽略）
├── CLAUDE.md              # 项目开发记录
└── .gitignore
```

## 注意事项

- **小红书需要 Cookie**：搜索 API 需要登录态，请提前配置 Cookie 文件
- **Windows 编码**：Windows 控制台需设置 UTF-8 编码（emoji 字符问题）
- **反爬机制**：搜狗微信搜索有反爬，建议使用 `--ua-rotate` 参数
- **搜索结果**：所有搜索工具默认返回最近 24 个月内的数据
- **自动保存**：未指定输出文件时，会自动生成文件名并保存

## 依赖

- `requests>=2.31.0` - HTTP 请求库
- `cos-python-sdk-v5>=1.9.25` - 腾讯云 COS SDK（IMA 导入用）
- `beautifulsoup4>=4.12.0` - HTML 解析库
- `xhshow>=0.1.0` - 小红书请求签名库
