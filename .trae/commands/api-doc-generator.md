# API 文档生成指令

从技能包 ZIP 文件生成 API 接口文档。

## 用法

```bash
python .trae/scripts/api_doc_generator.py <zip_path>
```

## 示例

```bash
# 处理 bilibili 技能包
python .trae/scripts/api_doc_generator.py bilibili-all-in-one-1.0.12.zip

# 处理 12306 技能包
python .trae/scripts/api_doc_generator.py 12306-2.0.1.zip
```

## 处理流程

1. **解压 ZIP 文件**：自动处理不同 ZIP 内部结构（单文件夹、多文件夹、扁平结构）
2. **创建规范目录结构**：去掉版本号，统一目录层级
3. **扫描源代码**：递归扫描 `.py`, `.js`, `.ts`, `.md`, `.json`, `.yaml`, `.yml` 文件
4. **提取 API 信息**：自动识别基础地址、请求头、认证方式、接口端点、常量、错误码
5. **生成 API.md 文档**：输出结构化的接口文档

## 输出结构

```
<zip_parent_dir>/
├── <base_name>/                    # 主文件夹（去掉版本号）
│   ├── <zip_name>/                 # 原始解压内容
│   │   ├── src/
│   │   ├── main.py
│   │   └── ...
│   │
│   └── API.md                      # 生成的 API 文档
│
└── <zip_name>.zip                  # 原始 ZIP 文件
```

### 目录规则

- **主文件夹名称**：去掉 ZIP 文件名中的版本号（如 `bilibili-all-in-one-1.0.12` → `bilibili-all-in-one`）
- **子文件夹名称**：保留原始 ZIP 文件名（含版本号）
- **API.md 位置**：主文件夹根目录

## 参数说明

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `zip_path` | string | 是 | ZIP 压缩包的完整路径 |

## 提取的信息

| 信息类型 | 说明 |
|---------|------|
| API 基础地址 | 从 `BASE_URL`, `API_URL`, `SEARCH_URL` 等常量提取 |
| 默认请求头 | 从 `HEADERS`, `DEFAULT_UA` 等变量提取 |
| 认证方式 | 识别 `API_KEY`, `TOKEN`, `COOKIE` 等认证关键词 |
| 接口端点 | 匹配 `GET/POST/PUT/DELETE` 请求及 URL 路径 |
| 常量定义 | 提取大写字母常量（如 `TIMEOUT`, `MAX_RETRIES`） |
| 错误码 | 提取错误码映射关系 |

## 注意事项

- 不修改原始文件（只读分析）
- 保留原始解压内容
- API.md 放在主文件夹根目录
- 自动清理临时解压目录
- 支持多种 ZIP 内部结构

--- End Command ---
