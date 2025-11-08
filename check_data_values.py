#!/usr/bin/env python3
"""
检查数据值范围问题
"""

import json
import os
import sys


def analyze_max_pain_values(file_path):
    """分析max_pain值的范围"""
    print(f"🔍 分析文件: {os.path.basename(file_path)}")
    print("=" * 50)
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ 加载文件失败: {e}")
        return
    
    data_section = data.get('data', {})
    
    # 分析汇总数据的max_pain
    summary_max_pain = data_section.get('maxPain')
    print(f"📊 汇总数据 max_pain: {summary_max_pain}")
    
    # 分析详细数据的max_pain
    buy_data = data_section.get('buy', [])
    sell_data = data_section.get('sell', [])
    
    all_max_pain_values = []
    
    print(f"\n📈 买入期权 max_pain 值:")
    for i, item in enumerate(buy_data, 1):
        max_pain = item.get('maxPain')
        type_code = item.get('typeCode')
        all_max_pain_values.append(max_pain)
        print(f"   {i:2d}. 行权价: {type_code:8.2f}, max_pain: {max_pain:15.2f}")
    
    print(f"\n📉 卖出期权 max_pain 值:")
    for i, item in enumerate(sell_data, 1):
        max_pain = item.get('maxPain')
        type_code = item.get('typeCode')
        all_max_pain_values.append(max_pain)
        print(f"   {i:2d}. 行权价: {type_code:8.2f}, max_pain: {max_pain:15.2f}")
    
    # 分析统计信息
    if all_max_pain_values:
        valid_values = [x for x in all_max_pain_values if x is not None]
        if valid_values:
            print(f"\n📊 max_pain 统计:")
            print(f"   最小值: {min(valid_values):.2f}")
            print(f"   最大值: {max(valid_values):.2f}")
            print(f"   平均值: {sum(valid_values) / len(valid_values):.2f}")
            
            # 检查超出范围的值
            max_allowed = 999999.9999  # DECIMAL(10,4) 的最大值
            out_of_range = [x for x in valid_values if abs(x) > max_allowed]
            
            if out_of_range:
                print(f"\n❌ 发现超出范围的值 (>{max_allowed}):")
                for value in out_of_range:
                    print(f"   {value:.2f}")
            else:
                print(f"✅ 所有值都在 DECIMAL(10,4) 范围内")
    
    return all_max_pain_values


def check_database_limits():
    """检查数据库字段限制"""
    print(f"\n🗃️  数据库字段限制检查")
    print("=" * 50)
    
    limits = {
        'DECIMAL(10,4)': {
            'max_value': 999999.9999,
            'min_value': -999999.9999,
            'description': '最大6位整数 + 4位小数'
        },
        'DECIMAL(20,4)': {
            'max_value': 9999999999999999.9999,
            'min_value': -9999999999999999.9999,
            'description': '最大16位整数 + 4位小数'
        }
    }
    
    for type_name, info in limits.items():
        print(f"{type_name}:")
        print(f"   最大值: {info['max_value']:,.2f}")
        print(f"   最小值: {info['min_value']:,.2f}")
        print(f"   说明: {info['description']}")
        print()


def main():
    """主函数"""
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    else:
        # 使用默认测试文件
        file_path = "data/raw/202501/20250102/20250102-000016-202501.json"
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return
    
    # 1. 检查数据库限制
    check_database_limits()
    
    # 2. 分析具体文件
    max_pain_values = analyze_max_pain_values(file_path)
    
    # 3. 提供解决方案
    print(f"\n💡 解决方案:")
    if max_pain_values:
        max_value = max([x for x in max_pain_values if x is not None])
        if abs(max_value) > 999999.9999:
            print(f"   ❌ 检测到超出范围的值: {max_value:.2f}")
            print(f"   🔧 需要修改数据库字段类型:")
            print(f"      ALTER TABLE option_details MODIFY max_pain DECIMAL(20,4);")
            print(f"      ALTER TABLE option_summary MODIFY max_pain DECIMAL(20,4);")
        else:
            print(f"   ✅ 所有值都在当前字段范围内")


if __name__ == "__main__":
    main()