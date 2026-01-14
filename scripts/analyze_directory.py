#!/usr/bin/env python3
"""
分析目录文件现状,推荐最适合的整理策略
"""

import os
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime


def analyze_file_types(directory):
    """
    分析文件类型分布
    
    Args:
        directory: 目录路径
        
    Returns:
        dict: 文件类型统计信息
    """
    type_stats = Counter()
    file_count = 0
    
    for root, dirs, files in os.walk(directory):
        for filename in files:
            file_count += 1
            ext = Path(filename).suffix.lower()
            
            # 分类文件类型
            if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg', '.ico']:
                type_stats['Images'] += 1
            elif ext in ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx']:
                type_stats['Documents'] += 1
            elif ext in ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a']:
                type_stats['Audio'] += 1
            elif ext in ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm']:
                type_stats['Videos'] += 1
            elif ext in ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.css', '.html', '.json', '.xml', '.yaml', '.yml']:
                type_stats['Code'] += 1
            elif ext in ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2']:
                type_stats['Archives'] += 1
            elif ext in ['.exe', '.msi', '.app', '.dmg', '.deb', '.rpm', '.sh', '.bat']:
                type_stats['Executables'] += 1
            else:
                type_stats['Other'] += 1
    
    return {
        'total_files': file_count,
        'type_distribution': dict(type_stats)
    }


def analyze_date_range(directory):
    """
    分析文件日期范围
    
    Args:
        directory: 目录路径
        
    Returns:
        dict: 日期统计信息
    """
    dates = []
    
    for root, dirs, files in os.walk(directory):
        for filename in files:
            filepath = os.path.join(root, filename)
            try:
                timestamp = os.path.getmtime(filepath)
                dates.append(datetime.fromtimestamp(timestamp))
            except (OSError, IOError):
                continue
    
    if not dates:
        return {'earliest': None, 'latest': None, 'span_days': 0}
    
    dates.sort()
    span_days = (dates[-1] - dates[0]).days
    
    return {
        'earliest': dates[0].strftime('%Y-%m-%d'),
        'latest': dates[-1].strftime('%Y-%m-%d'),
        'span_days': span_days
    }


def detect_directory_type(directory, file_stats, date_stats):
    """
    检测目录类型
    
    Args:
        directory: 目录路径
        file_stats: 文件统计信息
        date_stats: 日期统计信息
        
    Returns:
        str: 目录类型
    """
    total_files = file_stats['total_files']
    type_dist = file_stats['type_distribution']
    
    # 判断是否为照片文件夹
    if total_files > 0:
        image_ratio = type_dist.get('Images', 0) / total_files
        if image_ratio > 0.6:
            return 'photo_folder'
    
    # 判断是否为代码目录
    if total_files > 0:
        code_ratio = type_dist.get('Code', 0) / total_files
        if code_ratio > 0.5:
            return 'code_repository'
    
    # 判断是否为下载文件夹(多种类型混杂)
    if total_files > 10:
        type_count = sum(1 for count in type_dist.values() if count > 0)
        if type_count >= 4:
            return 'downloads_folder'
    
    # 判断是否为文档库
    if total_files > 0:
        doc_ratio = type_dist.get('Documents', 0) / total_files
        if doc_ratio > 0.5:
            return 'document_library'
    
    # 判断是否为备份文件夹(时间跨度大)
    if date_stats['span_days'] > 365:
        return 'backup_folder'
    
    return 'mixed_folder'


def recommend_strategy(directory):
    """
    推荐最适合的整理策略
    
    Args:
        directory: 目录路径
        
    Returns:
        dict: 推荐策略和分析结果
    """
    # 分析文件
    file_stats = analyze_file_types(directory)
    date_stats = analyze_date_range(directory)
    dir_type = detect_directory_type(directory, file_stats, date_stats)
    
    # 根据目录类型推荐策略
    recommendations = []
    
    if dir_type == 'photo_folder':
        recommendations.append({
            'strategy': '按日期分类',
            'priority': 'high',
            'reason': '检测到大量图片文件,按日期分类便于时间追溯和查找照片'
        })
        recommendations.append({
            'strategy': '按项目/主题分类',
            'priority': 'medium',
            'reason': '如果照片有明确的项目或主题,可以按主题组织'
        })
    
    elif dir_type == 'code_repository':
        recommendations.append({
            'strategy': '按项目/主题分类',
            'priority': 'high',
            'reason': '检测到大量代码文件,按项目/模块分类便于开发管理'
        })
    
    elif dir_type == 'downloads_folder':
        recommendations.append({
            'strategy': '按文件类型分类',
            'priority': 'high',
            'reason': '检测到多种文件类型混杂,按类型分类便于快速查找'
        })
    
    elif dir_type == 'document_library':
        recommendations.append({
            'strategy': '按文件类型分类',
            'priority': 'high',
            'reason': '检测到大量文档文件,按类型分类便于管理'
        })
        recommendations.append({
            'strategy': '按项目/主题分类',
            'priority': 'medium',
            'reason': '如果文档属于不同项目,可以按主题组织'
        })
    
    elif dir_type == 'backup_folder':
        recommendations.append({
            'strategy': '按日期分类',
            'priority': 'high',
            'reason': '检测到时间跨度较大的文件,按日期分类便于归档和追溯'
        })
    
    else:  # mixed_folder
        recommendations.append({
            'strategy': '按文件类型分类',
            'priority': 'high',
            'reason': '文件类型多样,按类型分类是最简单直观的方式'
        })
        recommendations.append({
            'strategy': '按项目/主题分类',
            'priority': 'medium',
            'reason': '如果文件有明确的语义关联,可以按主题组织'
        })
        recommendations.append({
            'strategy': '混合分类',
            'priority': 'low',
            'reason': '如果需要多维度检索,可以使用混合策略'
        })
    
    return {
        'directory': directory,
        'directory_type': dir_type,
        'file_stats': file_stats,
        'date_stats': date_stats,
        'recommendations': recommendations
    }


if __name__ == "__main__":
    if len(__import__('sys').argv) < 2:
        print("Usage: python analyze_directory.py <directory>")
        __import__('sys').exit(1)
    
    directory = __import__('sys').argv[1]
    if not os.path.isdir(directory):
        print(f"Error: {directory} is not a valid directory")
        __import__('sys').exit(1)
    
    result = recommend_strategy(directory)
    
    print(f"\n📊 目录分析结果: {directory}")
    print(f"\n📁 目录类型: {result['directory_type']}")
    print(f"\n📄 文件统计:")
    print(f"  总文件数: {result['file_stats']['total_files']}")
    print(f"  文件类型分布:")
    for file_type, count in result['file_stats']['type_distribution'].items():
        if count > 0:
            print(f"    {file_type}: {count}")
    
    print(f"\n📅 日期范围:")
    print(f"  最早: {result['date_stats']['earliest']}")
    print(f"  最晚: {result['date_stats']['latest']}")
    print(f"  跨度: {result['date_stats']['span_days']} 天")
    
    print(f"\n💡 推荐整理策略:")
    for i, rec in enumerate(result['recommendations'], 1):
        priority_icon = {'high': '🔥', 'medium': '⭐', 'low': '💡'}
        print(f"  {i}. {rec['strategy']} {priority_icon.get(rec['priority'], '')}")
        print(f"     优先级: {rec['priority']}")
        print(f"     理由: {rec['reason']}")
        print()