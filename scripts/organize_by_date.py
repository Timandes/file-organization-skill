#!/usr/bin/env python3
"""
按日期分类整理文件
"""

import os
import shutil
from pathlib import Path
from datetime import datetime


def get_file_date(filepath):
    """
    获取文件的修改日期
    
    Args:
        filepath: 文件路径
        
    Returns:
        datetime: 文件的修改日期
    """
    timestamp = os.path.getmtime(filepath)
    return datetime.fromtimestamp(timestamp)


def get_date_directory(date, level='year'):
    """
    根据日期生成目录名
    
    Args:
        date: datetime对象
        level: 日期级别 ('year', 'month', 'day')
        
    Returns:
        str: 目录名
    """
    if level == 'year':
        return str(date.year)
    elif level == 'month':
        return f"{date.year}-{date.month:02d}"
    elif level == 'day':
        return f"{date.year}-{date.month:02d}-{date.day:02d}"
    else:
        return str(date.year)


def organize_by_date(source_dir, target_dir, level='year', dry_run=False):
    """
    按日期整理文件
    
    Args:
        source_dir: 源目录
        target_dir: 目标目录
        level: 日期级别 ('year', 'month', 'day')
        dry_run: 是否只显示操作不实际执行
        
    Returns:
        dict: 操作统计信息
    """
    stats = {
        'moved': 0,
        'skipped': 0,
        'errors': 0,
        'operations': []
    }
    
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
    
    for item in os.listdir(source_dir):
        source_path = os.path.join(source_dir, item)
        
        # 跳过目标目录本身
        if source_path == target_dir:
            continue
        
        if os.path.isfile(source_path):
            file_date = get_file_date(source_path)
            date_dir = get_date_directory(file_date, level)
            category_dir = os.path.join(target_dir, date_dir)
            
            if not os.path.exists(category_dir):
                if not dry_run:
                    os.makedirs(category_dir)
                stats['operations'].append(f"Create directory: {category_dir}")
            
            dest_path = os.path.join(category_dir, item)
            
            # 检查目标是否存在
            if os.path.exists(dest_path):
                # 添加序号后缀
                base = os.path.splitext(item)
                counter = 1
                while os.path.exists(os.path.join(category_dir, f"{base[0]}_{counter}{base[1]}")):
                    counter += 1
                dest_path = os.path.join(category_dir, f"{base[0]}_{counter}{base[1]}")
            
            operation = f"Move: {source_path} -> {dest_path}"
            stats['operations'].append(operation)
            
            if not dry_run:
                try:
                    shutil.move(source_path, dest_path)
                    stats['moved'] += 1
                except Exception as e:
                    stats['errors'] += 1
                    stats['operations'].append(f"Error: {str(e)}")
            else:
                stats['moved'] += 1
    
    return stats


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python organize_by_date.py <source_dir> <target_dir> <level> [--dry-run]")
        print("level: year | month | day")
        sys.exit(1)
    
    source_dir = sys.argv[1]
    target_dir = sys.argv[2]
    level = sys.argv[3]
    dry_run = '--dry-run' in sys.argv
    
    if level not in ['year', 'month', 'day']:
        print("Error: level must be 'year', 'month', or 'day'")
        sys.exit(1)
    
    if not os.path.isdir(source_dir):
        print(f"Error: {source_dir} is not a valid directory")
        sys.exit(1)
    
    stats = organize_by_date(source_dir, target_dir, level, dry_run)
    
    print(f"\nOrganization complete {'(dry run)' if dry_run else ''}")
    print(f"Moved: {stats['moved']}")
    print(f"Errors: {stats['errors']}")