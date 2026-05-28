# agent-browser API 接口文档

本文档详细描述了 agent-browser 技能中使用的所有 API 接口。

---

## 基础信息

### 认证方式

| 认证类型 | 说明 |
|----------|------|
| token | ```

State files contain session tokens in plainte... |
| auth | When automating a site that requires login, choose... |
| cookie | ```

**Option 3: Session name (auto-save/restore c... |
| token | - [HTTP Basic Auth](#http-basic-auth)
- [Cookie-Ba... |
| auth | # Authentication Patterns

Login flows, session pe... |
| cookie | - [Two-Factor Authentication](#two-factor-authenti... |
| auth | agent-browser set offline on                  # To... |
| cookie | 
```bash
agent-browser cookies                    ... |
| auth | 
- [Basic Proxy Configuration](#basic-proxy-config... |
| token | 
```bash
# Don't commit state files (contain auth ... |
| auth | Multiple isolated browser sessions with state pers... |
| cookie | agent-browser --session auth open https://app.exam... |
| token | Traditional approach:
```
Full DOM/HTML → AI parse... |

---

## 常量定义

| 常量名 | 值 |
|--------|-----|
| `AGENT_BROWSER_COLOR_SCHEME` | `dark agent-browser open https://example.com` |
| `AGENT_BROWSER_IDLE_TIMEOUT_MS` | `60000 agent-browser open example.com` |
| `STATE_FILE` | `"/tmp/auth-state.json"` |
| `AGENT_BROWSER_SESSION` | `"mysession"            # Default session name` |
| `AGENT_BROWSER_EXECUTABLE_PATH` | `"/path/chrome" # Custom browser path` |
| `AGENT_BROWSER_EXTENSIONS` | `"/ext1,/ext2"       # Comma-separated extension paths` |
| `AGENT_BROWSER_PROVIDER` | `"browserbase"         # Cloud browser provider` |
| `AGENT_BROWSER_STREAM_PORT` | `"9223"             # WebSocket streaming port` |
| `AGENT_BROWSER_HOME` | `"/path/to/agent-browser"  # Custom install location` |
| `PROXIES` | `(` |
| `PROXY_LIST` | `(` |
| `URLS` | `(` |
| `TEST_NAME` | `"${1:-e2e-test}"` |
| `RECORDING_DIR` | `"./test-recordings"` |

---

**文档版本**: 1.0.0  
**最后更新**: 2026-05-11  
**基于版本**: agent-browser
