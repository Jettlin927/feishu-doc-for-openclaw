# 飞书 API 使用经验总结

## 发现的坑与解决方案

### 1. 编码问题 (Windows PowerShell)

**现象**: 命令行输出中文显示为乱码（����）

**原因**: Windows PowerShell 默认使用 GBK 编码，而 Python 输出 UTF-8

**解决**: 移除所有 emoji 和非 ASCII 字符，使用纯英文或简单中文

```python
# 避免
print(f"✅ 上传成功: {file_key}")

# 推荐
print(f"Upload success: {file_key}")
# 或
print(f"上传成功: {file_key}")
```

---

### 2. Wiki 页面 vs 云文档

**坑**: Wiki 链接和云文档链接是不同的系统！

| 类型 | URL 示例 | Token 位置 | 处理方式 |
|------|---------|-----------|----------|
| Wiki 页面 | `...feishu.cn/wiki/AbCdEfGh` | `AbCdEfGh` | 先调用 wiki API 获取 obj_token |
| 云文档 | `...feishu.cn/docx/AbCdEfGh` | `AbCdEfGh` | 直接使用 docx export API |

**Wiki 获取真实文档 Token**:
```python
url = 'https://open.feishu.cn/open-apis/wiki/v2/spaces/get_node'
params = {'token': 'WIKI_TOKEN'}
resp = requests.get(url, headers=headers)
obj_token = resp.json()['data']['node']['obj_token']
obj_type = resp.json()['data']['node']['obj_type']  # docx/sheet/slide/file
```

---

### 3. Wiki 节点类型处理

**坑**: Wiki 节点有不同的 obj_type，需要不同处理方式

| obj_type | 含义 | 处理方式 |
|----------|------|----------|
| `docx` | 飞书文档 | 使用 `export_doc` API |
| `sheet` | 飞书表格 | 使用 `export_doc` API (format=xlsx) |
| `slide` | 飞书幻灯片 | 使用 `export_doc` API (format=pptx) |
| `file` | 附件/PDF | 使用 `drive/v1/files/{token}/download` |

**注意**: file 类型不能使用 im/v1/files API，必须用 drive API！

---

### 4. 导出超时问题

**现象**: 大文档导出超过 60 秒，导致超时失败

**解决**: 增加 timeout 参数到 180 秒或更长

```python
# 修改 export_document 方法的 timeout 参数
def export_document(self, document_id, export_format="docx", 
                    doc_type="docx", timeout=180):  # 默认 3 分钟
    ...
```

---

### 5. 消息发送 ID 类型

**坑**: send_message API 对不同 ID 类型要求不同

| ID 类型 | 格式示例 | 用途 | 必填参数 |
|---------|---------|------|----------|
| `chat_id` | `oc_xxxxxxxx` | 群组 | `receive_id_type=chat_id` |
| `open_id` | `ou_xxxxxxxx` | 个人用户 | `receive_id_type=open_id` |
| `user_id` | `user_xxxxxx` | 企业内部用户 ID | `receive_id_type=user_id` |
| `email` | `xxx@company.com` | 邮箱 | `receive_id_type=email` |

**错误示例**: 用 `chat_id` 类型发送给个人 `ou_xxx`，会返回 400 错误

---

### 6. 导入云文档失败 (9499)

**现象**: 调用 import_doc API 返回 9499 Bad Request

**可能原因**:
1. 应用缺少 `drive:drive` 或 `docx:document:write` 权限
2. 需要指定 `parent_folder`（目标文件夹）
3. 文件格式不支持（Markdown 不能直接导入）

**解决**:
1. 检查飞书应用权限
2. 添加 parent_folder 参数
3. Markdown 先用 pandoc/python-docx 转成 docx

---

### 7. 文件下载 API 混淆

**坑**: 普通文件和 Wiki 文件使用不同的下载 API

| 文件类型 | API 端点 |
|---------|----------|
| IM 消息附件 | `im/v1/files/{file_key}` |
| 云空间文件 | `drive/v1/files/{file_token}/download` |
| Wiki 附件 | `drive/v1/files/{obj_token}/download` |

---

## 推荐的工作流程

### 下载 Wiki 文件完整流程

```python
1. 从 URL 提取 wiki_token
   URL: https://xxx.feishu.cn/wiki/AbCdEfGh
   token: AbCdEfGh

2. 调用 wiki API 获取真实信息
   GET /wiki/v2/spaces/get_node?token=AbCdEfGh
   
3. 根据 obj_type 选择处理方式:
   - docx/sheet/slide -> export_doc API
   - file -> drive/v1/files/{obj_token}/download

4. 执行下载/导出
```

---

## 权限清单

确保飞书应用有以下权限:

### 基础权限
- `drive:drive:readonly` - 读取云空间
- `im:file:readonly` - 读取 IM 文件
- `im:message:send_as_bot` - 以机器人身份发送消息

### 文档操作
- `drive:file:readonly` - 读取文件
- `drive:file:write` - 写入文件
- `docx:document:readonly` - 读取文档
- `docx:document:write` - 编辑文档

### Wiki 操作
- `wiki:wiki:readonly` - 读取 Wiki
- `wiki:node:readonly` - 读取 Wiki 节点

---

## 参考链接

- [飞书开放平台 - Wiki](https://open.feishu.cn/document/server-docs/docs/wiki-v2/wiki-overview)
- [飞书开放平台 - 云文档导出](https://open.feishu.cn/document/server-docs/docs/drive-v1/export_task/create)
- [飞书开放平台 - 文件下载](https://open.feishu.cn/document/server-docs/docs/drive-v1/file/download)

---

*记录时间: 2026-02-27*
*作者: OpenClaw Agent*
