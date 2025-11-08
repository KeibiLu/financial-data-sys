#!/usr/bin/env python3
"""
将JSON数据导入到MySQL数据库
"""

import sys
import os
import argparse
import logging
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.data_importer import DataImporter
from src.database_manager import DatabaseManager
from src.utils import setup_directories


def setup_logging():
    """设置日志"""
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f"{log_dir}/database_import.log"),
            logging.StreamHandler()
        ]
    )


def display_stats(stats: dict):
    """显示统计信息"""
    print("\n📊 导入统计:")
    print("=" * 50)
    print(f"📁 文件统计:")
    print(f"   总文件数: {stats.get('total_files', 0)}")
    print(f"   成功文件: {stats.get('success_files', 0)}")
    print(f"   失败文件: {stats.get('failed_files', 0)}")
    
    print(f"\n💾 数据库统计:")
    print(f"   汇总记录: {stats.get('total_summary_records', 0)}")
    print(f"   详细记录: {stats.get('total_detail_records', 0)}")
    print(f"   标的数量: {stats.get('asset_count', 0)}")
    
    date_range = stats.get('date_range', {})
    if date_range:
        print(f"   日期范围: {date_range.get('min_date')} 到 {date_range.get('max_date')}")
    
    print("=" * 50)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='将JSON数据导入到MySQL数据库')
    parser.add_argument('--dir', type=str, default='data/raw', help='JSON数据目录路径')
    parser.add_argument('--file', type=str, help='单个JSON文件路径')
    parser.add_argument('--recursive', action='store_true', help='递归处理子目录')
    parser.add_argument('--show-stats', action='store_true', help='显示数据库统计信息')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出模式')
    
    args = parser.parse_args()
    
    # 设置日志和目录
    setup_logging()
    setup_directories()
    
    print("🗃️  JSON数据导入MySQL数据库")
    print("=" * 50)
    
    importer = DataImporter()
    db_manager = DatabaseManager()
    
    # 显示统计信息
    if args.show_stats:
        stats = db_manager.get_import_statistics()
        display_stats(stats)
        return
    
    # 导入数据
    start_time = datetime.now()
    
    if args.file:
        # 导入单个文件
        print(f"📄 导入单个文件: {args.file}")
        success = importer.import_single_file(args.file)
        if success:
            print("✅ 文件导入成功")
        else:
            print("❌ 文件导入失败")
    
    else:
        # 导入目录
        directory = args.dir
        if not os.path.exists(directory):
            print(f"❌ 目录不存在: {directory}")
            return
        
        print(f"📁 导入目录: {directory}")
        if args.recursive:
            print("🔍 递归处理子目录")
        
        stats = importer.import_directory(directory, args.recursive)
        
        # 显示结果
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print(f"\n🎉 导入完成!")
        print(f"⏱️  耗时: {duration:.1f} 秒")
        
        # 显示详细统计
        print(f"\n📊 导入统计:")
        print("=" * 40)
        print(f"📁 总文件数: {stats['total_files']}")
        print(f"✅ 成功文件: {stats['success_files']}")
        print(f"⚪ 空数据文件: {stats['empty_files']}")
        print(f"❌ 失败文件: {stats['failed_files']}")
        print(f"📝 总记录数: {stats['total_records']}")
        print(f"🎯 有效记录: {stats['valid_records']}")
        print("=" * 40)
        
        # 显示数据库总体统计
        db_stats = db_manager.get_import_statistics()
        print(f"\n💾 数据库总体统计:")
        print("=" * 40)
        print(f"🗂️  汇总记录: {db_stats.get('total_summary_records', 0)}")
        print(f"📋 详细记录: {db_stats.get('total_detail_records', 0)}")
        print(f"🎯 有效汇总: {db_stats.get('valid_summary_records', 0)}")
        print(f"📈 有效详细: {db_stats.get('valid_detail_records', 0)}")
        print(f"🏷️  标的数量: {db_stats.get('asset_count', 0)}")
        print("=" * 40)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()