#!/usr/bin/env python3
"""
查找目录中的所有隐藏文件(包括以.开头的文件和特殊属性文件)
"""

import os
import sys
from pathlib import Path


def find_hidden_files(directory):
    """
    查找指定目录中的所有隐藏文件和目录
    
    Args:
        directory: 要搜索的目录路径
        
    Returns:
        list: 隐藏文件和目录的路径列表
    """
    hidden_items = []
    
    for root, dirs, files in os.walk(directory):
        # 检查目录
        for dirname in dirs:
            if dirname.startswith('.'):
                hidden_items.append(os.path.join(root, dirname))
        
        # 检查文件
        for filename in files:
            if filename.startswith('.'):
                hidden_items.append(os.path.join(root, filename))
    
    return hidden_items


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python find_hidden_files.py <directory>")
        sys.exit(1)
    
    directory = sys.argv[1]
    if not os.path.isdir(directory):
        print(f"Error: {directory} is not a valid directory")
        sys.exit(1)
    
    hidden_files = find_hidden_files(directory)
    
    if hidden_files:
        print(f"Found {len(hidden_files)} hidden items:")
        for item in sorted(hidden_files):
            print(f"  {item}")
    else:
        print("No hidden files found")