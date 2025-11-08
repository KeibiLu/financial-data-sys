import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Union
import os
import json

from config import settings


def setup_directories():
    """创建必要的目录"""
    directories = [
        settings.DATA_SAVE_PATH,
        settings.RAW_DATA_PATH,
        settings.PROCESSED_DATA_PATH,
        settings.LOG_SAVE_PATH,
        "examples",
        "tests"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        # 创建.gitkeep文件
        gitkeep_path = os.path.join(directory, ".gitkeep")
        if not os.path.exists(gitkeep_path):
            with open(gitkeep_path, 'w') as f:
                pass


def save_raw_data(raw_data: Dict, target_code: str, query_date: str, expiry_month: str, 
                 organize_by_date: bool = True, organize_by_month: bool = True) -> str:
    """
    保存原始报文数据到raw文件夹
    文件名格式: 日期-标的代码-到期月份.json
    可以按月份和日期组织到子文件夹
    
    Args:
        raw_data: 原始数据字典
        target_code: 标的代码
        query_date: 查询日期 (YYYY-MM-DD)
        expiry_month: 到期月份 (YYYY年M月)
        organize_by_date: 是否按日期组织文件夹
        organize_by_month: 是否按月份组织文件夹
        
    Returns:
        保存的文件路径
    """
    try:
        # 格式化日期 (确保月份和日期都是两位数)
        date_obj = datetime.strptime(query_date, "%Y-%m-%d")
        formatted_date = date_obj.strftime("%Y%m%d")  # 20250105 而不是 202515
        
        # 获取月份文件夹名 (YYYYMM格式)
        month_folder = date_obj.strftime("%Y%m")  # 202502
        
        # 格式化到期月份 (确保月份是两位数)
        # 将 "2025年1月" 转换为 "202501"
        month_str = expiry_month.replace("年", "").replace("月", "")
        if len(month_str) == 5:  # 20251 -> 202501
            month_str = month_str[:4] + "0" + month_str[4:]
        formatted_month = month_str
        
        # 生成文件名
        filename = f"{formatted_date}-{target_code}-{formatted_month}.json"
        
        # 确定保存路径
        save_path = settings.RAW_DATA_PATH
        
        # 按月份组织
        if organize_by_month:
            save_path = os.path.join(save_path, month_folder)  # data/raw/202502/
        
        # 按日期组织
        if organize_by_date:
            save_path = os.path.join(save_path, formatted_date)  # data/raw/202502/20250212/
        
        # 创建目录
        os.makedirs(save_path, exist_ok=True)
        filepath = os.path.join(save_path, filename)
        
        # 保存为JSON文件
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(raw_data, f, ensure_ascii=False, indent=2)
        
        logging.info(f"原始数据已保存到: {filepath}")
        return filepath
        
    except Exception as e:
        logging.error(f"保存原始数据失败: {e}")
        return ""


def generate_date_range(start_date: str, end_date: str) -> List[str]:
    """
    生成日期范围
    
    Args:
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        
    Returns:
        日期列表
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        date_list = []
        current = start
        
        while current <= end:
            date_list.append(current.strftime("%Y-%m-%d"))
            current += timedelta(days=1)
        
        return date_list
    except ValueError as e:
        logging.error(f"日期格式错误: {e}")
        return []


def generate_trading_days(year: int, month: int) -> List[str]:
    """
    生成指定年月的所有交易日（模拟）
    注意：实际使用时需要接入真实的交易日历API
    
    Args:
        year: 年份
        month: 月份
        
    Returns:
        交易日列表 (YYYY-MM-DD格式)
    """
    # 这里模拟生成交易日，实际使用时应该接入真实的交易日历
    # 例如：tushare、akshare等金融数据接口
    
    trading_days = []
    
    # 创建该月的第一天和最后一天
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = datetime(year, month + 1, 1) - timedelta(days=1)
    
    current = start_date
    
    # 模拟生成交易日（排除周末）
    while current <= end_date:
        # 排除周六和周日
        if current.weekday() < 5:  # 0-4 表示周一到周五
            trading_days.append(current.strftime("%Y-%m-%d"))
        current += timedelta(days=1)
    
    logging.info(f"生成 {year}年{month}月 的交易日: {len(trading_days)} 天")
    return trading_days


def get_all_trading_days_in_month(year_month: str) -> List[str]:
    """
    根据年月字符串获取所有交易日
    
    Args:
        year_month: 年月字符串，如 "2025年1月"
        
    Returns:
        交易日列表
    """
    try:
        # 解析年月字符串
        year = int(year_month.split("年")[0])
        month = int(year_month.split("年")[1].replace("月", ""))
        
        return generate_trading_days(year, month)
    except Exception as e:
        logging.error(f"解析年月失败: {e}")
        return []


def validate_date(date_str: str) -> bool:
    """验证日期格式"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def get_target_name(target_code: str) -> str:
    """获取标的名称"""
    return settings.SUPPORTED_TARGETS.get(target_code, "未知标的")


def get_target_category(target_code: str) -> str:
    """获取标的分类"""
    for category, codes in settings.TARGET_CATEGORIES.items():
        if target_code in codes:
            return category
    return "other"


def get_targets_by_category(category: str) -> List[str]:
    """根据分类获取标的代码列表"""
    return settings.TARGET_CATEGORIES.get(category, [])


def get_all_targets() -> List[str]:
    """获取所有支持的标的代码"""
    return list(settings.SUPPORTED_TARGETS.keys())


def format_year_month(year: int, month: int) -> str:
    """
    格式化年月字符串
    
    Args:
        year: 年份
        month: 月份
        
    Returns:
        格式化后的年月字符串
    """
    return f"{year}年{month}月"


def format_year_month_for_filename(year: int, month: int) -> str:
    """
    格式化年月用于文件名 (确保月份是两位数)
    
    Args:
        year: 年份
        month: 月份
        
    Returns:
        格式化后的年月字符串，如 "202501"
    """
    return f"{year}{month:02d}"


def generate_output_filename(target_code: str, date_str: str, file_type: str = "csv") -> str:
    """
    生成输出文件名
    
    Args:
        target_code: 标的代码
        date_str: 日期字符串
        file_type: 文件类型
        
    Returns:
        生成的文件名
    """
    target_name = get_target_name(target_code)
    safe_target_name = target_name.replace("(", "").replace(")", "").replace(" ", "_")
    safe_date = date_str.replace("-", "")
    timestamp = datetime.now().strftime("%H%M%S")
    
    return f"{safe_target_name}_{safe_date}_{timestamp}.{file_type}"


def validate_target_code(target_code: str) -> bool:
    """验证标的代码是否支持"""
    return target_code in settings.SUPPORTED_TARGETS


def print_targets_info():
    """打印所有支持的标的信息"""
    print("支持的标的代码列表:")
    print("-" * 50)
    for code, name in settings.SUPPORTED_TARGETS.items():
        category = get_target_category(code)
        print(f"{code}\t{name}\t({category})")
    print("-" * 50)