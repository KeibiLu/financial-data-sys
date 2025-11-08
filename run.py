#!/usr/bin/env python3
"""
期权数据爬虫启动脚本 - 简化版
只保存原始JSON数据，跳过数据处理
"""

import sys
import os
import argparse
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.crawler import OptionCrawler
from src.utils import setup_directories, get_target_name
from config.crawler_config import get_config, validate_config, print_config_summary
from config.config_manager import ConfigManager


def display_banner():
    """显示程序横幅"""
    print("=" * 60)
    print("          期权数据采集系统 v1.0")
    print("          模式: 只保存原始JSON数据")
    print("=" * 60)


# 在 execute_crawler 函数中更新爬虫初始化
def execute_crawler(config):
    """执行爬虫任务 - 只保存原始数据"""
    print(f"\n🚀 开始执行数据采集...")
    
    # 初始化爬虫
    crawler_settings = config['crawler_settings']
    anti_config = crawler_settings.get('anti_anti_crawler', {})
    
    crawler = OptionCrawler(
        save_raw=crawler_settings['save_raw_data'],
        organize_by_date=crawler_settings['organize_by_date'],
        organize_by_month=crawler_settings.get('organize_by_month', True),  # 默认为True
        timeout=crawler_settings['timeout'],
        anti_crawler_config=anti_config
    )
    
    targets = config['targets']
    dates = config['dates']
    expiry_months = config['expiry_months']
    
    total_requests = len(targets) * len(dates) * len(expiry_months)
    
    print(f"📊 总任务数: {total_requests}")
    if anti_config.get('enabled', False):
        print(f"🛡️  反爬虫模式已启用")
        print(f"   批次大小: {anti_config.get('batch_size', 50)}")
        print(f"   随机延迟: {anti_config.get('min_delay', 1)}-{anti_config.get('max_delay', 5)}秒")
    
    # 使用批量采集方法
    start_time = datetime.now()
    stats = crawler.fetch_batch_data(targets, dates, expiry_months)
    end_time = datetime.now()
    
    duration = (end_time - start_time).total_seconds() / 60  # 分钟
    
    # 输出统计信息
    print(f"\n{'='*50}")
    print("🎉 数据采集完成!")
    print(f"{'='*50}")
    print(f"📊 采集统计:")
    print(f"   ✅ 成功请求: {stats['successful']}")
    print(f"   ❌ 失败请求: {stats['failed']}")
    print(f"   📈 成功率: {stats['success_rate']:.1f}%")
    print(f"   ⏱️  实际用时: {duration:.1f} 分钟")
    print(f"   💾 原始数据保存到: data/raw/")
    print(f"{'='*50}")


def main():
    """主函数"""
    # 创建必要目录
    setup_directories()
    
    parser = argparse.ArgumentParser(description='期权数据采集系统 - 只保存原始JSON数据')
    parser.add_argument('--config-file', type=str, help='配置文件路径')
    parser.add_argument('--create-example', action='store_true', help='创建示例配置文件')
    parser.add_argument('--show-config', action='store_true', help='显示当前配置')
    
    args = parser.parse_args()
    
    display_banner()
    
    # 初始化配置管理器
    config_manager = ConfigManager(args.config_file)
    
    # 创建示例配置文件
    if args.create_example:
        if config_manager.create_example_config():
            print("✅ 示例配置文件已创建")
        return
    
    # 尝试从文件加载配置
    if args.config_file or os.path.exists(config_manager.config_file):
        config_manager.load_from_file()
    
    # 获取当前配置
    config = config_manager.get_config()
    
    # 显示配置
    if args.show_config:
        print_config_summary(config)
        return
    
    # 验证配置
    is_valid, message = validate_config(config)
    if not is_valid:
        print(f"❌ {message}")
        return
    
    # 显示配置摘要并确认
    print_config_summary(config)
    
    # 重要提示
    print("💡 提示: 此模式只保存原始JSON数据，跳过数据处理步骤")
    
    while True:
        try:
            confirm = input("\n是否开始执行采集？(y/N): ").strip().lower()
            if confirm in ['y', 'yes', '是']:
                execute_crawler(config)
                break
            elif confirm in ['', 'n', 'no', '否']:
                print("采集任务已取消。")
                break
            else:
                print("请输入 y 或 n")
        except KeyboardInterrupt:
            print("\n采集任务已取消。")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 用户中断，退出程序。")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()