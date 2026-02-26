#!/usr/bin/env python3
"""飞书文档操作 CLI

Usage:
    python -m scripts export_doc --doc-id=doxcnxxx --output=./报告.docx
    python -m scripts import_doc --file=./数据.csv
    python -m scripts download_file --file-key=fileV2xxx --output=./附件.pdf
    python -m scripts upload_file --file=./报告.docx
    python -m scripts send_text --chat-id=oc_xxx --text="Hello"
    python -m scripts send_file --chat-id=oc_xxx --file=./报告.docx
"""

import argparse
import json
import os
import sys

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scripts import TokenManager, DocumentClient, FileClient, MessageClient


def get_credentials_from_config():
    """从 openclaw.json 读取飞书凭证"""
    config_paths = [
        os.path.expanduser("~/.openclaw/openclaw.json"),
        os.path.expanduser("~/.openclaw.json"),
    ]
    
    for path in config_paths:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                feishu_config = config.get("channels", {}).get("feishu", {})
                accounts = feishu_config.get("accounts", {})
                
                # 优先用 main 账号
                if "main" in accounts:
                    return accounts["main"].get("appId"), accounts["main"].get("appSecret")
                # 用第一个可用账号
                elif accounts:
                    first = list(accounts.values())[0]
                    return first.get("appId"), first.get("appSecret")
    
    return None, None


def init_clients(app_id=None, app_secret=None):
    """初始化客户端"""
    if not app_id or not app_secret:
        app_id, app_secret = get_credentials_from_config()
    
    if not app_id or not app_secret:
        print("错误：未找到飞书凭证。请配置 ~/.openclaw/openclaw.json 或传入 --app-id 和 --app-secret")
        sys.exit(1)
    
    token_manager = TokenManager(app_id, app_secret)
    from scripts.wiki_client import WikiClient
    return {
        'doc': DocumentClient(token_manager),
        'file': FileClient(token_manager),
        'msg': MessageClient(token_manager),
        'wiki': WikiClient(token_manager)
    }


def cmd_export_doc(args):
    """导出云文档"""
    clients = init_clients(args.app_id, args.app_secret)
    
    # 自动识别文档类型
    doc_type = args.type
    if not doc_type:
        if args.doc_id.startswith('sht') or args.format in ['xlsx', 'csv']:
            doc_type = 'sheet'
        elif args.doc_id.startswith('sld'):
            doc_type = 'slide'
        else:
            doc_type = 'docx'
    
    print(f"正在导出文档 {args.doc_id} 为 {args.format}...")
    clients['doc'].export_and_download(
        args.doc_id, 
        args.output, 
        export_format=args.format,
        doc_type=doc_type
    )
    print(f"导出成功: {args.output}")


def cmd_import_doc(args):
    """导入云文档"""
    clients = init_clients(args.app_id, args.app_secret)
    
    print(f"正在导入文件 {args.file}...")
    doc_token = clients['doc'].import_document(args.file, args.name)
    print(f"导入成功，文档 Token: {doc_token}")


def cmd_download_file(args):
    """下载普通文件"""
    clients = init_clients(args.app_id, args.app_secret)
    
    print(f"正在下载文件 {args.file_key}...")
    clients['file'].download_file(args.file_key, args.output)
    print(f"下载成功: {args.output}")


def cmd_upload_file(args):
    """上传文件"""
    clients = init_clients(args.app_id, args.app_secret)
    
    print(f"正在上传文件 {args.file}...")
    file_key = clients['file'].upload_file(args.file, args.name)
    print(f"上传成功，File Key: {file_key}")


def cmd_send_text(args):
    """发送文本消息"""
    clients = init_clients(args.app_id, args.app_secret)
    
    print(f"正在发送消息到 {args.chat_id}...")
    success = clients['msg'].send_text(args.chat_id, args.text, args.id_type)
    if success:
        print("发送成功")
    else:
        print("发送失败")


def cmd_send_file(args):
    """发送文件消息"""
    clients = init_clients(args.app_id, args.app_secret)
    
    print(f"正在发送文件到 {args.chat_id}...")
    success = clients['msg'].upload_and_send_file(
        args.chat_id, args.file, clients['file'], args.id_type
    )
    if success:
        print("发送成功")
    else:
        print("发送失败")


def cmd_download_wiki(args):
    """下载 Wiki 页面"""
    clients = init_clients(args.app_id, args.app_secret)
    
    from scripts.wiki_client import extract_wiki_token_from_url
    
    # 判断是 URL 还是 token
    if args.wiki_url.startswith("http"):
        wiki_token = extract_wiki_token_from_url(args.wiki_url)
        if not wiki_token:
            print("错误: 无效的 Wiki URL")
            return
    else:
        wiki_token = args.wiki_url
    
    print(f"正在下载 Wiki 页面: {wiki_token}...")
    try:
        saved_path, file_type = clients['wiki'].download_wiki_page(
            wiki_token, args.output, args.format
        )
        print(f"下载成功: {saved_path} (类型: {file_type})")
    except Exception as e:
        print(f"下载失败: {e}")


def main():
    parser = argparse.ArgumentParser(description='飞书文档操作工具')
    parser.add_argument('--app-id', help='飞书 App ID（可选，默认从 openclaw.json 读取）')
    parser.add_argument('--app-secret', help='飞书 App Secret（可选）')
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # export_doc
    p_export = subparsers.add_parser('export_doc', help='导出云文档')
    p_export.add_argument('--doc-id', required=True, help='文档 Token')
    p_export.add_argument('--output', required=True, help='输出路径')
    p_export.add_argument('--format', default='docx', choices=['docx', 'pdf', 'xlsx', 'csv'], help='导出格式')
    p_export.add_argument('--type', choices=['docx', 'sheet', 'slide'], help='文档类型（自动识别）')
    
    # import_doc
    p_import = subparsers.add_parser('import_doc', help='导入云文档')
    p_import.add_argument('--file', required=True, help='本地文件路径')
    p_import.add_argument('--name', help='文档名称（默认使用文件名）')
    
    # download_file
    p_download = subparsers.add_parser('download_file', help='下载普通文件')
    p_download.add_argument('--file-key', required=True, help='文件 Key')
    p_download.add_argument('--output', required=True, help='输出路径')
    
    # upload_file
    p_upload = subparsers.add_parser('upload_file', help='上传文件')
    p_upload.add_argument('--file', required=True, help='本地文件路径')
    p_upload.add_argument('--name', help='文件名（默认使用原文件名）')
    
    # send_text
    p_text = subparsers.add_parser('send_text', help='发送文本消息')
    p_text.add_argument('--chat-id', required=True, help='聊天 ID')
    p_text.add_argument('--text', required=True, help='消息内容')
    p_text.add_argument('--id-type', default='chat_id', choices=['chat_id', 'open_id', 'user_id', 'email'], help='ID 类型')
    
    # send_file
    p_send = subparsers.add_parser('send_file', help='发送文件')
    p_send.add_argument('--chat-id', required=True, help='聊天 ID')
    p_send.add_argument('--file', required=True, help='本地文件路径')
    p_send.add_argument('--id-type', default='chat_id', choices=['chat_id', 'open_id', 'user_id', 'email'], help='ID 类型')
    
    # download_wiki
    p_wiki = subparsers.add_parser('download_wiki', help='下载 Wiki 页面（支持云文档和附件）')
    p_wiki.add_argument('--wiki-url', required=True, help='Wiki URL 或 Token')
    p_wiki.add_argument('--output', required=True, help='输出路径')
    p_wiki.add_argument('--format', default='docx', choices=['docx', 'pdf', 'xlsx', 'pptx'], help='导出格式（仅云文档有效）')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # 执行对应命令
    commands = {
        'export_doc': cmd_export_doc,
        'import_doc': cmd_import_doc,
        'download_file': cmd_download_file,
        'upload_file': cmd_upload_file,
        'send_text': cmd_send_text,
        'send_file': cmd_send_file,
        'download_wiki': cmd_download_wiki,
    }
    
    commands[args.command](args)


if __name__ == '__main__':
    main()
