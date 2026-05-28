# Bilibili All-in-One API 接口文档

本文档详细描述了 bilibili-all-in-one 技能中使用的所有 Bilibili API 接口。

## 基础信息

### API 基础地址

| 域名 | 用途 |
|------|------|
| `https://api.bilibili.com` | 视频信息、统计数据、热门列表、字幕、弹幕、播放地址 |
| `https://member.bilibili.com` | 视频发布（上传、编辑、删除） |
| `https://upos-sz-upcdnbda2.bilivideo.com` | 视频文件上传 CDN |
| `https://www.bilibili.com` | Web 页面抓取备用 |
| `https://www.youtube.com` | YouTube 视频元数据（通过 oEmbed API） |

### 默认请求头

```
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36
Referer: https://www.bilibili.com
Origin: https://www.bilibili.com
```

### 认证方式

需要认证的接口需要在请求中携带 Cookie：

| Cookie 名称 | 说明 | 必需 |
|-------------|------|------|
| `SESSDATA` | Bilibili 会话令牌 | 是 |
| `bili_jct` | CSRF 令牌 | 是 |
| `buvid3` | 设备标识 | 否 |

---

## 1. 热门监控模块 (Hot Monitor)

### 1.1 获取热门视频

**接口地址**: `GET https://api.bilibili.com/x/web-interface/popular`

**说明**: 获取当前热门视频列表

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `pn` | int | 否 | 页码（从 1 开始），默认 1 |
| `ps` | int | 否 | 每页数量，默认 20 |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "list": [
      {
        "bvid": "BV1xx411c7mD",
        "aid": 12345678,
        "title": "视频标题",
        "desc": "视频描述",
        "pic": "https://i0.hdslb.com/bfs/archive/cover.jpg",
        "duration": 300,
        "pubdate": 1700000000,
        "owner": {
          "mid": 123456,
          "name": "UP主名称",
          "face": "https://i0.hdslb.com/bfs/face/avatar.jpg"
        },
        "stat": {
          "view": 100000,
          "danmaku": 5000,
          "like": 8000,
          "coin": 3000,
          "favorite": 2000,
          "share": 1000,
          "reply": 500
        }
      }
    ],
    "no_more": false
  }
}
```

**返回字段**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `bvid` | string | 视频 BV 号 |
| `aid` | int | 视频 AV 号 |
| `title` | string | 视频标题 |
| `desc` | string | 视频描述 |
| `pic` | string | 封面 URL |
| `duration` | int | 视频时长（秒） |
| `pubdate` | int | 发布时间（时间戳） |
| `owner.mid` | int | UP 主 UID |
| `owner.name` | string | UP 主名称 |
| `owner.face` | string | UP 主头像 URL |
| `stat.view` | int | 播放量 |
| `stat.danmaku` | int | 弹幕数 |
| `stat.like` | int | 点赞数 |
| `stat.coin` | int | 投币数 |
| `stat.favorite` | int | 收藏数 |
| `stat.share` | int | 分享数 |
| `stat.reply` | int | 评论数 |

---

### 1.2 获取热门系列列表

**接口地址**: `GET https://api.bilibili.com/x/web-interface/popular/series/list`

**说明**: 获取 trending 系列/话题列表

**请求参数**: 无

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "list": [
      {
        "number": 1,
        "subject": "系列主题",
        "status": 1,
        "name": "系列名称"
      }
    ]
  }
}
```

---

### 1.3 获取每周必看

**接口地址**: `GET https://api.bilibili.com/x/web-interface/popular/series/one`

**说明**: 获取每周必看视频列表

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `number` | int | 否 | 指定周数，不传则获取最新一周 |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "config": {
      "number": 1,
      "subject": "第1期",
      "label": "每周必看"
    },
    "list": [
      {
        "bvid": "BV1xx411c7mD",
        "title": "视频标题",
        "desc": "视频描述",
        "pic": "https://i0.hdslb.com/bfs/archive/cover.jpg",
        "duration": 300,
        "pubdate": 1700000000,
        "owner": {
          "mid": 123456,
          "name": "UP主名称"
        },
        "stat": {
          "view": 100000,
          "danmaku": 5000,
          "like": 8000,
          "coin": 3000,
          "favorite": 2000,
          "share": 1000,
          "reply": 500
        }
      }
    ]
  }
}
```

---

### 1.4 获取分区排行榜

**接口地址**: `GET https://api.bilibili.com/x/web-interface/ranking/v2`

**说明**: 获取指定分区的视频排行榜

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `rid` | int | 是 | 分区 ID |
| `type` | string | 是 | 排行类型，固定值 `all` |

**分区 ID 映射表**:

| 分区名称 | rid |
|----------|-----|
| 全站 | 0 |
| 动画 | 1 |
| 音乐 | 3 |
| 舞蹈 | 129 |
| 游戏 | 4 |
| 科技 | 188 |
| 生活 | 160 |
| 美食 | 211 |
| 汽车 | 223 |
| 时尚 | 155 |
| 娱乐 | 5 |
| 影视 | 23 |
| 电视剧 | 11 |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "list": [
      {
        "bvid": "BV1xx411c7mD",
        "title": "视频标题",
        "desc": "视频描述",
        "pic": "https://i0.hdslb.com/bfs/archive/cover.jpg",
        "duration": 300,
        "pubdate": 1700000000,
        "owner": {
          "mid": 123456,
          "name": "UP主名称"
        },
        "stat": {
          "view": 100000,
          "danmaku": 5000,
          "like": 8000,
          "coin": 3000,
          "favorite": 2000,
          "share": 1000,
          "reply": 500
        },
        "score": 98.5
      }
    ]
  }
}
```

---

## 2. 视频下载模块 (Downloader)

### 2.1 获取视频信息

**接口地址**: `GET https://api.bilibili.com/x/web-interface/view`

**说明**: 获取视频基本信息

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `bvid` | string | 是 | 视频 BV 号 |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "bvid": "BV1xx411c7mD",
    "aid": 12345678,
    "title": "视频标题",
    "desc": "视频描述",
    "pic": "https://i0.hdslb.com/bfs/archive/cover.jpg",
    "duration": 300,
    "owner": {
      "mid": 123456,
      "name": "UP主名称"
    },
    "stat": {
      "view": 100000,
      "danmaku": 5000,
      "like": 8000,
      "coin": 3000,
      "favorite": 2000,
      "reply": 500
    },
    "pages": [
      {
        "page": 1,
        "cid": 123456789,
        "part": "P1 标题",
        "duration": 300
      }
    ]
  }
}
```

---

### 2.2 获取视频详情

**接口地址**: `GET https://api.bilibili.com/x/web-interface/view/detail`

**说明**: 获取视频详细信息，包括标签和相关视频

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `bvid` | string | 是 | 视频 BV 号 |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "View": {
      "bvid": "BV1xx411c7mD",
      "aid": 12345678,
      "title": "视频标题",
      "desc": "视频描述",
      "pic": "https://i0.hdslb.com/bfs/archive/cover.jpg",
      "duration": 300,
      "owner": {
        "mid": 123456,
        "name": "UP主名称",
        "face": "https://i0.hdslb.com/bfs/face/avatar.jpg"
      },
      "stat": {
        "view": 100000,
        "danmaku": 5000,
        "like": 8000,
        "coin": 3000,
        "favorite": 2000,
        "share": 1000,
        "reply": 500
      }
    },
    "Tags": [
      {
        "tag_name": "标签1"
      },
      {
        "tag_name": "标签2"
      }
    ],
    "Related": [
      {
        "bvid": "BV1yy411c8nE",
        "title": "相关视频标题",
        "owner": {
          "name": "UP主名称"
        }
      }
    ]
  }
}
```

---

### 2.3 获取播放地址

**接口地址**: `GET https://api.bilibili.com/x/player/playurl`

**说明**: 获取视频播放地址，支持多种清晰度和格式

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `bvid` | string | 是 | 视频 BV 号 |
| `cid` | int | 是 | 视频 CID（从视频信息接口获取） |
| `qn` | int | 否 | 清晰度 ID，默认 80（1080p） |
| `fnval` | int | 否 | 流格式，4048 为 DASH 格式，0 为 FLV 格式 |
| `fourk` | int | 否 | 是否支持 4K，1 为支持 |

**清晰度映射表**:

| 清晰度 | qn |
|--------|-----|
| 360p | 16 |
| 480p | 32 |
| 720p | 64 |
| 1080p | 80 |
| 1080p+ | 112 |
| 4k | 120 |

**响应示例 (DASH 格式)**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "dash": {
      "video": [
        {
          "id": 80,
          "baseUrl": "https://cn-hnzz-cm-v-01.bilivideo.com/video.m4s",
          "bandwidth": 2000000,
          "codecs": "avc1.640028"
        }
      ],
      "audio": [
        {
          "id": 30280,
          "baseUrl": "https://cn-hnzz-cm-v-01.bilivideo.com/audio.m4s",
          "bandwidth": 128000,
          "codecs": "mp4a.40.2"
        }
      ]
    },
    "accept_quality": [120, 112, 80, 64, 32, 16]
  }
}
```

**响应示例 (FLV 格式)**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "durl": [
      {
        "url": "https://cn-hnzz-cm-v-01.bilivideo.com/video.flv",
        "size": 50000000
      }
    ]
  }
}
```

---

## 3. 弹幕模块 (Player)

### 3.1 获取弹幕

**接口地址**: `GET https://api.bilibili.com/x/v1/dm/list.so`

**说明**: 获取视频弹幕列表

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `oid` | int | 是 | 视频 CID |

**响应格式**: XML

**响应示例**:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<i>
  <d p="10.5,1,25,16777215,1700000000,0,abc123,12345678">弹幕内容</d>
  <d p="20.3,4,25,16777215,1700000001,0,def456,12345679">弹幕内容2</d>
</i>
```

**弹幕参数说明**:

| 参数位置 | 说明 |
|----------|------|
| p[0] | 弹幕出现时间（秒） |
| p[1] | 弹幕类型：1=滚动，4=底部固定，5=顶部固定 |
| p[2] | 字体大小 |
| p[3] | 颜色（十进制） |
| p[4] | 时间戳 |
| p[5] | 弹幕池：0=普通，1=字幕，2=特殊 |
| p[6] | 用户 hash |
| p[7] | 弹幕 ID |

---

## 4. 字幕模块 (Subtitle)

### 4.1 获取字幕信息

**接口地址**: `GET https://api.bilibili.com/x/player/v2`

**说明**: 获取视频字幕列表

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `bvid` | string | 是 | 视频 BV 号 |
| `cid` | int | 是 | 视频 CID |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "subtitle": {
      "subtitles": [
        {
          "id": 123456,
          "lan": "zh-CN",
          "lan_doc": "中文（简体）",
          "subtitle_url": "//i0.hdslb.com/bfs/subtitle/subtitle.json",
          "ai_type": 0,
          "ai_status": 1
        }
      ]
    }
  }
}
```

### 4.2 下载字幕文件

**接口地址**: `GET https:{subtitle_url}`

**说明**: 从字幕信息接口获取的 URL 下载字幕 JSON 文件

**请求参数**: 无（URL 已包含所有参数）

**响应示例**:

```json
{
  "body": [
    {
      "from": 0.0,
      "to": 2.5,
      "content": "字幕内容"
    },
    {
      "from": 2.5,
      "to": 5.0,
      "content": "字幕内容2"
    }
  ]
}
```

---

## 5. 用户信息模块 (Auth)

### 5.1 获取用户信息

**接口地址**: `GET https://api.bilibili.com/x/web-interface/nav`

**说明**: 获取当前登录用户信息（用于验证凭据）

**请求参数**: 无（需要携带 Cookie）

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "mid": 123456,
    "uname": "用户名",
    "vipType": 2,
    "level_info": {
      "current_level": 6
    }
  }
}
```

**返回字段**:

| 字段 | 类型 | 说明 |
|------|------|------|
| `mid` | int | 用户 UID |
| `uname` | string | 用户名 |
| `vipType` | int | 会员类型：0=非会员，1=月度大会员，2=年度大会员 |
| `level_info.current_level` | int | 用户等级（1-6） |

---

## 6. 视频发布模块 (Publisher)

### 6.1 预上传请求

**接口地址**: `GET https://member.bilibili.com/preupload`

**说明**: 获取上传参数，准备上传视频文件

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `name` | string | 是 | 文件名 |
| `size` | int | 是 | 文件大小（字节） |
| `r` | string | 是 | 上传类型，固定值 `upos` |
| `profile` | string | 是 | 上传配置，固定值 `ugcupos/bup` |
| `ssl` | int | 是 | SSL 开关，固定值 0 |
| `version` | string | 是 | 版本号，如 `2.14.0` |
| `build` | int | 是 | 构建号，如 `2140000` |
| `upcdn` | string | 是 | CDN 类型，固定值 `bda2` |
| `probe_version` | int | 是 | 探测版本，如 `20221109` |

**响应示例**:

```json
{
  "upos_uri": "upos://video/202401/xx/xxxxx.mp4",
  "auth": "auth_token",
  "biz_id": 123456789,
  "chunk_size": 4194304,
  "endpoints": ["https://upos-sz-upcdnbda2.bilivideo.com"]
}
```

---

### 6.2 初始化分片上传

**接口地址**: `POST https://upos-sz-upcdnbda2.bilivideo.com/{upos_key}?uploads=`

**说明**: 初始化分片上传，获取 upload_id

**请求头**:

| 头名称 | 值 |
|--------|-----|
| `X-Upos-Auth` | auth 令牌 |

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `uploads` | string | 是 | 固定空字符串 |
| `output` | string | 是 | 输出格式，固定值 `json` |

**响应示例**:

```json
{
  "upload_id": "xxxxx"
}
```

---

### 6.3 上传分片

**接口地址**: `PUT https://upos-sz-upcdnbda2.bilivideo.com/{upos_key}`

**说明**: 上传视频分片数据

**请求头**:

| 头名称 | 值 |
|--------|-----|
| `X-Upos-Auth` | auth 令牌 |
| `Content-Type` | `application/octet-stream` |

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `partNumber` | int | 是 | 分片序号（从 1 开始） |
| `uploadId` | string | 是 | 上传 ID |
| `chunk` | int | 是 | 分片索引（从 0 开始） |
| `chunks` | int | 是 | 总分片数 |
| `size` | int | 是 | 当前分片大小 |
| `start` | int | 是 | 起始字节位置 |
| `end` | int | 是 | 结束字节位置 |
| `total` | int | 是 | 文件总大小 |

**响应状态码**: 200 或 202 表示成功

---

### 6.4 完成上传

**接口地址**: `POST https://upos-sz-upcdnbda2.bilivideo.com/{upos_key}`

**说明**: 完成分片上传，合并所有分片

**请求头**:

| 头名称 | 值 |
|--------|-----|
| `X-Upos-Auth` | auth 令牌 |

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `output` | string | 是 | 输出格式，固定值 `json` |
| `name` | string | 是 | 文件名 |
| `profile` | string | 是 | 上传配置，固定值 `ugcupos/bup` |
| `uploadId` | string | 是 | 上传 ID |
| `biz_id` | int | 是 | 业务 ID |

**请求体**:

```json
{
  "parts": [
    {
      "partNumber": 1,
      "eTag": "etag"
    },
    {
      "partNumber": 2,
      "eTag": "etag"
    }
  ]
}
```

---

### 6.5 上传封面

**接口地址**: `POST https://api.bilibili.com/x/vu/web/cover/up`

**说明**: 上传视频封面图片

**请求参数** (Form Data):

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `cover` | string | 是 | Base64 编码的图片数据（格式：`data:image/jpeg;base64,{base64}`） |
| `csrf` | string | 是 | CSRF 令牌（bili_jct） |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "url": "https://i0.hdslb.com/bfs/archive/cover.jpg"
  }
}
```

---

### 6.6 提交视频发布

**接口地址**: `POST https://api.bilibili.com/x/vu/web/add`

**说明**: 提交视频进行发布

**请求体**:

```json
{
  "videos": [
    {
      "filename": "视频文件名",
      "title": "视频标题",
      "desc": ""
    }
  ],
  "title": "视频标题",
  "desc": "视频描述",
  "tag": "标签1,标签2,标签3",
  "tid": 171,
  "cover": "封面URL",
  "dynamic": "动态内容",
  "copyright": 1,
  "no_reprint": 1,
  "open_elec": 0,
  "csrf": "CSRF令牌",
  "dtime": 0
}
```

**请求字段说明**:

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `videos[].filename` | string | 是 | 上传后的视频文件名 |
| `videos[].title` | string | 是 | 视频标题 |
| `videos[].desc` | string | 否 | 视频描述 |
| `title` | string | 是 | 视频标题（最长 80 字符） |
| `desc` | string | 否 | 视频描述（最长 2000 字符） |
| `tag` | string | 是 | 标签，逗号分隔（最多 12 个，每个最长 20 字符） |
| `tid` | int | 是 | 分区 ID |
| `cover` | string | 否 | 封面 URL |
| `dynamic` | string | 否 | 动态/Feed 文本 |
| `copyright` | int | 是 | 版权：1=原创，2=转载 |
| `no_reprint` | int | 是 | 1=禁止转载，0=允许转载 |
| `open_elec` | int | 是 | 1=开启充电，0=关闭充电 |
| `csrf` | string | 是 | CSRF 令牌 |
| `dtime` | int | 否 | 定时发布时间戳（0=立即发布） |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "aid": 12345678,
    "bvid": "BV1xx411c7mD"
  }
}
```

---

### 6.7 保存草稿

**接口地址**: `POST https://api.bilibili.com/x/vu/web/draft/add`

**说明**: 保存视频为草稿

**请求体**:

```json
{
  "videos": [
    {
      "filename": "视频文件名",
      "title": "视频标题",
      "desc": ""
    }
  ],
  "title": "视频标题",
  "desc": "视频描述",
  "tag": "标签1,标签2",
  "tid": 171,
  "cover": "封面URL",
  "csrf": "CSRF令牌"
}
```

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {
    "aid": 12345678
  }
}
```

---

### 6.8 编辑视频

**接口地址**: `POST https://api.bilibili.com/x/vu/web/edit`

**说明**: 编辑已发布视频的元数据

**请求体**:

```json
{
  "aid": 12345678,
  "title": "新标题",
  "desc": "新描述",
  "tag": "标签1,标签2",
  "tid": 171,
  "cover": "新封面URL",
  "csrf": "CSRF令牌"
}
```

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {}
}
```

---

### 6.9 删除视频

**接口地址**: `POST https://api.bilibili.com/x/vu/web/archive/del`

**说明**: 删除已发布的视频

**请求参数** (Form Data):

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `aid` | int | 是 | 视频 AV 号 |
| `csrf` | string | 是 | CSRF 令牌 |

**响应示例**:

```json
{
  "code": 0,
  "message": "0",
  "data": {}
}
```

---

## 7. YouTube 接口 (Watcher)

### 7.1 获取 YouTube 视频信息

**接口地址**: `GET https://www.youtube.com/oembed`

**说明**: 通过 oEmbed API 获取 YouTube 视频元数据

**请求参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `url` | string | 是 | YouTube 视频 URL |
| `format` | string | 否 | 响应格式，固定值 `json` |

**响应示例**:

```json
{
  "title": "视频标题",
  "author_name": "频道名称",
  "author_url": "https://www.youtube.com/channel/UCxxxxx",
  "thumbnail_url": "https://i.ytimg.com/vi/xxxxx/hqdefault.jpg"
}
```

---

## 8. WBI 签名机制

部分 Bilibili API 接口需要使用 WBI（Web Interface）签名机制来验证请求。

### 8.1 签名步骤

1. 获取 `img_key` 和 `sub_key`（从导航接口获取）
2. 将两个 key 拼接后，按照固定索引表提取字符，生成 `mixin_key`（截取前 32 位）
3. 在请求参数中添加 `wts`（当前时间戳）
4. 对参数按 key 排序，拼接成查询字符串
5. 将查询字符串与 `mixin_key` 拼接后计算 MD5，得到 `w_rid`

### 8.2 索引表

```python
mixin_key_enc_tab = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35,
    27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13,
    37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4,
    22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36, 20, 34, 44, 52,
]
```

### 8.3 签名代码示例

```python
import hashlib
import time

def generate_wbi_sign(params, img_key, sub_key):
    mixin_key_enc_tab = [46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36, 20, 34, 44, 52]
    
    raw_key = img_key + sub_key
    mixin_key = "".join(raw_key[i] for i in mixin_key_enc_tab)[:32]
    
    params["wts"] = int(time.time())
    sorted_params = dict(sorted(params.items()))
    query = "&".join(f"{k}={v}" for k, v in sorted_params.items())
    wbi_sign = hashlib.md5((query + mixin_key).encode()).hexdigest()
    params["w_rid"] = wbi_sign
    
    return params
```

---

## 错误码说明

| 错误码 | 说明 |
|--------|------|
| 0 | 成功 |
| -1 | 请求错误 |
| -2 | 请求错误 |
| -3 | 请求错误 |
| -400 | 请求错误 |
| -101 | 未登录 |
| -111 | CSRF 校验失败 |
| 400 | 请求错误 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 412 | 请求被拦截 |
| 60003 | 服务器内部错误 |

---

## 附录

### A. 视频质量映射

| 清晰度 | qn | 说明 |
|--------|-----|------|
| 360p | 16 | 流畅 |
| 480p | 32 | 清晰 |
| 720p | 64 | 高清 |
| 1080p | 80 | 超清 |
| 1080p+ | 112 | 高帧率 |
| 4k | 120 | 4K |

### B. 弹幕类型

| 类型值 | 说明 |
|--------|------|
| 1 | 滚动弹幕（从右到左） |
| 4 | 底部固定弹幕 |
| 5 | 顶部固定弹幕 |

### C. 支持的字幕格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| SRT | .srt | SubRip 字幕格式（默认） |
| ASS | .ass | Advanced SubStation Alpha |
| VTT | .vtt | WebVTT 格式 |
| TXT | .txt | 纯文本格式 |
| JSON | .json | JSON 格式 |

### D. 常用分区 ID

| 分区名称 | TID |
|----------|-----|
| 生活-日常 | 21 |
| 生活-搞笑 | 138 |
| 游戏-单机游戏 | 171 |
| 游戏-电子竞技 | 172 |
| 动画-国产动画 | 153 |
| 音乐-原创音乐 | 31 |
| 舞蹈-宅舞 | 20 |
| 科技-数码 | 188 |
| 美食-美食制作 | 212 |

---

**文档版本**: 1.0.0  
**最后更新**: 2026-05-11  
**基于版本**: bilibili-all-in-one-1.0.12
