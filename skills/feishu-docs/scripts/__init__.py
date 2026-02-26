"""飞书文档操作脚本包

提供飞书 API 的便捷封装：
- auth: Token 管理
- document: 云文档导出/导入
- file: 文件下载/上传
- message: 消息发送

快速开始:
    from scripts import TokenManager, DocumentClient, FileClient, MessageClient

    # 初始化
    token_manager = TokenManager("cli_xxx", "xxx")
    doc_client = DocumentClient(token_manager)
    file_client = FileClient(token_manager)
    msg_client = MessageClient(token_manager)

    # 导出文档
    doc_client.export_and_download("doccnxxx", "./output.docx")

    # 发送消息
    msg_client.send_text("oc_xxx", "Hello!")
"""

from .auth import TokenManager, get_tenant_access_token
from .document import DocumentClient
from .file import FileClient
from .message import MessageClient
from .wiki_client import WikiClient, extract_wiki_token_from_url

__all__ = [
    "TokenManager",
    "get_tenant_access_token",
    "DocumentClient",
    "FileClient",
    "MessageClient",
    "WikiClient",
    "extract_wiki_token_from_url",
]
