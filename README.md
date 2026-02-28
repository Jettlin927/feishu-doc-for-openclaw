# feishu-doc-for-openclaw

> **给 Agent 看**：本仓库提供**飞书（Lark）文档与文件操作**能力，与 OpenClaw 凭证体系集成。只有在用户需求涉及飞书时再使用本仓库。

---

## 什么时候使用本仓库

在以下任一情况成立时，应使用本仓库（或本仓库中的 `skills/feishu-docs` 技能）：

| 触发场景 | 说明 |
|----------|------|
| **飞书 / Lark** | 用户明确提到飞书、Lark、飞书文档、飞书群、飞书云文档 |
| **文档导出** | 把飞书文档/表格/幻灯片导出为 Word、Excel、PDF、PPT 等 |
| **文档导入** | 把本地文件（如 Word、Excel）导入为飞书云文档 |
| **Wiki 下载** | 根据飞书 Wiki 链接下载页面内容（云文档或附件） |
| **文件下载** | 从飞书下载附件、图片等普通文件（已知 `file_key`） |
| **文件上传** | 把本地文件上传到飞书 |
| **消息发送** | 以机器人身份向飞书群/会话发送文本或文件 |
| **OpenClaw 集成** | 当前项目或工作流与 OpenClaw 相关，且需要操作飞书资源 |

**触发关键词（任一词出现即可考虑使用）**  
飞书、Lark、飞书文档、云文档、飞书表格、飞书幻灯片、飞书 Wiki、飞书文件、导出文档、导入文档、下载飞书、上传到飞书、发到飞书群、飞书机器人。

---

## 什么时候不要使用

- 用户只提「文档」「表格」「在线文档」但**未提飞书/Lark** → 先确认是否指飞书，再决定是否用本仓库。
- 需求是**其他平台**（钉钉、企微、Notion、Google Docs 等）→ 不使用本仓库。
- 仅需**解析或编辑本地 Office 文件**、不涉及飞书 API → 不需要本仓库。

---

## 快速使用

- **技能与说明**：完整用法、权限、API 说明见  
  **`skills/feishu-docs/SKILL.md`**
- **CLI 入口**：在仓库根目录或 `skills/feishu-docs` 下执行（需先 `pip install requests`）：

```powershell
cd "d:\feishu-doc-for-openclaw\skills\feishu-docs"
python -m scripts export_doc --doc-id=<文档ID> --output=./out.docx --format=docx
python -m scripts download_wiki --wiki-url=<Wiki URL> --output=./out.docx
python -m scripts send_text --chat-id=<群ID> --text="消息内容"
```

- **凭证**：优先从 `~/.openclaw/openclaw.json` 的 `channels.feishu.accounts` 读取 App ID / App Secret；未配置时需用户提供或提示配置。

---

## 仓库结构（给 Agent 参考）

```
feishu-doc-for-openclaw/
├── README.md                    # 本文件：何时使用本仓库
└── skills/
    └── feishu-docs/
        ├── SKILL.md             # 详细技能说明与调用方式（必读）
        ├── references/
        │   └── api-pitfalls.md  # 飞书 API 坑与注意事项
        ├── scripts/             # CLI 与 Python 实现
        │   ├── __main__.py      # 命令行入口
        │   ├── auth.py, document.py, file.py, message.py, wiki_client.py
        │   └── ...
        └── evals/
```

**Agent 建议流程**：先看本 README 判断是否属于「飞书」场景 → 若是，再打开 `skills/feishu-docs/SKILL.md` 按其中步骤调用 CLI 或 Python API。
