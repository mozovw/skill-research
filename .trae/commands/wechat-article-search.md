# 微信公众号文章搜索指令

## 功能说明

通过搜狗微信搜索抓取微信公众号文章，以 Markdown 列表格式返回搜索结果。结果按发布时间倒序排列，仅返回最近两年内的数据，包含标题（带链接）、公众号名称、摘要和发布时间。

## 用法

```bash
# 基础搜索（默认 20 条结果）
python .trae/scripts/wechat_article_search.py <搜索关键词>

# 指定返回数量
python .trae/scripts/wechat_article_search.py <搜索关键词> -n 30

# 输出到指定文件
python .trae/scripts/wechat_article_search.py <搜索关键词> -o output.md

# 解析真实微信文章链接（较慢但更准确）
python .trae/scripts/wechat_article_search.py <搜索关键词> -r

# 启用 User-Agent 轮换（避免反爬）
python .trae/scripts/wechat_article_search.py <搜索关键词> --ua-rotate
```

## 输出格式

```markdown
## 搜索结果：关键词

共找到 X 条结果（最近两年）

| 序号 | 标题 | 公众号 | 摘要 | 发布时间 |
|------|------|--------|------|----------|
| 1 | [文章标题](文章链接) | 公众号名称 | 文章摘要内容... | 2024-01-01 12:00:00 |
| 2 | [文章标题](文章链接) | 公众号名称 | 文章摘要内容... | 2024-01-01 11:00:00 |
```

## 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `query` | string | - | 搜索关键词（必填） |
| `-n, --num` | int | 20 | 返回条数（最大 50） |
| `-o, --output` | string | - | 输出文件路径（可选） |
| `-r, --resolve-url` | flag | False | 尝试解析微信真实文章链接 |
| `--ua` | string | - | 自定义 User-Agent |
| `--ua-rotate` | flag | False | 启用内置 User-Agent 轮换 |
| `--retries` | int | 1 | 每个请求最大重试次数 |
| `--retry-delay` | float | 0.3 | 重试间隔秒数 |
| `--timeout` | float | 15.0 | 请求超时秒数 |

## 注意事项

1. **反爬机制**：搜狗微信搜索有较强的反爬限制，频繁请求会触发验证码
2. **User-Agent 轮换**：建议使用 `--ua-rotate` 参数轮换 User-Agent
3. **链接解析**：微信对真实 URL 有较强限制，解析可能失败
4. **频率控制**：过度使用可能导致 IP 临时受限
5. **自动保存**：未指定输出文件时，会自动生成文件名并保存

## 示例

```bash
# 搜索"AI 技术"相关文章
python .trae/scripts/wechat_article_search.py "AI 技术"

# 搜索"中钨高新 调研"，返回 5 条，解析真实链接
python .trae/scripts/wechat_article_search.py "中钨高新 调研" -n 5 -r
```

--- End Command ---
