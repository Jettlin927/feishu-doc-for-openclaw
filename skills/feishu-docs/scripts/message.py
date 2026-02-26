"""飞书消息发送功能"""
import json
import requests
from typing import Optional
from .auth import TokenManager


class MessageClient:
    """飞书消息客户端"""

    def __init__(self, token_manager: TokenManager):
        self.token_manager = token_manager

    def _get_headers(self) -> dict:
        """获取请求头"""
        return {
            "Authorization": f"Bearer {self.token_manager.get_token()}",
            "Content-Type": "application/json"
        }

    def send_text(
        self,
        chat_id: str,
        text: str,
        receive_id_type: str = "chat_id"
    ) -> bool:
        """
        发送文本消息

        Args:
            chat_id: 聊天 ID 或用户 ID
            text: 消息内容
            receive_id_type: ID 类型 - chat_id, open_id, user_id, email

        Returns:
            是否发送成功
        """
        url = "https://open.feishu.cn/open-apis/im/v1/messages"
        headers = self._get_headers()
        params = {"receive_id_type": receive_id_type}

        data = {
            "receive_id": chat_id,
            "content": json.dumps({"text": text}),
            "msg_type": "text"
        }

        response = requests.post(
            url,
            headers=headers,
            params=params,
            json=data,
            timeout=30
        )
        response.raise_for_status()

        return response.json().get("code") == 0

    def send_file(
        self,
        chat_id: str,
        file_key: str,
        receive_id_type: str = "chat_id"
    ) -> bool:
        """
        发送文件消息

        Args:
            chat_id: 聊天 ID 或用户 ID
            file_key: 文件 key
            receive_id_type: ID 类型

        Returns:
            是否发送成功
        """
        url = "https://open.feishu.cn/open-apis/im/v1/messages"
        headers = self._get_headers()
        params = {"receive_id_type": receive_id_type}

        data = {
            "receive_id": chat_id,
            "content": json.dumps({"file_key": file_key}),
            "msg_type": "file"
        }

        response = requests.post(
            url,
            headers=headers,
            params=params,
            json=data,
            timeout=30
        )
        response.raise_for_status()

        return response.json().get("code") == 0

    def send_image(
        self,
        chat_id: str,
        image_key: str,
        receive_id_type: str = "chat_id"
    ) -> bool:
        """
        发送图片消息

        Args:
            chat_id: 聊天 ID 或用户 ID
            image_key: 图片 key
            receive_id_type: ID 类型

        Returns:
            是否发送成功
        """
        url = "https://open.feishu.cn/open-apis/im/v1/messages"
        headers = self._get_headers()
        params = {"receive_id_type": receive_id_type}

        data = {
            "receive_id": chat_id,
            "content": json.dumps({"image_key": image_key}),
            "msg_type": "image"
        }

        response = requests.post(
            url,
            headers=headers,
            params=params,
            json=data,
            timeout=30
        )
        response.raise_for_status()

        return response.json().get("code") == 0

    def reply_text(
        self,
        message_id: str,
        text: str
    ) -> bool:
        """
        回复文本消息

        Args:
            message_id: 要回复的消息 ID
            text: 回复内容

        Returns:
            是否发送成功
        """
        url = f"https://open.feishu.cn/open-apis/im/v1/messages/{message_id}/reply"
        headers = self._get_headers()

        data = {
            "content": json.dumps({"text": text}),
            "msg_type": "text"
        }

        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()

        return response.json().get("code") == 0

    def upload_and_send_file(
        self,
        chat_id: str,
        file_path: str,
        file_client,
        receive_id_type: str = "chat_id"
    ) -> bool:
        """
        上传并发送文件（一键操作）

        Args:
            chat_id: 聊天 ID
            file_path: 本地文件路径
            file_client: FileClient 实例
            receive_id_type: ID 类型

        Returns:
            是否发送成功
        """
        from .file import FileClient

        file_key = file_client.upload_file(file_path)
        return self.send_file(chat_id, file_key, receive_id_type)
