"""Wiki 文件下载工具 - 统一处理各种 Wiki 节点类型"""

import requests
import os
from typing import Optional, Tuple
from scripts.auth import TokenManager


class WikiClient:
    """Wiki 客户端 - 处理 Wiki 页面的下载和导出"""
    
    def __init__(self, token_manager: TokenManager):
        self.token_manager = token_manager
        self.base_url = "https://open.feishu.cn/open-apis"
    
    def _get_headers(self) -> dict:
        """获取请求头"""
        return {
            "Authorization": f"Bearer {self.token_manager.get_token()}",
            "Content-Type": "application/json"
        }
    
    def get_wiki_node_info(self, wiki_token: str) -> Optional[dict]:
        """
        获取 Wiki 节点信息
        
        Args:
            wiki_token: Wiki 页面 token (从 URL 提取)
            
        Returns:
            节点信息字典，包含 obj_token, obj_type 等
        """
        url = f"{self.base_url}/wiki/v2/spaces/get_node"
        params = {"token": wiki_token}
        
        response = requests.get(
            url, 
            params=params, 
            headers=self._get_headers(),
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        if result.get("code") == 0:
            return result["data"]["node"]
        return None
    
    def download_wiki_file(self, file_token: str, save_path: str) -> str:
        """
        下载 Wiki 附件 (obj_type=file)
        
        Args:
            file_token: 文件 token (obj_token)
            save_path: 本地保存路径
            
        Returns:
            保存的文件路径
        """
        url = f"{self.base_url}/drive/v1/files/{file_token}/download"
        headers = {"Authorization": f"Bearer {self.token_manager.get_token()}"}
        
        response = requests.get(url, headers=headers, stream=True, timeout=60)
        response.raise_for_status()
        
        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
        
        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        
        return save_path
    
    def download_wiki_page(self, wiki_token: str, save_path: str, 
                          export_format: str = "docx") -> Tuple[str, str]:
        """
        统一下载 Wiki 页面 - 自动识别类型并处理
        
        Args:
            wiki_token: Wiki 页面 token
            save_path: 本地保存路径
            export_format: 导出格式 (docx/xlsx/pptx/pdf)，仅对云文档有效
            
        Returns:
            (文件路径, 文件类型)
            文件类型: "file" | "docx" | "sheet" | "slide"
        """
        print(f"Getting wiki node info for {wiki_token}...")
        
        node_info = self.get_wiki_node_info(wiki_token)
        if not node_info:
            raise Exception(f"Failed to get wiki node info: {wiki_token}")
        
        obj_token = node_info["obj_token"]
        obj_type = node_info["obj_type"]
        
        print(f"Node type: {obj_type}, obj_token: {obj_token}")
        
        # 根据类型选择下载方式
        if obj_type == "file":
            # 普通附件 - 直接下载
            print(f"Downloading file attachment...")
            self.download_wiki_file(obj_token, save_path)
            return save_path, "file"
            
        elif obj_type in ["docx", "sheet", "slide"]:
            # 云文档 - 需要导出
            from scripts.document import DocumentClient
            
            doc_client = DocumentClient(self.token_manager)
            
            # 确定导出格式
            format_map = {
                "docx": "docx",
                "sheet": "xlsx",
                "slide": "pptx"
            }
            default_format = format_map.get(obj_type, "docx")
            export_fmt = export_format if export_format else default_format
            
            print(f"Exporting {obj_type} as {export_fmt}...")
            doc_client.export_and_download(
                obj_token, 
                save_path, 
                export_format=export_fmt,
                doc_type=obj_type
            )
            return save_path, obj_type
            
        else:
            raise Exception(f"Unsupported wiki node type: {obj_type}")


def extract_wiki_token_from_url(url: str) -> Optional[str]:
    """
    从 Wiki URL 提取 token
    
    Args:
        url: Wiki 页面 URL
        
    Returns:
        Wiki token 或 None
    """
    # 处理各种 URL 格式
    # https://xxx.feishu.cn/wiki/AbCdEfGh
    # https://xxx.feishu.cn/wiki/AbCdEfGh?from=xxx
    
    if "/wiki/" not in url:
        return None
    
    parts = url.split("/wiki/")
    if len(parts) < 2:
        return None
    
    token_part = parts[1]
    # 去掉 query string
    token = token_part.split("?")[0]
    return token if token else None


# CLI 入口
if __name__ == '__main__':
    import sys
    import json
    
    if len(sys.argv) < 3:
        print("Usage: python wiki_client.py <wiki_url_or_token> <output_path>")
        print("Example: python wiki_client.py https://xxx.feishu.cn/wiki/AbCdEfGh ./output.docx")
        sys.exit(1)
    
    input_val = sys.argv[1]
    output_path = sys.argv[2]
    
    # 判断是 URL 还是 token
    if input_val.startswith("http"):
        wiki_token = extract_wiki_token_from_url(input_val)
        if not wiki_token:
            print("Error: Invalid wiki URL")
            sys.exit(1)
    else:
        wiki_token = input_val
    
    # 读取配置
    config_path = os.path.expanduser("~/.openclaw/openclaw.json")
    if not os.path.exists(config_path):
        print("Error: Config not found at ~/.openclaw/openclaw.json")
        sys.exit(1)
    
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)
        app_id = config["channels"]["feishu"]["accounts"]["main"]["appId"]
        app_secret = config["channels"]["feishu"]["accounts"]["main"]["appSecret"]
    
    # 执行下载
    tm = TokenManager(app_id, app_secret)
    wiki_client = WikiClient(tm)
    
    try:
        saved_path, file_type = wiki_client.download_wiki_page(wiki_token, output_path)
        print(f"Success: {saved_path} (type: {file_type})")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
