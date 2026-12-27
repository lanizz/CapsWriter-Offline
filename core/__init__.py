# coding: utf-8

import os
import sys

# SCM 会提供非空但使用系统代码页的输出流。识别服务和子进程都没有
# 交互式控制台，Rich 输出进度符号时不能因 GBK 编码失败而中断识别。
if os.getenv('CAPSWRITER_SERVICE'):
    sys.stdout = open(os.devnull, 'w', encoding='utf-8')
    sys.stderr = open(os.devnull, 'w', encoding='utf-8')

from .logger import get_logger, setup_logger

import colorama
colorama.init()
