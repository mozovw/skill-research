# jisu-wechat-article API 接口文档

本文档详细描述了 jisu-wechat-article 技能中使用的所有 API 接口。

---

## 基础信息

### API 基础地址

| 域名 | 用途 |
|------|------|
| `https://weixin.sogou.com/weixin` | 搜狗微信搜索接口 |

### 默认请求头

```
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36
Referer: https://weixin.sogou.com/
```

### 认证方式

无需认证，但需要处理搜狗反爬机制（验证码、antispider 风控）。

---

## 接口列表

### search.py

#### 1. 搜索微信公众号文章

**接口地址**: `GET https://weixin.sogou.com/weixin`

**来源文件**: `search.py`

**请求参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `type` | string | 是 | 搜索类型，固定为 `2`（文章搜索） |
| `query` | string | 是 | 搜索关键词 |

**代码上下文**:

```python
SEARCH_URL = "https://weixin.sogou.com/weixin"
DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)
```

#### 2. 解析微信真实文章链接

**接口地址**: 搜狗中间跳转链接解析

**来源文件**: `search.py`

**说明**: 搜狗搜索结果中的链接是中间跳转链接，需要通过 HTTP 302 重定向获取真实的微信公众号文章链接。

**代码上下文**:

```python
def _resolve_real_url(
    url: str,
    timeout: float = 10.0,
    ua_candidates: Optional[List[str]] = None,
    sleep_s: float = 0.2,
    retries: int = 1,
    retry_delay: float = 0.3,
) -> Optional[str]:
```

#### 3. 提取文章正文内容

**接口地址**: `https://mp.weixin.qq.com/s/xxx`

**来源文件**: `search.py`

**说明**: 从微信公众号文章页面提取正文文本，选择器为 `#js_content`。

**代码上下文**:

```python
def _extract_article_content(
    url: str,
    timeout: float,
    ua_candidates: Optional[List[str]],
    max_chars: int,
    retries: int = 1,
    retry_delay: float = 0.3,
) -> Dict[str, str]:
```

---

## 命令行用法

```bash
# 基础搜索
python search.py "关键词"

# 指定返回数量
python search.py "关键词" -n 20

# 解析真实链接
python search.py "关键词" -r

# 抓取文章正文
python search.py "关键词" --fetch-content

# 输出到 JSON 文件
python search.py "关键词" -o output.json

# 启用 User-Agent 轮换
python search.py "关键词" --ua-rotate

# 完整示例
python search.py "中钨高新 调研" -n 5 -r --fetch-content --ua-rotate --retries 2
```

### 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `query` | string | - | 搜索关键词（必填） |
| `-n, --num` | int | 10 | 返回条数（最大 50） |
| `-o, --output` | string | - | 输出 JSON 文件路径 |
| `-r, --resolve-url` | flag | False | 尝试解析微信真实文章链接 |
| `--fetch-content` | flag | False | 尝试抓取文章正文文本 |
| `--content-max-chars` | int | 6000 | 正文文本最大字符数 |
| `--ua` | string | - | 自定义 User-Agent |
| `--ua-rotate` | flag | False | 启用内置 User-Agent 轮换 |
| `--retries` | int | 1 | 每个请求最大重试次数 |
| `--retry-delay` | float | 0.3 | 重试间隔秒数 |
| `--keep-antispider` | flag | False | 保留 antispider 风控链接 |
| `--timeout` | float | 15.0 | 请求超时秒数 |

---

## 输出字段

### 搜索结果

```json
{
  "ok": true,
  "query": "搜索关键词",
  "count": 10,
  "items": [
    {
      "title": "文章标题",
      "url": "搜狗中间链接",
      "detail_url": "可用详情链接",
      "summary": "文章摘要",
      "publish_time": "2024-01-01 12:00:00",
      "source_account": "公众号名称"
    }
  ]
}
```

### 解析链接后（`-r`）

```json
{
  "url_real": "真实微信公众号文章链接",
  "resolve_status": "ok | blocked | empty"
}
```

### 抓取正文后（`--fetch-content`）

```json
{
  "content_url": "文章内容链接",
  "content_status": "ok | blocked | parse_empty | fetch_error",
  "content_error": "",
  "content_title": "文章标题",
  "content_text": "文章正文文本..."
}
```

---

## 常量定义

| 常量名 | 值 |
|--------|-----|
| `SEARCH_URL` | `https://weixin.sogou.com/weixin` |
| `DEFAULT_UA` | Chrome 122 User-Agent |

---

## 错误码说明

| 状态 | 说明 |
|------|------|
| `blocked` | 触发反爬（验证码/antispider） |
| `parse_empty` | 页面解析失败，未找到内容 |
| `fetch_error` | 请求失败 |
| `no_mp_url` | 未找到微信公众号文章链接 |
| `empty` | 链接解析结果为空 |

---

## 注意事项

1. **反爬机制**: 搜狗微信搜索有较强的反爬限制，频繁请求会触发验证码
2. **User-Agent 轮换**: 建议使用 `--ua-rotate` 参数轮换 User-Agent
3. **请求间隔**: 建议设置合理的重试间隔（`--retry-delay`）
4. **链接解析**: 微信对真实 URL 有较强限制，解析可能失败
5. **频率控制**: 过度使用可能导致 IP 临时受限

---

**文档版本**: 1.0.0  
**最后更新**: 2026-05-13  
**基于版本**: jisu-wechat-article-1.0.3
