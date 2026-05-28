# CLAUDE.md - 项目开发记录

## 项目概述

本项目包含以下工具：
1. **IMA 知识库导入工具** - 批量导入文件到 IMA 知识库（ima.qq.com）
2. **IMA URL 重新导入工具** - 重新导入知识库中的 URL 条目（幂等更新）
3. **API 文档生成器** - 从技能包 ZIP 自动生成 API 接口文档
4. **微信公众号文章搜索** - 通过搜狗微信搜索抓取公众号文章
5. **B站视频搜索** - 搜索 B站视频并按互动数据排序
6. **小红书笔记搜索** - 搜索小红书笔记并按收藏量排序
7. **多平台搜索聚合** - 同时搜索微信、B站、小红书，聚合到单个 Markdown 文件
8. **Agent Browser** - Python API 封装，控制 agent-browser CLI 工具（网页自动化）

## 核心命令

```bash
# IMA 导入工具
python .trae/scripts/ima_md_import.py "文件路径" "知识库名称"

# IMA URL 重新导入工具
python .trae/scripts/ima_url_reimport.py "知识库名称"

# API 文档生成器
python .trae/scripts/api_doc_generator.py <zip_path>

# 微信公众号文章搜索
python .trae/scripts/wechat_article_search.py <搜索关键词>

# B站视频搜索
python .trae/scripts/bilibili_search.py <搜索关键词>

# 小红书笔记搜索
python .trae/scripts/xiaohongshu_search.py <搜索关键词>

# 多平台搜索聚合
python .trae/scripts/multi_platform_search.py <搜索关键词>

# Agent Browser（网页自动化）
python .trae/scripts/agent_browser.py

# 依赖安装
pip install -r .trae/scripts/requirements.txt
```

## 目录结构

```
.trae/
├── commands/          # Trae 指令文档
│   ├── ima-md-import.md
│   ├── ima-url-reimport.md
│   ├── api-doc-generator.md
│   ├── wechat-article-search.md
│   ├── bilibili-search.md
│   ├── xiaohongshu-search.md
│   └── multi-platform-search.md
└── scripts/           # Python 脚本
    ├── .env.ima       # IMA API 凭证（自动读取）
    ├── .xhs_cookies.json  # 小红书 Cookie 文件
    ├── ima_md_import.py
    ├── ima_url_reimport.py
    ├── api_doc_generator.py
    ├── wechat_article_search.py
    ├── bilibili_search.py
    ├── xiaohongshu_search.py
    ├── multi_platform_search.py
    └── agent_browser.py
zips/                  # 技能包 ZIP 文件
ima-skill/             # IMA 技能 + 接口文档
bilibili-all-in-one/   # B站技能 + 接口文档
agent-browser/         # Agent Browser 技能 + 接口文档
jisu-wechat-article/   # 极速微信文章搜索技能 + 接口文档
xiaohongshu-skills/    # 小红书技能 + 接口文档
xiaohongshutools/      # 小红书工具技能 + 接口文档
mds/                   # 生成的 Markdown 文件
```

## IMA 导入工具

### API 认证

- **Client ID**: `ima-openapi-clientid` 请求头
- **API Key**: `ima-openapi-apikey` 请求头
- 凭证存储在 `.trae/scripts/.env.ima`（自动读取）

### 关键 API 接口

详见 [ima-skill/API.md](ima-skill/API.md)

| 接口 | 用途 |
|------|------|
| `/openapi/wiki/v1/search_knowledge_base` | 搜索知识库 |
| `/openapi/wiki/v1/get_knowledge_list` | 获取文件列表 |
| `/openapi/wiki/v1/create_media` | 创建媒体，获取 COS 凭证 |
| `/openapi/wiki/v1/add_knowledge` | 添加知识到知识库 |

### 注意事项

- `search_knowledge_base` 返回 `kb_id` 和 `kb_name`（不是 `id` 和 `name`）
- `get_knowledge_list` 返回的文件名在 `title` 字段
- Windows 控制台需设置 UTF-8 编码（emoji 字符问题）

### 支持的文件类型

PDF, Word, PPT, Excel, CSV, Markdown, TXT, 图片, Xmind, 音频

## IMA URL 重新导入工具

### 功能说明

自动重新导入知识库中的所有 URL 条目。适用于需要刷新知识库中网页内容的场景。URL 导入是幂等的，重复导入会自动更新内容。

### 处理流程

1. 搜索知识库，获取知识库 ID
2. 获取知识库中所有 URL 条目（media_type=2）
3. 通过 get_media_info 接口获取每个条目的实际 URL
4. 分批重新导入 URL（每批最多 10 个，带 1s 间隔）

### 关键 API 接口

| 接口 | 用途 |
|------|------|
| `/openapi/wiki/v1/search_knowledge_base` | 搜索知识库 |
| `/openapi/wiki/v1/get_knowledge_list` | 获取 URL 条目列表 |
| `/openapi/wiki/v1/get_media_info` | 获取条目的实际 URL |
| `/openapi/wiki/v1/import_urls` | 批量导入 URL |

### 注意事项

- IMA API 没有提供删除接口（delete_knowledge 返回 404），因此脚本仅执行导入操作
- URL 导入是幂等的，重复导入相同 URL 会更新内容
- 批量导入时，每个 URL 的结果会单独返回 ret_code
- Windows 控制台需设置 UTF-8 编码（emoji 字符问题）

## API 文档生成器

### 处理流程

解压 ZIP → 创建目录结构 → 扫描源代码 → 提取 API 信息 → 生成 API.md

### 目录规则

- 主文件夹名称：去掉 ZIP 文件名中的版本号（如 `bilibili-all-in-one-1.0.12` → `bilibili-all-in-one`）
- 原始解压内容保留在主文件夹内
- API.md 生成在主文件夹根目录

### 提取的信息

API 基础地址、请求头、认证方式、接口端点、常量定义、错误码

### 支持的文件类型

`.py`, `.js`, `.ts`（源代码）、`.md`（文档）、`.json`, `.yaml`, `.yml`（配置）

## 微信公众号文章搜索

### 功能说明

通过搜狗微信搜索抓取微信公众号文章，以 Markdown 表格格式返回搜索结果。

### 搜索参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `-n, --num` | 20 | 返回条数（最大 50） |
| `-o, --output` | - | 输出文件路径 |
| `-r, --resolve-url` | False | 解析真实微信文章链接 |
| `--ua-rotate` | False | 启用 User-Agent 轮换 |

### 搜索策略

1. **翻页获取**：最多翻 5 页（每页 10 条，最多 50 条）
2. **时间倒序**：按文章创建时间倒序排列（最新在前）
3. **数量限制**：返回前 N 条结果（默认 20 条）
4. **反爬保护**：页间请求间隔 1 秒，避免触发验证码

### 输出格式

Markdown 表格，包含：序号、标题（带链接）、公众号、摘要、发布时间

### 时间范围

仅返回最近两年内（24个月）的文章

### 注意事项

- 搜狗微信搜索有反爬机制，频繁请求会触发验证码
- 建议使用 `--ua-rotate` 参数轮换 User-Agent
- 未指定输出文件时，会自动生成文件名并保存

## B站视频搜索

### 功能说明

搜索 B站视频，过滤最近两年内的数据，按收藏量/点赞量/播放量倒排输出。

### 处理流程

1. 使用 B站搜索 API 获取视频列表（多页搜索，最多 5 页）
2. 过滤最近两年内（24个月）创建的视频
3. 按收藏量 → 点赞量 → 播放量倒排
4. 输出 Markdown 表格

### 输出格式

Markdown 表格，包含：排名、标题（带链接）、作者、创建时间、播放量、点赞量、收藏量

### 注意事项

- 至少展示 20 个视频（除非搜索结果少于 20 个）
- 数字人性化格式化（如 100000 → 10万）
- 清理标题中的 HTML 标签

## 小红书笔记搜索

### 功能说明

搜索小红书笔记，过滤最近两年内的数据，按收藏量倒排输出。

### 前置条件

```bash
pip install requests xhshow
```

### Cookie 配置

小红书搜索 API 需要登录态，有两种方式提供 Cookie：

1. **命令行参数**：`--cookie <cookie文件.json>`
2. **默认路径**：`.trae/scripts/.xhs_cookies.json`

Cookie 文件格式（JSON）：
```json
{
  "web_session": "你的web_session值",
  "a1": "你的a1值"
}
```

### 处理流程

1. 使用小红书官方 Web API 搜索笔记
2. 配合 `xhshow` 库生成请求签名
3. 过滤最近两年内（24个月）创建的笔记
4. 按收藏量倒排（降序）
5. 输出 Markdown 表格

### 输出格式

Markdown 表格，包含：排名、标题（带链接）、作者、创建时间、点赞数、收藏数、评论数

### 注意事项

- 最多展示 20 条记录
- 必须提供 Cookie 文件
- 如遇"账号异常/风控"错误，建议更换 Cookie 或稍后再试

## 多平台搜索聚合

### 功能说明

同时搜索微信公众号、B站、小红书三个平台，将搜索结果聚合到单个 Markdown 文件中，按平台分类展示。

### 核心命令

```bash
# 搜索所有平台（默认各平台 20 条结果）
python .trae/scripts/multi_platform_search.py <搜索关键词>

# 指定输出文件
python .trae/scripts/multi_platform_search.py <搜索关键词> -o output.md

# 跳过某个平台
python .trae/scripts/multi_platform_search.py <搜索关键词> --skip-xiaohongshu
python .trae/scripts/multi_platform_search.py <搜索关键词> --skip-bilibili
python .trae/scripts/multi_platform_search.py <搜索关键词> --skip-wechat

# 自定义各平台返回条数
python .trae/scripts/multi_platform_search.py <搜索关键词> --wechat-num 30 --bilibili-num 15 --xhs-num 20
```

### 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `keyword` | string | - | 搜索关键词（必填） |
| `-o, --output` | string | - | 输出文件路径 |
| `--skip-wechat` | flag | False | 跳过微信公众号搜索 |
| `--skip-bilibili` | flag | False | 跳过B站搜索 |
| `--skip-xiaohongshu` | flag | False | 跳过小红书搜索 |
| `--wechat-num` | int | 20 | 微信公众号返回条数 |
| `--bilibili-num` | int | 20 | B站返回条数 |
| `--xhs-num` | int | 20 | 小红书返回条数 |

### 输出格式

Markdown 文件，包含三个平台的搜索结果表格，按平台分类展示。

### 注意事项

1. **小红书需要 Cookie**：小红书搜索 API 需要登录态，请提前配置 Cookie 文件
2. **搜索时间**：每个平台搜索约需 5-15 秒，总耗时约 15-45 秒
3. **自动保存**：未指定输出文件时，会自动生成文件名并保存
4. **错误处理**：某个平台搜索失败不会影响其他平台
5. **时间范围**：所有平台默认搜索最近两年内的数据
6. **微信搜索策略**：翻 5 页、按创建时间倒序、返回前 N 条

## Agent Browser 网页自动化工具

### 功能说明

Python API 封装，用于控制 agent-browser CLI 工具，实现网页自动化操作。

### 核心类

- **Browser** - 浏览器控制类
- **AuthManager** - 认证管理器类

### 主要 API

| 方法 | 用途 |
|------|------|
| `Browser.open(url)` | 打开网页 |
| `Browser.close()` | 关闭浏览器 |
| `Browser.snapshot()` | 获取页面快照（可交互元素） |
| `Browser.click(ref)` | 点击元素 |
| `Browser.fill(ref, text)` | 填写文本（清空后输入） |
| `Browser.type_text(ref, text)` | 输入文本（不清空） |
| `Browser.select(ref, option)` | 选择下拉选项 |
| `Browser.check(ref)` | 勾选复选框 |
| `Browser.press(key)` | 按键（如 Enter, Tab） |
| `Browser.scroll(direction, amount)` | 滚动页面 |
| `Browser.get_text(ref)` | 获取元素文本 |
| `Browser.get_url()` | 获取当前 URL |
| `Browser.get_title()` | 获取页面标题 |
| `Browser.wait()` | 等待条件满足 |
| `Browser.screenshot()` | 截图 |
| `Browser.pdf(output_path)` | 保存为 PDF |
| `Browser.eval_js(js_code)` | 执行 JavaScript |
| `Browser.state_save(path)` | 保存浏览器状态 |
| `Browser.state_load(path)` | 加载浏览器状态 |

### 使用示例

```python
from agent_browser import Browser

browser = Browser()
browser.open("https://example.com")
refs = browser.snapshot()
browser.fill(refs["email"], "user@example.com")
browser.click(refs["submit"])
browser.close()
```

### 注意事项

- 需要安装 agent-browser CLI 工具
- 支持会话持久化（session-name 参数）
- 支持设备模拟（set_device 方法）
- 支持视口设置（set_viewport 方法）

## 开发注意事项

### IMA 导入工具

1. MIME 类型映射：`.md` 等扩展名需自定义映射
2. COS SDK 需单独安装 `cos-python-sdk-v5`
3. 命令行参数优先级 > `.env.ima` 文件

### API 文档生成器

1. ZIP 解压文件夹名称可能与文件名不同，脚本会自动检测
2. 适合处理有明确 HTTP API 调用的项目（Python/JS）

### 搜索工具通用

1. 所有搜索工具默认时间范围为 24 个月
2. Windows 控制台需设置 UTF-8 编码（`sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')`）
3. 搜索结果自动保存为 Markdown 文件
4. 数字人性化格式化（如 100000 → 10万，100000000 → 1亿）
5. 清理标题中的 HTML 标签（B站搜索结果）
6. 小红书需要 Cookie 认证（`web_session` + `a1`），使用 `xhshow` 库生成请求签名

### 微信公众号搜索工具对比

项目中有两个微信公众号搜索工具：

| 工具 | 路径 | 特点 |
|------|------|------|
| **wechat_article_search.py** | `.trae/scripts/` | Markdown 表格输出，适合日常搜索，支持 User-Agent 轮换 |
| **jisu-wechat-article** | `zips/jisu-wechat-article/` | JSON 输出，支持正文抓取（`--fetch-content`），更详细的错误处理 |

### 依赖说明

详见 `.trae/scripts/requirements.txt`：
- `requests>=2.31.0` - HTTP 请求库
- `cos-python-sdk-v5>=1.9.25` - 腾讯云 COS SDK（IMA 导入用）
- `beautifulsoup4>=4.12.0` - HTML 解析库
- `xhshow>=0.1.0` - 小红书请求签名库

## 相关文档

- [IMA OpenAPI 接口文档](ima-skill/API.md)
- [B站技能接口文档](bilibili-all-in-one/API.md)
- [Agent Browser 接口文档](agent-browser/API.md)
- [极速微信文章接口文档](jisu-wechat-article/API.md)
- [小红书技能接口文档](xiaohongshu-skills/API.md)
- [小红书工具接口文档](xiaohongshutools/API.md)
- [IMA 导入指令](.trae/commands/ima-md-import.md)
- [IMA URL 重新导入指令](.trae/commands/ima-url-reimport.md)
- [API 文档生成指令](.trae/commands/api-doc-generator.md)
- [微信公众号文章搜索指令](.trae/commands/wechat-article-search.md)
- [B站视频搜索指令](.trae/commands/bilibili-search.md)
- [小红书笔记搜索指令](.trae/commands/xiaohongshu-search.md)
- [多平台搜索聚合指令](.trae/commands/multi-platform-search.md)
