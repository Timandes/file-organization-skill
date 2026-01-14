#!/usr/bin/env python3
"""
安全移动文件,检查目标是否存在,避免覆盖
"""

import os
import shutil
import sys


def safe_move(source, destination):
    """
    安全移动文件或目录
    
    Args:
        source: 源文件或目录路径
        destination: 目标路径
        
    Returns:
        tuple: (success: bool, actual_destination: str, message: str)
    """
    if not os.path.exists(source):
        return (False, source, f"Source does not exist: {source}")
    
    # 检查目标是否存在
    if os.path.exists(destination):
        # 添加序号后缀
        base = destination
        counter = 1
        
        while os.path.exists(destination):
            if os.path.isdir(source):
                destination = f"{base}_{counter}"
            else:
                path = os.path.splitext(base)
                destination = f"{path[0]}_{counter}{path[1]}"
            counter += 1
    
    try:
        shutil.move(source, destination)
        return (True, destination, f"Successfully moved to: {destination}")
    except Exception as e:
        return (False, destination, f"Error moving file: {str(e)}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python safe_move.py <source> <destination>")
        sys.exit(1)
    
    source = sys.argv[1]
    destination = sys.argv[2]
    
    success, actual_dest, message = safe_move(source, destination)
    
    if success:
        print(f"✓ {message}")
    else:
        print(f"✗ {message}")
        sys.exit(1)