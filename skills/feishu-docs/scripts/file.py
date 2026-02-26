"""飞书普通文件操作 - 下载和上传"""
import os
import requests
from typing import Optional
from .auth import TokenManager


class FileClient:
    """飞书文件客户端（处理普通文件和图片）"""

    def __init__(self, token_manager: TokenManager):
        self.token_manager = token_manager

    def _get_auth_header(self) -> dict:
        """获取仅包含认证的请求头"""
        return {"Authorization": f"Bearer {self.token_manager.get_token()}"}

    def download_file(self, file_key: str, save_path: str) -> str:
        """
        下载普通文件（用户上传的附件）

        Args:
            file_key: 飞书文件 key
            save_path: 本地保存路径

        Returns:
            保存的文件路径
        """
        url = f"https://open.feishu.cn/open-apis/im/v1/files/{file_key}"
        headers = self._get_auth_header()

        response = requests.get(url, headers=headers, stream=True, timeout=60)
        response.raise_for_status()

        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)

        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return save_path

    def download_image(self, image_key: str, save_path: str) -> str:
        """
        下载图片

        Args:
            image_key: 飞书图片 key
            save_path: 本地保存路径

        Returns:
            保存的文件路径
        """
        url = f"https://open.feishu.cn/open-apis/im/v1/images/{image_key}"
        headers = self._get_auth_header()

        response = requests.get(url, headers=headers, stream=True, timeout=60)
        response.raise_for_status()

        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)

        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return save_path

    def upload_file(self, file_path: str, file_name: str = None) -> str:
        """
        上传文件到飞书

        Args:
            file_path: 本地文件路径
            file_name: 文件名（可选）

        Returns:
            file_key
        """
        if not file_name:
            file_name = os.path.basename(file_path)

        url = "https://open.feishu.cn/open-apis/im/v1/files"
        headers = self._get_auth_header()

        with open(file_path, 'rb') as f:
            files = {
                'file_type': (None, 'stream'),
                'file_name': (None, file_name),
                'file': (file_name, f, 'application/octet-stream')
            }

            response = requests.post(url, headers=headers, files=files, timeout=60)

        result = response.json()

        if result.get("code") == 0:
            return result["data"]["file_key"]
        raise Exception(f"上传失败: {result}")

    def upload_image(self, image_path: str, image_type: str = "message") -> str:
        """
        上传图片到飞书

        Args:
            image_path: 本地图片路径
            image_type: 图片类型 - message, avatar

        Returns:
            image_key
        """
        url = "https://open.feishu.cn/open-apis/im/v1/images"
        headers = self._get_auth_header()

        file_name = os.path.basename(image_path)

        with open(image_path, 'rb') as f:
            files = {
                'image_type': (None, image_type),
                'image': (file_name, f, 'image/*')
            }

            response = requests.post(url, headers=headers, files=files, timeout=60)

        result = response.json()

        if result.get("code") == 0:
            return result["data"]["image_key"]
        raise Exception(f"上传图片失败: {result}")
