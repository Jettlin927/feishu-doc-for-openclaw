"""飞书认证相关功能 - Token 获取和管理"""
import time
import requests
from typing import Optional


class TokenManager:
    """管理 tenant_access_token 的获取和刷新"""

    def __init__(self, app_id: str, app_secret: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self._token: Optional[str] = None
        self._expire_time: float = 0

    def get_token(self) -> str:
        """获取有效的 tenant_access_token（自动刷新）"""
        if self._token and time.time() < self._expire_time:
            return self._token

        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        headers = {"Content-Type": "application/json"}
        data = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }

        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        result = response.json()

        if result.get("code") != 0:
            raise Exception(f"获取 token 失败: {result}")

        self._token = result["tenant_access_token"]
        # 提前 5 分钟刷新
        self._expire_time = time.time() + result["expire"] - 300

        return self._token

    def clear(self):
        """清除 token，强制下次重新获取"""
        self._token = None
        self._expire_time = 0


def get_tenant_access_token(app_id: str, app_secret: str) -> str:
    """
    一次性获取 tenant_access_token

    Args:
        app_id: 飞书应用 ID
        app_secret: 飞书应用 Secret

    Returns:
        tenant_access_token 字符串
    """
    manager = TokenManager(app_id, app_secret)
    return manager.get_token()
