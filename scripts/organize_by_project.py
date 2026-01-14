#!/usr/bin/env python3
"""
按项目/主题分类整理文件(基于文件名模式匹配)
"""

import os
import shutil
import re
from pathlib import Path


def detect_project_from_filename(filename):
    """
    从文件名中检测项目/主题
    
    Args:
        filename: 文件名
        
    Returns:
        str: 项目名称或 'Uncategorized'
    """
    # 常见项目模式
    patterns = {
        'Photos': r'photo|image|pic|img|screenshot|snap',
        'Documents': r'document|doc|report|paper|note|memo',
        'Work': r'work|project|task|job|office|meeting',
        'Personal': r'personal|home|family|private',
        'Downloads': r'download|temp|backup',
        'Music': r'music|song|audio|sound|track',
        'Videos': r'video|movie|film|clip|recording',
        'Code': r'code|script|program|app|software',
        'Finance': r'invoice|receipt|bill|payment|finance|money',
    }
    
    filename_lower = filename.lower()
    
    for project, pattern in patterns.items():
        if re.search(pattern, filename_lower):
            return project
    
    return 'Uncategorized'


def organize_by_project(source_dir, target_dir, custom_rules=None, dry_run=False):
    """
    按项目/主题整理文件
    
    Args:
        source_dir: 源目录
        target_dir: 目标目录
        custom_rules: 自定义分类规则字典 {pattern: category}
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
            # 使用自定义规则或默认规则
            if custom_rules:
                project = 'Uncategorized'
                for pattern, category in custom_rules.items():
                    if re.search(pattern, item.lower()):
                        project = category
                        break
            else:
                project = detect_project_from_filename(item)
            
            category_dir = os.path.join(target_dir, project)
            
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
    if len(sys.argv) < 3:
        print("Usage: python organize_by_project.py <source_dir> <target_dir> [--dry-run]")
        sys.exit(1)
    
    source_dir = sys.argv[1]
    target_dir = sys.argv[2]
    dry_run = '--dry-run' in sys.argv
    
    if not os.path.isdir(source_dir):
        print(f"Error: {source_dir} is not a valid directory")
        sys.exit(1)
    
    stats = organize_by_project(source_dir, target_dir, dry_run=dry_run)
    
    print(f"\nOrganization complete {'(dry run)' if dry_run else ''}")
    print(f"Moved: {stats['moved']}")
    print(f"Errors: {stats['errors']}")