#!/usr/bin/env python3
"""
快速测试脚本 - 简化版本
"""

import os
import sys
import logging

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database_manager import DatabaseManager
from src.data_importer import DataImporter


def setup_logging():
    """设置日志"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler()
        ]
    )


def test_database_connection():
    """测试数据库连接"""
    print("🔗 测试数据库连接...")
    db_manager = DatabaseManager()
    return db_manager.test_connection()


def find_sample_files():
    """查找样本文件 - 改进版本"""
    sample_files = []
    data_dir = 'data/raw'
    
    if not os.path.exists(data_dir):
        print(f"❌ 数据目录不存在: {data_dir}")
        print("💡 请先运行数据采集程序")
        return []
    
    # 深度搜索JSON文件
    print("🔍 搜索数据文件...")
    for root, dirs, files in os.walk(data_dir):
        for file in files:
            if file.endswith('.json'):
                full_path = os.path.join(root, file)
                sample_files.append(full_path)
                if len(sample_files) >= 3:
                    return sample_files
    
    return sample_files


def main():
    """主函数"""
    print("🧪 快速数据导入测试")
    print("=" * 50)
    
    setup_logging()
    
    # 1. 测试数据库连接
    if not test_database_connection():
        print("❌ 数据库连接测试失败，请检查配置")
        return
    
    print("✅ 数据库连接测试成功")
    
    # 2. 查找样本文件
    sample_files = find_sample_files()
    if not sample_files:
        print("❌ 没有找到样本文件")
        return
    
    print(f"📁 找到 {len(sample_files)} 个样本文件:")
    for file in sample_files:
        print(f"   📄 {os.path.basename(file)}")
    
    # 3. 导入样本文件
    print("\n🚀 开始导入样本文件...")
    importer = DataImporter()
    
    success_count = 0
    for i, file_path in enumerate(sample_files, 1):
        print(f"\n[{i}/{len(sample_files)}] 处理: {os.path.basename(file_path)}")
        
        success = importer.import_single_file(file_path)
        if success:
            success_count += 1
            print("   ✅ 导入成功")
        else:
            print("   ❌ 导入失败")
    
    # 4. 显示结果
    print(f"\n🎯 测试结果:")
    print(f"   ✅ 成功: {success_count}/{len(sample_files)}")
    
    if success_count > 0:
        db_manager = DatabaseManager()
        stats = db_manager.get_import_statistics()
        
        print(f"\n📊 数据库当前状态:")
        print(f"   汇总记录: {stats.get('total_summary_records', 0)}")
        print(f"   详细记录: {stats.get('total_detail_records', 0)}")
        print(f"   有效汇总: {stats.get('valid_summary_records', 0)}")
        print(f"   有效详细: {stats.get('valid_detail_records', 0)}")
        print(f"   标的数量: {stats.get('asset_count', 0)}")
    
    print("\n💡 提示: 如果测试成功，可以运行完整导入:")
    print("   python import_to_database.py --dir data/raw --recursive")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
        import traceback
        traceback.print_exc()