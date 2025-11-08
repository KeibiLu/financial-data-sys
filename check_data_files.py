#!/usr/bin/env python3
"""
检查数据文件路径和结构
"""

import os
import sys


def check_data_structure():
    """检查数据文件结构"""
    print("📁 检查数据文件结构...")
    print("=" * 50)
    
    base_dir = 'data/raw'
    
    if not os.path.exists(base_dir):
        print(f"❌ 数据目录不存在: {base_dir}")
        print("💡 请确保已经运行过数据采集程序")
        return False
    
    print(f"✅ 找到数据目录: {base_dir}")
    
    # 查找所有JSON文件
    json_files = []
    total_size = 0
    
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(root, file)
                json_files.append(file_path)
                total_size += os.path.getsize(file_path)
    
    if not json_files:
        print("❌ 没有找到任何JSON文件")
        print("💡 目录结构应该是: data/raw/YYYYMM/YYYYMMDD/YYYYMMDD-CODE-YYYYMM.json")
        return False
    
    print(f"✅ 找到 {len(json_files)} 个JSON文件")
    print(f"📊 总数据量: {total_size / 1024 / 1024:.2f} MB")
    
    # 显示目录结构
    print("\n📂 目录结构:")
    months = []
    for item in os.listdir(base_dir):
        item_path = os.path.join(base_dir, item)
        if os.path.isdir(item_path):
            months.append(item)
    
    months.sort()
    for month in months[:5]:  # 只显示前5个月
        month_path = os.path.join(base_dir, month)
        days = [d for d in os.listdir(month_path) if os.path.isdir(os.path.join(month_path, d))]
        print(f"  📁 {month}/")
        for day in days[:3]:  # 只显示前3天
            day_path = os.path.join(month_path, day)
            files = [f for f in os.listdir(day_path) if f.endswith('.json')]
            print(f"    📁 {day}/ → {len(files)} 个文件")
    
    if len(months) > 5:
        print(f"    ... 还有 {len(months) - 5} 个月份")
    
    # 显示一些样本文件
    print(f"\n📄 样本文件 (前5个):")
    for i, file_path in enumerate(json_files[:5]):
        file_name = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        print(f"  {i+1}. {file_name} ({file_size / 1024:.1f} KB)")
    
    return True


def find_sample_files_for_test():
    """为测试找到合适的样本文件"""
    print("\n🔍 查找测试用样本文件...")
    
    sample_files = []
    base_dir = 'data/raw'
    
    # 优先查找有数据的文件（基于文件大小）
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(root, file)
                file_size = os.path.getsize(file_path)
                
                # 文件大小大于1KB的认为是有数据的文件
                if file_size > 1024:
                    sample_files.append(file_path)
                    if len(sample_files) >= 3:
                        break
        if len(sample_files) >= 3:
            break
    
    # 如果找不到大文件，就用前3个文件
    if not sample_files:
        for root, dirs, files in os.walk(base_dir):
            for file in files:
                if file.endswith('.json'):
                    sample_files.append(os.path.join(root, file))
                    if len(sample_files) >= 3:
                        break
            if len(sample_files) >= 3:
                break
    
    return sample_files


def main():
    """主函数"""
    print("📁 数据文件检查工具")
    print("=" * 50)
    
    # 1. 检查数据文件结构
    if not check_data_structure():
        return
    
    # 2. 查找样本文件
    sample_files = find_sample_files_for_test()
    
    if sample_files:
        print(f"\n🎯 推荐的测试文件:")
        for i, file_path in enumerate(sample_files, 1):
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            status = "有数据" if file_size > 1024 else "可能为空"
            print(f"  {i}. {file_name} ({file_size / 1024:.1f} KB) - {status}")
        
        print(f"\n💡 测试命令:")
        for file_path in sample_files:
            print(f'  python import_to_database.py --file "{file_path}"')
    else:
        print("❌ 没有找到可用的测试文件")
        print("💡 请先运行数据采集程序")


if __name__ == "__main__":
    main()