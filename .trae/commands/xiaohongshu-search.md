# 小红书笔记搜索指令

从小红书搜索笔记，按收藏量倒排输出。

## 前置条件

需要安装小红书工具依赖：
```bash
pip install requests xhshow
```

## 用法

```bash
# 仅输出到控制台
python .trae/scripts/xiaohongshu_search.py <搜索关键词>

# 输出到控制台 + 保存到文件
python .trae/scripts/xiaohongshu_search.py <搜索关键词> <输出文件.md>

# 使用 Cookie 文件（用于更稳定的搜索）
python .trae/scripts/xiaohongshu_search.py <搜索关键词> --cookie <cookie文件.json>
```

## 示例

```bash
python .trae/scripts/xiaohongshu_search.py "Python 教程"
python .trae/scripts/xiaohongshu_search.py "美妆教程" xiaohongshu_search_美妆.md
python .trae/scripts/xiaohongshu_search.py "AI" --cookie cookies.json
```

## Cookie 配置（可选）

小红书搜索 API 需要登录态。有两种方式提供 Cookie：

1. **命令行参数**：`--cookie <cookie文件.json>`
2. **默认路径**：将 Cookie 文件放在 `.trae/scripts/.xhs_cookies.json`

Cookie 文件格式（JSON）：
```json
{
  "web_session": "你的web_session值",
  "a1": "你的a1值"
}
```

## 处理流程

### 1. 搜索笔记

使用小红书官方 Web API（`edith.xiaohongshu.com`）搜索笔记，配合 `xhshow` 库生成请求签名。

### 2. 过滤条件

- **时间过滤**：只保留最近两年内（24个月）创建的笔记
- **排序规则**：收藏量 - 倒排（降序）

### 3. 输出格式

```markdown
## 搜索结果：<搜索关键词>

共找到 X 个笔记（最近两年）

| 排名 | 标题 | 作者 | 创建时间 | 点赞数 | 收藏数 | 评论数 |
|------|------|------|----------|--------|--------|--------|
| 1 | [标题](https://www.xiaohongshu.com/explore/笔记ID?xsec_token=xxx) | 作者名 | 2024-01-15 | 1000 | 500 | 200 |
| 2 | [标题](https://www.xiaohongshu.com/explore/笔记ID?xsec_token=xxx) | 作者名 | 2024-02-20 | 800 | 400 | 150 |
```

### 4. 数据字段

- **标题**：包含可点击链接（带 xsec_token）
- **作者**：笔记作者昵称
- **创建时间**：YYYY-MM-DD 格式（从 note_id 中提取）
- **点赞数/收藏数/评论数**：格式化显示

### 5. 注意事项

- **输出格式**：使用 Markdown 表格形式
- **展示数量**：最多展示 20 条记录
- 数字人性化格式化（如 100000 → 10万）
- 如果某字段不可用，显示 "-"
- **必须提供 Cookie**：小红书搜索 API 需要登录态，请通过 `--cookie` 参数或默认路径提供 Cookie 文件
- 如遇"账号异常/风控"错误，建议更换 Cookie 或稍后再试
