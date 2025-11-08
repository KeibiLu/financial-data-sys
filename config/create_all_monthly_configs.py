#!/usr/bin/env python3
"""
创建2025年所有月份配置文件的工具脚本
"""

import json
import os
from datetime import datetime


def generate_trading_days(year: int, month: int) -> list:
    """
    生成指定年月的交易日（模拟）
    """
    # 各月份的交易日天数（基于2024年实际情况估算）
    trading_days_map = {
        1: 22, 2: 19, 3: 21, 4: 22, 5: 22, 6: 20,
        7: 23, 8: 22, 9: 21, 10: 23, 11: 21, 12: 22
    }
    
    trading_days = []
    trading_day_count = trading_days_map.get(month, 21)
    
    # 简单的交易日生成（实际应该使用真实的交易日历）
    day_count = 0
    current_day = 1
    
    while day_count < trading_day_count and current_day <= 31:
        try:
            date = datetime(year, month, current_day)
            # 排除周末
            if date.weekday() < 5:  # 0-4 表示周一到周五
                trading_days.append(date.strftime("%Y-%m-%d"))
                day_count += 1
            current_day += 1
        except ValueError:
            # 无效日期（如2月30日）
            current_day += 1
            continue
    
    return trading_days


def get_expiry_months(year: int, month: int) -> list:
    """
    获取指定月份的到期月份配置
    """
    expiry_months = []
    
    # 当月
    expiry_months.append(f"{year}年{month}月")
    
    # 下月
    next_month = month + 1
    next_year = year
    if next_month > 12:
        next_month = 1
        next_year = year + 1
    expiry_months.append(f"{next_year}年{next_month}月")
    
    # 季月配置
    quarter_months = [3, 6, 9, 12]
    
    # 找到后续的两个季月
    quarter_count = 0
    for qm in quarter_months:
        if qm > month:
            expiry_months.append(f"{year}年{qm}月")
            quarter_count += 1
            if quarter_count >= 2:
                break
    
    # 如果当前年份的季月不够，从下一年获取
    if quarter_count < 2:
        for qm in quarter_months:
            expiry_months.append(f"{year+1}年{qm}月")
            quarter_count += 1
            if quarter_count >= 2:
                break
    
    return expiry_months[:4]  # 确保只返回4个到期月份


def create_monthly_config(month: int, year: int = 2025):
    """
    创建指定月份的配置文件
    """
    # 生成交易日
    trading_days = generate_trading_days(year, month)
    
    # 获取到期月份
    expiry_months = get_expiry_months(year, month)
    
    # 构建配置
    config = {
        "targets": [
            "510050", "510300", "510500", "588000", "588080",
            "159901", "159915", "159919", "159922",
            "000016", "000300", "000852"
        ],
        "dates": trading_days,
        "expiry_months": expiry_months,
        "crawler_settings": {
            "save_raw_data": True,
            "organize_by_date": True,
            "organize_by_month": True,
            "skip_data_processing": True,
            "request_delay": 2,
            "timeout": 30,
            "anti_anti_crawler": {
                "enabled": True,
                "random_delay": True,
                "min_delay": 1,
                "max_delay": 5,
                "batch_size": 50,
                "batch_delay": 60,
                "max_retries": 3,
                "retry_delay": 10,
                "rotate_user_agents": True
            }
        },
        "output_settings": {
            "save_format": "csv",
            "include_summary": False
        }
    }
    
    # 保存配置文件
    filename = f"config/{year}{month:02d}_config.json"
    os.makedirs("config", exist_ok=True)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    return filename, trading_days, expiry_months


def main():
    """主函数"""
    print("📅 创建2025年所有月份配置文件")
    print("=" * 60)
    
    created_files = []
    
    # 创建1-12月份的配置文件
    for month in range(1, 13):
        filename, trading_days, expiry_months = create_monthly_config(month)
        created_files.append((month, filename))
        
        print(f"✅ {month:2d}月: {filename}")
        print(f"   交易日: {len(trading_days):2d}天, 到期月份: {expiry_months}")
    
    print("\n" + "=" * 60)
    print("🎉 所有月份配置文件创建完成！")
    
    # 显示使用指南
    print("\n📖 使用指南:")
    print("=" * 40)
    
    print("\n1. 🚀 单个月份采集:")
    for month, filename in created_files:
        print(f"   python run.py --config-file {filename}  # 采集{month}月数据")
    
    print("\n2. 🔄 批量采集所有月份:")
    print("   # 可以使用批处理脚本依次运行所有月份")
    print("   # 建议在采集之间间隔一段时间，避免被封禁")
    
    print("\n3. ⚙️  自定义采集:")
    print("   # 修改配置文件中的 targets, dates, expiry_months 等参数")
    print("   # 调整 crawler_settings 中的请求延迟和反爬虫设置")
    
    print("\n4. 📊 各月份数据规模估算:")
    print("   标的: 12个, 到期月份: 4个")
    print("   " + "-" * 30)
    for month, filename in created_files:
        with open(filename, 'r', encoding='utf-8') as f:
            config = json.load(f)
            days = len(config['dates'])
            total_requests = 12 * days * 4
            estimated_time = total_requests * 3 / 60  # 平均3秒/请求
            print(f"   {month:2d}月: {days:2d}天 × {total_requests:4d}请求 ≈ {estimated_time:5.1f}分钟")
    
    print("\n5. 💡 采集建议:")
    print("   • 建议在非交易时间（晚上或周末）进行大规模采集")
    print("   • 可以先测试小批量数据，确认无误后再全量采集")
    print("   • 如果遇到频率限制，增加请求延迟和批次间隔")
    print("   • 数据将保存到: data/raw/YYYYMM/YYYYMMDD/ 目录下")


if __name__ == "__main__":
    main()