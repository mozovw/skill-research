# IMA OpenAPI 接口文档

> **版本**: 1.1.7  
> **Base URL**: `https://ima.qq.com`  
> **认证方式**: HTTP Header  
> **协议**: HTTP POST + JSON Body

---

## 认证信息

所有请求必须携带以下 HTTP Header：

| Header | 说明 | 示例 |
|--------|------|------|
| `ima-openapi-clientid` | Client ID | `887f814074af50bb8443c97bc83459a6` |
| `ima-openapi-apikey` | API Key | `jDOID5Vp+bY5TtRV5G2SdAcILP1t5/0tzA8IETJbcdbffFXumKZVe6KIITIMJCzN+AVmffF3UQ==` |
| `Content-Type` | 内容类型 | `application/json` |

---

## 目录

- [一、笔记模块 (Notes)](#一笔记模块-notes)
  - [1.1 搜索笔记](#11-搜索笔记)
  - [1.2 获取笔记列表](#12-获取笔记列表)
  - [1.3 获取笔记内容](#13-获取笔记内容)
  - [1.4 新建笔记](#14-新建笔记)
  - [1.5 追加内容到笔记](#15-追加内容到笔记)
  - [1.6 获取笔记本列表](#16-获取笔记本列表)
- [二、知识库模块 (Knowledge Base)](#二知识库模块-knowledge-base)
  - [2.1 创建媒体](#21-创建媒体)
  - [2.2 添加知识](#22-添加知识)
  - [2.3 获取知识库信息](#23-获取知识库信息)
  - [2.4 浏览知识库内容](#24-浏览知识库内容)
  - [2.5 搜索知识库内容](#25-搜索知识库内容)
  - [2.6 搜索知识库列表](#26-搜索知识库列表)
  - [2.7 获取可添加的知识库列表](#27-获取可添加的知识库列表)
  - [2.8 检查文件名重复](#28-检查文件名重复)
  - [2.9 导入 URL](#29-导入-url)
  - [2.10 获取媒体信息](#210-获取媒体信息)

---

## 一、笔记模块 (Notes)

**Base Path**: `/openapi/note/v1`

### 1.1 搜索笔记

**接口**: `POST /openapi/note/v1/search_note`

**触发场景**: 用户说「搜索」「找笔记」「查找包含XX的内容」

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `search_type` | int | 否 | 检索方式：`0`=标题检索(默认)，`1`=正文检索 |
| `sort_type` | int | 否 | 排序方式：`0`=更新时间(默认)，`1`=创建时间，`2`=标题，`3`=大小 |
| `query_info` | object | 否 | 搜索条件，见下方 |
| `start` | int64 | **是** | 翻页起始编号 |
| `end` | int64 | **是** | 翻页终止编号，与 start 相差不超过 20 |

**query_info 结构**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `title` | string | 标题搜索关键词 |
| `content` | string | 正文搜索关键词 |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `search_note_infos` | array | 搜索结果列表 |
| `search_note_infos[].note_book_info` | object | 笔记信息 |
| `search_note_infos[].note_book_info.note_id` | string | 笔记唯一 ID |
| `search_note_infos[].note_book_info.title` | string | 标题 |
| `search_note_infos[].note_book_info.summary` | string | 简介 |
| `search_note_infos[].note_book_info.create_time` | int64 | 创建时间（Unix 毫秒） |
| `search_note_infos[].note_book_info.modify_time` | int64 | 修改时间（Unix 毫秒） |
| `search_note_infos[].note_book_info.note_ext_info.folder_id` | string | 所属笔记本 ID |
| `search_note_infos[].note_book_info.note_ext_info.folder_name` | string | 所属笔记本名称 |
| `search_note_infos[].highlightInfo` | object | 高亮匹配信息 |
| `is_end` | bool | 是否为最后一批数据 |
| `total_hit_num` | int64 | 检索命中结果总数 |

#### 示例请求

```json
{
  "search_type": 0,
  "query_info": {
    "title": "会议纪要"
  },
  "start": 0,
  "end": 20
}
```

---

### 1.2 获取笔记列表

**接口**: `POST /openapi/note/v1/list_note`

**触发场景**: 用户说「查看XX笔记本的笔记」「最近的笔记」「列出笔记」

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `folder_id` | string | 否 | 笔记本 ID，为空则拉取全部笔记 |
| `sort_type` | int | 否 | 排序方式：`0`=更新时间(默认) |
| `cursor` | string | **是** | 游标，首次传空字符串 `""` |
| `limit` | uint64 | **是** | 每页数量（0 < limit ≤ 20） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `note_book_list` | array | 笔记列表 |
| `note_book_list[].note_id` | string | 笔记唯一 ID |
| `note_book_list[].title` | string | 标题 |
| `note_book_list[].summary` | string | 简介 |
| `note_book_list[].create_time` | int64 | 创建时间（Unix 毫秒） |
| `note_book_list[].modify_time` | int64 | 修改时间（Unix 毫秒） |
| `note_book_list[].note_ext_info.folder_id` | string | 所属笔记本 ID |
| `note_book_list[].note_ext_info.folder_name` | string | 所属笔记本名称 |
| `is_end` | bool | 是否为最后一批数据 |

#### 示例请求

```json
{
  "folder_id": "",
  "sort_type": 0,
  "cursor": "",
  "limit": 20
}
```

---

### 1.3 获取笔记内容

**接口**: `POST /openapi/note/v1/get_doc_content`

**触发场景**: 用户说「读取笔记内容」「获取这篇笔记的纯文本」

> ⚠️ 需要用户是笔记作者

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `note_id` | string | **是** | 笔记唯一 ID |
| `target_content_format` | int | **是** | 内容格式：`0`=纯文本(推荐)，`1`=Markdown(不支持)，`2`=JSON |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `content` | string | 笔记文本内容（按指定格式返回） |

#### 示例请求

```json
{
  "note_id": "目标note_id",
  "target_content_format": 0
}
```

---

### 1.4 新建笔记

**接口**: `POST /openapi/note/v1/import_doc`

**触发场景**: 用户说「新建笔记」「导入笔记」「把这段内容保存为笔记」

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `content_format` | int | **是** | 固定为 `1`（Markdown），目前仅支持 Markdown |
| `content` | string | **是** | Markdown 格式正文内容，不要传空值 |
| `folder_id` | string | 否 | 关联的笔记本 ID |
| `folder_name` | string | 否 | 关联的笔记本名称 |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `note_id` | string | 新笔记的唯一 ID |

#### 示例请求

```json
{
  "content_format": 1,
  "content": "# 标题\n\n正文内容"
}
```

---

### 1.5 追加内容到笔记

**接口**: `POST /openapi/note/v1/append_doc`

**触发场景**: 用户说「在这篇笔记末尾追加内容」「把XX添加到笔记里」

> ⚠️ 需要用户是笔记作者

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `note_id` | string | **是** | 目标笔记的唯一 ID |
| `content_format` | int | **是** | 固定为 `1`（Markdown），仅支持 Markdown |
| `content` | string | **是** | 要追加的 Markdown 文本内容 |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `note_id` | string | 目标笔记的唯一 ID |

#### 示例请求

```json
{
  "note_id": "笔记ID",
  "content_format": 1,
  "content": "\n## 补充内容\n\n追加的文本"
}
```

---

### 1.6 获取笔记本列表

**接口**: `POST /openapi/note/v1/list_notebook`

**触发场景**: 用户说「列出笔记本」「有哪些分类」「查看笔记本目录」

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `cursor` | string | **是** | 游标，第一页传 `"0"`，后续传返回的 `next_cursor` |
| `limit` | uint64 | **是** | 每页数量（0 < limit ≤ 20） |
| `version` | string | 否 | 版本号，用于增量更新检查 |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `note_folder_infos` | array | 笔记本列表 |
| `note_folder_infos[].folder_id` | string | 笔记本唯一 ID |
| `note_folder_infos[].name` | string | 笔记本名称 |
| `note_folder_infos[].create_time` | int64 | 创建时间（Unix 毫秒） |
| `note_folder_infos[].modify_time` | int64 | 修改时间（Unix 毫秒） |
| `note_folder_infos[].note_number` | int64 | 笔记本内笔记数量 |
| `note_folder_infos[].parent_folder_id` | string | 上级笔记本 ID |
| `note_folder_infos[].folder_type` | int | 类型：`0`=用户自建，`1`=全部笔记，`2`=未分类 |
| `next_cursor` | string | 下次请求的起始游标 |
| `is_end` | bool | 是否为最后一批数据 |
| `next_version` | string | 版本号 |
| `need_update` | bool | 对比 version 是否需要更新 |

#### 示例请求

```json
{
  "cursor": "0",
  "limit": 20
}
```

---

## 二、知识库模块 (Knowledge Base)

**Base Path**: `/openapi/wiki/v1`

### 2.1 创建媒体

**接口**: `POST /openapi/wiki/v1/create_media`

**触发场景**: 上传文件到知识库的第一步，获取 COS 上传凭证。

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `file_name` | string | **是** | 文件名称（最长 1024 字符） |
| `file_size` | uint64 | **是** | 文件大小（字节） |
| `content_type` | string | **是** | MIME 类型 |
| `knowledge_base_id` | string | **是** | 知识库 ID |
| `file_ext` | string | **是** | 文件后缀名（无点号，如 `pdf`） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `media_id` | string | 媒体 ID |
| `cos_credential` | object | COS 上传凭证 |
| `cos_credential.token` | string | 临时 TOKEN |
| `cos_credential.secret_id` | string | 临时 Secret ID |
| `cos_credential.secret_key` | string | 临时 Secret Key |
| `cos_credential.start_time` | int64 | 凭证开始时间（秒级时间戳） |
| `cos_credential.expired_time` | int64 | 凭证过期时间（秒级时间戳） |
| `cos_credential.appid` | string | COS AppID |
| `cos_credential.bucket_name` | string | COS 桶名称 |
| `cos_credential.region` | string | COS 桶所在区域 |
| `cos_credential.custom_domain` | string | 自定义域名 |
| `cos_credential.cos_key` | string | COS 对象 Key |

#### 示例请求

```json
{
  "file_name": "report.pdf",
  "file_size": 1024000,
  "content_type": "application/pdf",
  "knowledge_base_id": "kb_id_123",
  "file_ext": "pdf"
}
```

---

### 2.2 添加知识

**接口**: `POST /openapi/wiki/v1/add_knowledge`

**触发场景**: 上传文件到知识库的最后一步，或直接添加网页 URL。

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `media_type` | int32 | **是** | 媒体类型（见枚举） |
| `media_id` | string | 条件 | 文件上传时必填，CreateMedia 返回的 ID |
| `title` | string | **是** | 标题 |
| `knowledge_base_id` | string | **是** | 知识库 ID |
| `folder_id` | string | 否 | 文件夹 ID（省略则添加到根目录） |
| `note_info` | object | 否 | 笔记内容信息 |
| `note_info.content_id` | string | 条件 | 笔记 ID（media_type=11 时必填） |
| `web_info` | object | 否 | 网页内容信息 |
| `web_info.content_id` | string | 条件 | 网页 URL（media_type=2 时必填） |
| `session_info` | object | 否 | 会话内容信息 |
| `file_info` | object | 否 | 文件信息 |
| `file_info.cos_key` | string | 条件 | COS 对象 Key（文件上传时必填） |
| `file_info.file_size` | uint64 | 条件 | 文件大小（文件上传时必填） |
| `file_info.file_name` | string | 条件 | 文件名称（文件上传时必填） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `media_id` | string | 媒体 ID |

#### 示例请求（添加文件）

```json
{
  "media_type": 1,
  "media_id": "media_id_123",
  "title": "report.pdf",
  "knowledge_base_id": "kb_id_123",
  "file_info": {
    "cos_key": "cos_key_123",
    "file_size": 1024000,
    "file_name": "report.pdf"
  }
}
```

#### 示例请求（添加笔记）

```json
{
  "media_type": 11,
  "note_info": {
    "content_id": "note_id_123"
  },
  "title": "笔记标题",
  "knowledge_base_id": "kb_id_123"
}
```

---

### 2.3 获取知识库信息

**接口**: `POST /openapi/wiki/v1/get_knowledge_base`

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `ids` | string[] | **是** | 知识库 ID 列表（1-20 个，不重复） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `infos` | object | 知识库信息映射 |
| `infos.<id>.id` | string | 知识库唯一 ID |
| `infos.<id>.name` | string | 知识库名称 |
| `infos.<id>.cover_url` | string | 封面图 URL |
| `infos.<id>.description` | string | 描述 |
| `infos.<id>.recommended_questions` | string[] | 推荐问题列表 |

#### 示例请求

```json
{
  "ids": ["kb_id_1", "kb_id_2"]
}
```

---

### 2.4 浏览知识库内容

**接口**: `POST /openapi/wiki/v1/get_knowledge_list`

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `cursor` | string | **是** | 游标，首次传空字符串 |
| `limit` | uint64 | **是** | 数量限制（1-50） |
| `knowledge_base_id` | string | **是** | 知识库 ID |
| `folder_id` | string | 否 | 文件夹 ID（省略则列出根目录） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `knowledge_list` | array | 知识条目列表 |
| `knowledge_list[].media_id` | string | 媒体 ID |
| `knowledge_list[].title` | string | 标题 |
| `knowledge_list[].parent_folder_id` | string | 所属文件夹 ID |
| `is_end` | bool | 是否到达列表末尾 |
| `next_cursor` | string | 下页游标 |
| `current_path` | array | 当前路径（文件夹层级） |

#### 示例请求

```json
{
  "knowledge_base_id": "kb_id_123",
  "cursor": "",
  "limit": 20
}
```

---

### 2.5 搜索知识库内容

**接口**: `POST /openapi/wiki/v1/search_knowledge`

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `query` | string | **是** | 搜索关键词 |
| `cursor` | string | **是** | 游标，首次传空字符串 |
| `knowledge_base_id` | string | **是** | 知识库 ID |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `info_list` | array | 搜索结果 |
| `info_list[].media_id` | string | 媒体 ID |
| `info_list[].title` | string | 标题 |
| `info_list[].parent_folder_id` | string | 所属文件夹 ID |
| `info_list[].highlight_content` | string | 高亮内容 |
| `is_end` | bool | 是否到达列表末尾 |
| `next_cursor` | string | 下页游标 |

#### 示例请求

```json
{
  "query": "关键词",
  "knowledge_base_id": "kb_id_123",
  "cursor": ""
}
```

---

### 2.6 搜索知识库列表

**接口**: `POST /openapi/wiki/v1/search_knowledge_base`

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `query` | string | **是** | 搜索关键词 |
| `cursor` | string | **是** | 游标，首次传空字符串 |
| `limit` | uint64 | **是** | 数量限制（1-20） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `info_list` | array | 搜索结果 |
| `info_list[].id` | string | 知识库 ID |
| `info_list[].name` | string | 知识库名称 |
| `info_list[].cover_url` | string | 封面图 URL |
| `is_end` | bool | 是否到达列表末尾 |
| `next_cursor` | string | 下页游标 |

#### 示例请求

```json
{
  "query": "产品文档",
  "cursor": "",
  "limit": 20
}
```

---

### 2.7 获取可添加的知识库列表

**接口**: `POST /openapi/wiki/v1/get_addable_knowledge_base_list`

**触发场景**: 用户想上传内容但不确定可以添加到哪些知识库时。

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `cursor` | string | **是** | 游标，首次传空字符串 |
| `limit` | uint64 | **是** | 数量限制（1-50） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `addable_knowledge_base_list` | array | 可添加的知识库列表 |
| `addable_knowledge_base_list[].id` | string | 知识库 ID |
| `addable_knowledge_base_list[].name` | string | 知识库名称 |
| `next_cursor` | string | 下页游标 |
| `is_end` | bool | 是否到达列表末尾 |

#### 示例请求

```json
{
  "cursor": "",
  "limit": 20
}
```

---

### 2.8 检查文件名重复

**接口**: `POST /openapi/wiki/v1/check_repeated_names`

**触发场景**: 上传文件到知识库前，检查是否已存在同名文件。

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `params` | array | **是** | 待检查的文件列表（1-2000 个） |
| `params[].name` | string | **是** | 文件名称 |
| `params[].media_type` | int32 | **是** | 媒体类型 |
| `knowledge_base_id` | string | **是** | 知识库 ID |
| `folder_id` | string | 否 | 文件夹 ID（省略则检查根目录） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `results` | array | 检查结果 |
| `results[].name` | string | 文件名称 |
| `results[].is_repeated` | bool | `true` 表示同名文件已存在 |

#### 示例请求

```json
{
  "params": [
    {"name": "report.pdf", "media_type": 1},
    {"name": "slides.pptx", "media_type": 4}
  ],
  "knowledge_base_id": "kb_id_123"
}
```

---

### 2.9 导入 URL

**接口**: `POST /openapi/wiki/v1/import_urls`

**触发场景**: 添加网页或微信公众号文章到知识库。

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `knowledge_base_id` | string | **是** | 知识库 ID |
| `folder_id` | string | **是** | 文件夹 ID |
| `urls` | string[] | **是** | URL 列表（1-10 个） |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `results` | object | URL→结果映射 |
| `results.<url>.url` | string | 导入的 URL |
| `results.<url>.ret_code` | int32 | 0=成功，非 0=失败 |
| `results.<url>.media_id` | string | 导入成功后返回的媒体 ID |

#### 示例请求

```json
{
  "knowledge_base_id": "kb_id_123",
  "folder_id": "folder_id_456",
  "urls": [
    "https://example.com/article",
    "https://mp.weixin.qq.com/s/xxxxx"
  ]
}
```

---

### 2.10 获取媒体信息

**接口**: `POST /openapi/wiki/v1/get_media_info`

**触发场景**: 用户想查看原文、分析原文、导出原文时。

#### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `media_id` | string | **是** | 媒体 ID |

#### 响应参数

| 字段 | 类型 | 说明 |
|------|------|------|
| `media_type` | int32 | 媒体类型 |
| `url_info` | object | 访问链接信息 |
| `url_info.url` | string | 访问链接 |
| `url_info.headers` | object | 访问链接所需 header |
| `notebook_ext_info` | object | 笔记扩展信息 |
| `notebook_ext_info.notebook_id` | string | 笔记 ID |

#### 示例请求

```json
{
  "media_id": "media_id_123"
}
```

---

## 附录

### A. 媒体类型枚举 (MediaType)

| 值 | 名称 | 说明 |
|----|------|------|
| 1 | PDF | `application/pdf` |
| 2 | 网页 | 直接 AddKnowledge，`web_info.content_id=<url>` |
| 3 | Word | `application/msword` 等 |
| 4 | PPT | `application/vnd.ms-powerpoint` 等 |
| 5 | Excel | `application/vnd.ms-excel` 等 |
| 6 | 微信公众号文章 | URL 匹配 `mp.weixin.qq.com/s` |
| 7 | MarkDown | `text/markdown` 等 |
| 9 | 图片 | `image/png`, `image/jpeg`, `image/webp` |
| 11 | 笔记 | 直接 AddKnowledge，`note_info.content_id=<doc_id>` |
| 12 | AI会话 | 直接 AddKnowledge，`session_info.content_id=<session_id>` |
| 13 | TXT | `text/plain` |
| 14 | Xmind | `application/x-xmind` 等 |
| 15 | 录音 | `audio/mpeg`, `audio/x-m4a`, `audio/wav`, `audio/aac` |
| 16 | 视频解析 | **不支持通过 skill 添加** |

### B. 错误码

| 错误码 | 名称 | 说明 |
|--------|------|------|
| 0 | OK | 成功 |
| 100001 | 参数错误 | 检查请求参数格式和必填字段 |
| 100002 | 无效 ID | 检查凭证配置 |
| 100003 | 服务器内部错误 | 等待后重试 |
| 100004 | size 不合法 / 空间不够 | 检查参数范围 |
| 100005 | 无权限 | 确认操作的是用户自己的笔记 |
| 100006 | 笔记已删除 | 告知用户该笔记不存在 |
| 100008 | 版本冲突 | 重新获取内容后再操作 |
| 100009 | 超过大小限制 | 拆分为多次写入 |
| 110001 | 参数非法 | 检查参数格式 |
| 110030 | 无权限 | 确认操作权限 |
| 20002 | apiKey超过最大限频 | 降低请求频率 |
| 20004 | apiKey 鉴权失败 | 检查凭证配置是否正确 |
| 210001 | PARAM_ERROR | 参数错误 |
| 210002 | REQ_WITH_INVALID_UID | 携带无效的 UID |
| 210003 | SERVICE_ERROR | 服务器内部错误 |
| 210004 | SPACE_NOT_ENOUGH | 用户空间不够 |
| 210005 | NOTE_NOT_OWNER | 不是笔记的作者 |
| 210006 | NOTE_IS_DELETE | 笔记已被删除 |
| 210008 | VERSION_CONFLICT | 版本冲突 |
| 210009 | CONTENT_SIZE_OVERLOAD | 单篇笔记超过最大限制 |
| 210030 | notebook_NAME_EXIST | 笔记本名称重复 |
| 210031 | notebook_NUM_LIMIT | 笔记本数量达到上限 |
| 210035 | FOLDER_NOT_EXIST | 笔记本不存在 |

---

**文档生成时间**: 2026-05-10  
**技能版本**: 1.1.7