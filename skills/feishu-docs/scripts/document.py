"""飞书云文档操作 - 导出和导入"""
import time
import os
import requests
from typing import Optional
from .auth import TokenManager


class DocumentClient:
    """飞书云文档客户端"""

    def __init__(self, token_manager: TokenManager):
        self.token_manager = token_manager

    def _get_headers(self) -> dict:
        """获取请求头"""
        return {
            "Authorization": f"Bearer {self.token_manager.get_token()}",
            "Content-Type": "application/json"
        }

    def export_document(
        self,
        document_id: str,
        export_format: str = "docx",
        doc_type: str = "docx",
        timeout: int = 60
    ) -> str:
        """
        导出飞书云文档

        Args:
            document_id: 文档 token（如 doccnxxx 或 doxcnxxx）
            export_format: 导出格式 - docx, pdf, xlsx, csv
            doc_type: 文档类型 - docx, sheet, slide
            timeout: 最大等待时间（秒）

        Returns:
            导出文件的 file_token
        """
        # 1. 创建导出任务
        url = "https://open.feishu.cn/open-apis/drive/v1/export_tasks"

        data = {
            "file_extension": export_format,
            "token": document_id,
            "type": doc_type
        }

        response = requests.post(
            url,
            headers=self._get_headers(),
            json=data,
            timeout=30
        )
        response.raise_for_status()
        result = response.json()

        if result.get("code") != 0:
            raise Exception(f"创建导出任务失败: {result}")

        ticket = result["data"]["ticket"]

        # 2. 轮询查询导出结果
        start_time = time.time()
        while time.time() - start_time < timeout:
            time.sleep(2)

            query_url = f"https://open.feishu.cn/open-apis/drive/v1/export_tasks/{ticket}"
            response = requests.get(
                query_url,
                headers=self._get_headers(),
                timeout=30
            )
            query_result = response.json()

            if query_result.get("code") == 0:
                job_status = query_result["data"]["result"].get("job_status")
                if job_status == 0:  # 成功
                    return query_result["data"]["result"]["file_token"]
                elif job_status == 2:  # 失败
                    raise Exception(f"导出任务失败: {query_result}")
                # job_status 1 = 处理中，继续等待

        raise Exception("导出任务超时")

    def download_exported_file(self, file_token: str, save_path: str) -> str:
        """
        下载导出的文件

        Args:
            file_token: 导出任务返回的 file_token
            save_path: 本地保存路径

        Returns:
            保存的文件路径
        """
        url = f"https://open.feishu.cn/open-apis/drive/v1/export_tasks/file/{file_token}/download"
        headers = {"Authorization": f"Bearer {self.token_manager.get_token()}"}

        response = requests.get(url, headers=headers, stream=True, timeout=60)
        response.raise_for_status()

        os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)

        with open(save_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return save_path

    def import_document(self, file_path: str, file_name: str = None) -> str:
        """
        导入文件创建飞书云文档

        Args:
            file_path: 本地文件路径
            file_name: 文件名（可选，默认使用原文件名）

        Returns:
            新创建的文档 token
        """
        if not file_name:
            file_name = os.path.basename(file_path)

        # 确定文件类型
        ext = os.path.splitext(file_name)[1].lower()
        type_map = {
            ".docx": "docx",
            ".xlsx": "sheet",
            ".csv": "sheet",
            ".pptx": "slide"
        }
        doc_type = type_map.get(ext, "docx")

        url = "https://open.feishu.cn/open-apis/drive/v1/import_tasks"
        headers = {"Authorization": f"Bearer {self.token_manager.get_token()}"}

        with open(file_path, 'rb') as f:
            files = {
                'file': (file_name, f, 'application/octet-stream'),
                'file_extension': (None, ext.lstrip('.')),
                'file_name': (None, file_name),
                'type': (None, doc_type)
            }

            response = requests.post(url, headers=headers, files=files, timeout=60)

        result = response.json()

        if result.get("code") == 0:
            return result["data"]["token"]
        raise Exception(f"导入失败: {result}")

    def export_and_download(
        self,
        document_id: str,
        save_path: str,
        export_format: str = "docx",
        doc_type: str = "docx"
    ) -> str:
        """
        导出并下载文档（一键操作）

        Args:
            document_id: 文档 token
            save_path: 保存路径
            export_format: 导出格式
            doc_type: 文档类型

        Returns:
            保存的文件路径
        """
        file_token = self.export_document(document_id, export_format, doc_type)
        return self.download_exported_file(file_token, save_path)
