"""
期权数据爬虫配置文件
"""

from src.utils import get_all_trading_days_in_month, get_all_targets


# 默认配置 - 2025年2月
DEFAULT_CONFIG = {
    # 标的配置 - 设置为所有可用标的
    "targets": get_all_targets(),  # 所有标的
    
    # 日期配置 - 设置为整个2025年2月的所有交易日
    "dates": get_all_trading_days_in_month("2025年2月"),
    
    # 到期月份配置 (当月、下月和随后的两个季月) - 针对2025年2月
    "expiry_months": [
        "2025年2月",  # 当月
        "2025年3月",  # 下月
        "2025年6月",  # 第一个季月
        "2025年9月"   # 第二个季月
    ],
    
    # 爬虫行为配置
    "crawler_settings": {
        "save_raw_data": True,      # 是否保存原始数据
        "organize_by_date": True,   # 按日期组织文件夹
        "organize_by_month": True,  # 按月份组织文件夹
        "skip_data_processing": True, # 跳过数据处理（只保存原始JSON）
        "request_delay": 2,         # 请求延迟(秒)
        "timeout": 30,              # 请求超时时间(秒)
        
        # 反爬虫设置
        "anti_anti_crawler": {
            "enabled": True,           # 启用反反爬虫措施
            "random_delay": True,      # 随机延迟
            "min_delay": 1,           # 最小延迟(秒)
            "max_delay": 5,           # 最大延迟(秒)
            "batch_size": 50,         # 每批请求数量
            "batch_delay": 60,        # 批次间延迟(秒)
            "max_retries": 3,         # 最大重试次数
            "retry_delay": 10,        # 重试延迟(秒)
            "rotate_user_agents": True, # 轮换User-Agent
        }
    },
    
    # 输出配置
    "output_settings": {
        "save_format": "csv",
        "include_summary": False
    }
}


def get_config():
    """
    获取配置
    可以在这里添加从文件、环境变量等读取配置的逻辑
    """
    return DEFAULT_CONFIG.copy()


def update_config(new_config):
    """
    更新配置
    
    Args:
        new_config: 新的配置字典
    """
    global DEFAULT_CONFIG
    
    # 深度更新配置
    def deep_update(original, update):
        for key, value in update.items():
            if isinstance(value, dict) and key in original and isinstance(original[key], dict):
                deep_update(original[key], value)
            else:
                original[key] = value
    
    deep_update(DEFAULT_CONFIG, new_config)


def validate_config(config):
    """
    验证配置有效性
    
    Args:
        config: 配置字典
        
    Returns:
        (is_valid, error_message)
    """
    # 验证标的
    if not config.get("targets"):
        return False, "配置错误: 至少需要配置一个标的"
    
    # 验证日期
    if not config.get("dates"):
        return False, "配置错误: 至少需要配置一个日期"
    
    # 验证到期月份
    if not config.get("expiry_months"):
        return False, "配置错误: 至少需要配置一个到期月份"
    
    # 确保反爬虫配置存在
    crawler_settings = config.get("crawler_settings", {})
    if "anti_anti_crawler" not in crawler_settings:
        crawler_settings["anti_anti_crawler"] = DEFAULT_CONFIG["crawler_settings"]["anti_anti_crawler"]
    
    return True, "配置有效"


def print_config_summary(config):
    """
    打印配置摘要
    """
    print("📋 当前配置:")
    print(f"   🎯 标的: {len(config['targets'])} 个")
    for target in config['targets'][:5]:
        print(f"      - {target}")
    if len(config['targets']) > 5:
        print(f"      ... 还有 {len(config['targets']) - 5} 个标的")
    
    print(f"   📅 日期: {len(config['dates'])} 天")
    for date in config['dates'][:5]:
        print(f"      - {date}")
    if len(config['dates']) > 5:
        print(f"      ... 还有 {len(config['dates']) - 5} 天")
    
    print(f"   🗓️  到期月份: {len(config['expiry_months'])} 个")
    for month in config['expiry_months']:
        print(f"      - {month}")
    
    crawler_settings = config.get('crawler_settings', {})
    anti_settings = crawler_settings.get('anti_anti_crawler', {})
    
    print(f"   ⚙️  爬虫设置:")
    print(f"      - 保存原始数据: {crawler_settings.get('save_raw_data', True)}")
    print(f"      - 按日期组织文件夹: {crawler_settings.get('organize_by_date', True)}")
    print(f"      - 按月份组织文件夹: {crawler_settings.get('organize_by_month', True)}")
    print(f"      - 基础请求延迟: {crawler_settings.get('request_delay', 2)}秒")
    
    if anti_settings.get('enabled', False):
        print(f"   🛡️  反爬虫设置:")
        print(f"      - 随机延迟: {anti_settings.get('min_delay', 1)}-{anti_settings.get('max_delay', 5)}秒")
        print(f"      - 批次大小: {anti_settings.get('batch_size', 50)} 请求/批")
        print(f"      - 批次延迟: {anti_settings.get('batch_delay', 60)}秒")
        print(f"      - 最大重试: {anti_settings.get('max_retries', 3)}次")
        print(f"      - 轮换User-Agent: {anti_settings.get('rotate_user_agents', True)}")
    
    # 计算总请求数
    total_requests = len(config['targets']) * len(config['dates']) * len(config['expiry_months'])
    
    # 计算预估时间
    base_delay = crawler_settings.get('request_delay', 2)
    if anti_settings.get('enabled', False) and anti_settings.get('random_delay', False):
        avg_delay = (anti_settings.get('min_delay', 1) + anti_settings.get('max_delay', 5)) / 2
        batch_delay = anti_settings.get('batch_delay', 60)
        batch_size = anti_settings.get('batch_size', 50)
        batch_count = total_requests // batch_size
        estimated_time = (total_requests * avg_delay + batch_count * batch_delay) / 60
    else:
        estimated_time = total_requests * base_delay / 60
    
    print(f"   📊 总请求数: {total_requests}")
    print(f"   ⏰ 预估时间: {estimated_time:.1f} 分钟")
    print("-" * 50)