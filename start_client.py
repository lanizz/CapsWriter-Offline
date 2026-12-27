# coding: utf-8
import os
import sys
from core.client import CapsWriterClient

if __name__ == "__main__":
    # 直接实例化并启动门面类即可
    # 环境初始化职责已下放至 CapsWriterClient
    if len(sys.argv) == 1 and getattr(sys, 'frozen', False) and os.path.exists(
        os.path.join(os.path.dirname(sys.executable), 'installed.flag')
    ):
        import win32api
        import win32event
        import winerror
        # 每个用户会话只启动一个热键监听器，仍允许拖放文件转录。
        client_mutex = win32event.CreateMutex(None, False, r'Local\CapsWriterOfflineClient')
        if win32api.GetLastError() == winerror.ERROR_ALREADY_EXISTS:
            sys.exit(0)
    CapsWriterClient().start()