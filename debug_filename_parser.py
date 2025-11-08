#!/usr/bin/env python3
"""
调试文件名解析器
"""

import os
import re
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_importer import DataImporter


def test_filename_parsing():
    """测试文件名解析"""
    print("🔍 测试文件名解析器")
    print("=" * 50)
    
    importer = DataImporter()
    
    # 测试样本文件名
    test_filenames = [
        "20250102-000016-202501.json",  # 你的文件格式
        "20250102-510050-202502.json",  # 期望的格式
        "20250102-000300-202503.json",
        "20250102-510300-202506.json"
    ]
    
    print("📄 测试文件名解析:")
    for filename in test_filenames:
        result = importer.parse_filename(filename)
        print(f"\n📋 文件名: {filename}")
        if result:
            print(f"   ✅ 解析成功:")
            print(f"      交易日期: {result['trade_date']}")
            print(f"      标的代码: {result['asset_code']}")
            print(f"      到期月份: {result['expiry_month']}")
        else:
            print(f"   ❌ 解析失败")
    
    # 测试实际文件
    print(f"\n🔍 检查实际数据文件...")
    data_dir = 'data/raw'
    
    if not os.path.exists(data_dir):
        print(f"❌ 数据目录不存在: {data_dir}")
        return
    
    # 收集一些实际文件名进行测试
    actual_files = []
    for root, dirs, files in os.walk(data_dir):
        for file in files:
            if file.endswith('.json'):
                actual_files.append(file)
                if len(actual_files) >= 10:
                    break
        if len(actual_files) >= 10:
            break
    
    print(f"\n📁 实际文件解析测试 (前{len(actual_files)}个):")
    success_count = 0
    for filename in actual_files:
        result = importer.parse_filename(filename)
        if result:
            success_count += 1
            print(f"   ✅ {filename}")
            print(f"      → 日期: {result['trade_date']}, 标的: {result['asset_code']}, 月份: {result['expiry_month']}")
        else:
            print(f"   ❌ {filename}")
    
    print(f"\n🎯 解析成功率: {success_count}/{len(actual_files)}")
    
    if success_count == 0:
        print(f"\n💡 问题分析:")
        print(f"   所有文件都无法解析，可能是文件名格式问题")
        print(f"   请检查文件名的实际格式并更新解析器")


def analyze_filename_patterns():
    """分析文件名模式"""
    print(f"\n🎯 分析文件名模式")
    print("=" * 50)
    
    data_dir = 'data/raw'
    patterns = {}
    
    for root, dirs, files in os.walk(data_dir):
        for file in files:
            if file.endswith('.json'):
                # 分析文件名结构
                parts = file.replace('.json', '').split('-')
                pattern_key = f"{len(parts)}部分"
                
                if pattern_key not in patterns:
                    patterns[pattern_key] = []
                
                if file not in patterns[pattern_key]:
                    patterns[pattern_key].append(file)
        
        break  # 只分析第一层
    
    for pattern, files in patterns.items():
        print(f"\n📊 {pattern}:")
        for i, file in enumerate(files[:5]):  # 只显示前5个
            print(f"   {i+1}. {file}")
        if len(files) > 5:
            print(f"   ... 还有 {len(files) - 5} 个文件")
    
    return patterns


def main():
    """主函数"""
    print("🔧 文件名解析调试工具")
    print("=" * 50)
    
    # 1. 测试解析器
    test_filename_parsing()
    
    # 2. 分析文件名模式
    patterns = analyze_filename_patterns()
    
    # 3. 提供修复建议
    print(f"\n💡 修复建议:")
    if '3部分' in patterns:
        sample_file = patterns['3部分'][0]
        parts = sample_file.replace('.json', '').split('-')
        print(f"   检测到3部分文件名: {sample_file}")
        print(f"   各部分长度: {[len(part) for part in parts]}")
        print(f"   建议更新解析器支持: {parts[0]}-{parts[1]}-{parts[2]}.json 格式")


if __name__ == "__main__":
    main()