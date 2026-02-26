---
name: feishu-docs
description: |
  飞书文档操作技能。当用户提到飞书、Lark、文档下载、文档上传、
  飞书文件、云文档、导出文档、导入文档、发送文件到飞书等关键词时触发。
  支持操作：飞书云文档（文档/表格/幻灯片）的导出和导入、普通文件的下载和上传、
  消息发送。用户需要提供飞书应用的 App ID 和 App Secret 才能使用。
compatibility: |
  需要飞书应用凭证（App ID, App Secret）
  需要 Python 3.8+ 环境
  依赖：requests
---

# 飞书文档操作技能

## 概述

帮助用户通过飞书 API 操作文档和文件。支持：

1. **飞书云文档** - 文档、表格、幻灯片的导出和导入
2. **普通文件** - 图片、附件的下载和上传
3. **消息发送** - 发送文本和文件到飞书聊天

---

## ⚠️ 使用须知（Agent 必读）

### 1. 安装依赖

```bash
cd "E:\coding_things\skills\feishu_skills\.claude\skills\feishu-docs"
pip install requests
```

### 2. 飞书凭证配置

**方式一：从 openclaw.json 读取（推荐）**

凭证已配置在 `~/.openclaw/openclaw.json`：
```json
{
  "channels": {
    "feishu": {
      "enabled": true,
      "accounts": {
        "main": {
          "appId": "cli_xxxxxx",
          "appSecret": "xxxxxx"
        }
      }
    }
  }
}
```

Agent 调用时自动读取，无需用户重复输入。

**方式二：手动传入**

如果用户没有配置 openclaw.json，询问 App ID 和 App Secret：
1. 进入 [飞书开发者后台](https://open.feishu.cn/app)
2. 创建企业自建应用
3. 获取 **App ID** 和 **App Secret**
4. 开启必要权限（见下方）

### 3. 必需权限

| 操作 | 需要的权限 |
|-----|-----------|
| 云文档导出 | `drive:drive:readonly`, `drive:file:readonly` |
| 云文档导入 | `drive:drive`, `docx:document:write` |
| 文件下载 | `im:file:readonly`, `im:resource` |
| 文件上传/发送 | `im:message:send_as_bot` |
| 消息发送 | `im:chat:readonly`, `im:message:send_as_bot`, `im:message.group_msg` |

---

## 🚀 使用方法（Agent 调用）

### 方式一：CLI 命令（推荐）

已封装为命令行工具，Agent 可直接调用：

```bash
# 导出云文档
python -m scripts export_doc --doc-id=doxcnxxx --output=./报告.docx --format=docx

# 下载 Wiki 页面（支持云文档和附件）
python -m scripts download_wiki --wiki-url=https://xxx.feishu.cn/wiki/AbCdEfGh --output=./报告.docx

# 导入云文档
python -m scripts import_doc --file=./数据.csv --name="销售报表"

# 下载普通文件
python -m scripts download_file --file-key=fileV2xxx --output=./附件.pdf

# 上传文件
python -m scripts upload_file --file=./报告.docx

# 发送文本消息
python -m scripts send_text --chat-id=oc_xxx --text="Hello 飞书！"

# 发送文件
python -m scripts send_file --chat-id=oc_xxx --file=./报告.docx
```

### 方式二：Python 脚本（高级）

```python
from scripts import TokenManager, DocumentClient, FileClient, MessageClient

# 读取 openclaw.json 配置
import json
with open(os.path.expanduser("~/.openclaw/openclaw.json")) as f:
    config = json.load(f)
    app_id = config["channels"]["feishu"]["accounts"]["main"]["appId"]
    app_secret = config["channels"]["feishu"]["accounts"]["main"]["appSecret"]

# 初始化
token_manager = TokenManager(app_id, app_secret)
doc_client = DocumentClient(token_manager)
file_client = FileClient(token_manager)
msg_client = MessageClient(token_manager)

# 导出文档
doc_client.export_and_download("doxcnxxx", "./output.docx")

# 导入文档
doc_client.import_document("./data.csv")

# 发送消息
msg_client.send_text("oc_xxx", "Hello!")
```

---

## 📋 用户使用场景映射

| 用户说法 | Agent 操作 |
|---------|-----------|
| "帮我把这个飞书文档导出为 Word" | `export_doc --doc-id=xxx --output=./xxx.docx` |
| "下载这个 Wiki 页面" | `download_wiki --wiki-url=xxx --output=./xxx.docx` |
| "下载飞书表格并转换为 CSV" | `export_doc --doc-id=shtcnxxx --format=xlsx` + 转换 |
| "把这个文件上传到飞书" | `upload_file --file=./xxx` |
| "发送文档到飞书群" | `send_file --chat-id=oc_xxx --file=./xxx` |
| "帮我把这份本地文件转成飞书文档" | `import_doc --file=./xxx.docx` |
| "通知群里今天盘前分析已发送" | `send_text --chat-id=oc_xxx --text="..."` |

---

## 🔑 核心概念

### Token 类型

- **tenant_access_token**: 应用级别凭证，自动获取和刷新
- **document_token**: 文档唯一标识（如 `doxcnxxx`, `shtcnxxx`）
- **file_key**: 普通文件标识
- **chat_id**: 会话/群组 ID（格式如 `oc_xxx`, `ou_xxx`）

### 从 URL 提取文档 Token

| URL 类型 | Token 位置 | 处理方式 |
|---------|-----------|----------|
| `https://xxx.feishu.cn/docx/AbCdEfGh` | `AbCdEfGh` | 直接使用 export_doc |
| `https://xxx.feishu.cn/sheets/ShtXxXx` | `ShtXxXx` | 直接使用 export_doc |
| `https://xxx.feishu.cn/wiki/AbCdEfGh` | `AbCdEfGh` | **使用 download_wiki**（自动识别类型） |

**注意**: Wiki 页面可能是云文档(docx/sheet/slide)或附件(file)，`download_wiki` 会自动处理。

### 云文档 vs 普通文件

| | 云文档 | 普通文件 |
|--|-------|---------|
| 示例 | 飞书文档、表格、幻灯片 | 附件、图片、PDF |
| API | `drive/v1/export_tasks` | `im/v1/files` |
| 流程 | 创建任务 → 轮询 → 下载 | 直接下载 |

---

## 🛠️ API 参考

### DocumentClient

```python
# 导出并下载（一键操作）
export_and_download(doc_id, save_path, format="docx", doc_type="docx")

# 分步操作
export_document(doc_id, format, doc_type) -> file_token
download_exported_file(file_token, save_path)

# 导入
doc_client.import_document(file_path, file_name=None) -> doc_token
```

### FileClient

```python
download_file(file_key, save_path)
download_image(image_key, save_path)
upload_file(file_path, file_name=None) -> file_key
upload_image(image_path, image_type="message") -> image_key
```

### MessageClient

```python
send_text(chat_id, text, receive_id_type="chat_id")
send_file(chat_id, file_key, receive_id_type="chat_id")
send_image(chat_id, image_key, receive_id_type="chat_id")
reply_text(message_id, text)
upload_and_send_file(chat_id, file_path, file_client)
```

---

## ❓ 常见问题

| 问题 | 解决方案 |
|-----|---------|
| 获取 token 失败 | 检查 openclaw.json 中 appId/appSecret，或确认应用已发布 |
| 导出超时 | 大文档需增加轮询时间，或减少并发 |
| 无权限访问文档 | 将应用添加为文档协作者，或开启分享链接 |
| 获取 chat_id | 从 webhook 事件获取，或在群聊 @机器人 |
| 找不到 openclaw.json | 提示用户配置飞书通道，或手动传入凭证 |

### WikiClient

```python
from scripts.wiki_client import WikiClient, extract_wiki_token_from_url

wiki_client = WikiClient(token_manager)

# 从 URL 提取 token
token = extract_wiki_token_from_url("https://xxx.feishu.cn/wiki/AbCdEfGh")

# 统一下载 Wiki 页面（自动识别类型）
# - 云文档(docx/sheet/slide) -> 导出为指定格式
# - 附件(file) -> 直接下载
saved_path, file_type = wiki_client.download_wiki_page(
    wiki_token, 
    "./output.docx", 
    export_format="docx"
)
```

---

## 📚 参考链接

- [飞书开放平台](https://open.feishu.cn/document/home/index)
- [云文档导出 API](https://open.feishu.cn/document/server-docs/docs/drive-v1/export_task/create)
- [云文档导入 API](https://open.feishu.cn/document/server-docs/docs/drive-v1/import_task/create)
- [文件 API](https://open.feishu.cn/document/server-docs/docs/im-v1/file/create)
