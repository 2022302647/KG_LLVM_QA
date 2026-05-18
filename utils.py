# -*- coding: utf-8 -*-
"""项目共享工具函数"""

import io
import sys


def setup_utf8_encoding():
    """设置标准输出/错误流为UTF-8编码, 解决Windows中文显示问题"""
    if hasattr(sys.stdout, 'buffer') and sys.stdout.encoding != 'utf-8':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    if hasattr(sys.stderr, 'buffer') and sys.stderr.encoding != 'utf-8':
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
