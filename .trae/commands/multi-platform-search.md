# 多平台搜索聚合指令

同时搜索微信公众号、B站、小红书三个平台，将搜索结果聚合到单个 Markdown 文件中，按平台分类展示。

## 用法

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

## 微信公众号搜索规则

微信公众号搜索采用以下策略：
1. **翻页获取**：最多翻 5 页（每页 10 条，最多 50 条）
2. **时间倒序**：按文章创建时间倒序排列（最新在前）
3. **数量限制**：返回前 N 条结果（默认 20 条）
4. **反爬保护**：页间请求间隔 1 秒，避免触发验证码

## 示例

```bash
# 搜索"Python 教程"
python .trae/scripts/multi_platform_search.py "Python 教程"

# 搜索"AI 技术"，只搜索微信和B站
python .trae/scripts/multi_platform_search.py "AI 技术" --skip-xiaohongshu

# 搜索"机器学习"，输出到指定文件
python .trae/scripts/multi_platform_search.py "机器学习" -o ai_research.md
```

## 输出格式

```markdown
# 多平台搜索结果：关键词

搜索时间：2024-01-15 10:30:00

---

## 📱 微信公众号文章

| 序号 | 标题 | 公众号 | 摘要 | 发布时间 |
|------|------|--------|------|----------|
| 1 | [文章标题](链接) | 公众号名称 | 摘要内容... | 2024-01-15 12:00:00 |

---

## 📺 B站视频

| 排名 | 标题 | 作者 | 创建时间 | 播放量 | 点赞量 | 收藏量 |
|------|------|------|----------|--------|--------|--------|
| 1 | [视频标题](链接) | 作者名 | 2024-01-15 | 10万 | 5000 | 3000 |

---

## 📕 小红书笔记

| 排名 | 标题 | 作者 | 创建时间 | 点赞数 | 收藏数 | 评论数 |
|------|------|------|----------|--------|--------|--------|
| 1 | [标题](链接) | 作者名 | 2024-01-15 | 1000 | 500 | 200 |
```

## 参数说明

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

## 注意事项

1. **小红书需要 Cookie**：小红书搜索 API 需要登录态，请提前配置 Cookie 文件
2. **搜索时间**：每个平台搜索约需 5-15 秒，总耗时约 15-45 秒
3. **自动保存**：未指定输出文件时，会自动生成文件名并保存
4. **错误处理**：某个平台搜索失败不会影响其他平台
5. **时间范围**：所有平台默认搜索最近两年内的数据

--- End Command ---
