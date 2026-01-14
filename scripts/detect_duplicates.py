#!/usr/bin/env python3
"""
检测重复文件并生成重命名建议
"""

import os
import sys
import hashlib
from collections import defaultdict
from pathlib import Path


def get_file_hash(filepath):
    """
    计算文件的MD5哈希值
    
    Args:
        filepath: 文件路径
        
    Returns:
        str: 文件的MD5哈希值
    """
    hash_md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def find_duplicates(directory):
    """
    查找目录中的重复文件
    
    Args:
        directory: 要搜索的目录路径
        
    Returns:
        dict: 哈希值到文件路径列表的映射
    """
    hash_map = defaultdict(list)
    
    for root, dirs, files in os.walk(directory):
        for filename in files:
            filepath = os.path.join(root, filename)
            try:
                file_hash = get_file_hash(filepath)
                hash_map[file_hash].append(filepath)
            except (IOError, OSError):
                continue
    
    # 只返回有重复的文件
    duplicates = {h: files for h, files in hash_map.items() if len(files) > 1}
    return duplicates


def generate_rename_suggestions(duplicates):
    """
    为重复文件生成重命名建议
    
    Args:
        duplicates: 重复文件字典
        
    Returns:
        list: 重命名建议列表
    """
    suggestions = []
    
    for file_hash, filepaths in duplicates.items():
        for i, filepath in enumerate(filepaths):
            if i == 0:
                # 第一个文件保持原名
                continue
            
            # 后续文件添加序号后缀
            path = Path(filepath)
            stem = path.stem
            suffix = path.suffix
            new_name = f"{stem}_{i}{suffix}"
            new_path = path.parent / new_name
            
            suggestions.append({
                'original': filepath,
                'suggested': str(new_path)
            })
    
    return suggestions


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python detect_duplicates.py <directory>")
        sys.exit(1)
    
    directory = sys.argv[1]
    if not os.path.isdir(directory):
        print(f"Error: {directory} is not a valid directory")
        sys.exit(1)
    
    duplicates = find_duplicates(directory)
    
    if duplicates:
        print(f"Found {len(duplicates)} groups of duplicate files:")
        for file_hash, filepaths in duplicates.items():
            print(f"\nHash: {file_hash[:8]}...")
            for filepath in filepaths:
                print(f"  {filepath}")
        
        suggestions = generate_rename_suggestions(duplicates)
        print(f"\nGenerated {len(suggestions)} rename suggestions")
    else:
        print("No duplicate files found")
