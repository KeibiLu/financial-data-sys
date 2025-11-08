import requests
import time
import logging
from typing import Dict, List, Optional, Any
import json
import random

from config import settings
from src.utils import save_raw_data
from src.anti_crawler import AntiCrawlerManager


class OptionCrawler:
    """期权数据爬虫主类"""
    
    def __init__(self, headers: Dict = None, timeout: int = None, 
                 save_raw: bool = True, organize_by_date: bool = True,
                 organize_by_month: bool = True, anti_crawler_config: Dict = None):
        """
        初始化爬虫
        
        Args:
            headers: 自定义请求头
            timeout: 请求超时时间
            save_raw: 是否保存原始数据
            organize_by_date: 是否按日期组织文件夹
            organize_by_month: 是否按月份组织文件夹
            anti_crawler_config: 反爬虫配置
        """
        self.headers = headers or settings.DEFAULT_HEADERS
        self.timeout = timeout or settings.REQUEST_TIMEOUT
        self.base_url = settings.API_BASE_URL
        self.endpoint = settings.API_ENDPOINT
        self.save_raw = save_raw
        self.organize_by_date = organize_by_date
        self.organize_by_month = organize_by_month
        
        # 设置默认的反爬虫配置
        default_anti_config = {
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
        
        # 合并配置
        if anti_crawler_config:
            default_anti_config.update(anti_crawler_config)
        
        self.anti_crawler_config = default_anti_config
        
        # 初始化反爬虫管理器
        self.anti_manager = AntiCrawlerManager({
            'request_delay': 2,
            'anti_anti_crawler': self.anti_crawler_config
        })
        
        # 设置日志
        self._setup_logging()
        
    def _setup_logging(self):
        """设置日志"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f"{settings.LOG_SAVE_PATH}/crawler.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def fetch_single_day(self, target_code: str, year_month: str, specific_date: str, request_count: int = 0) -> bool:
        """
        获取单日期权数据
        
        Args:
            target_code: 标的代码
            year_month: 年月
            specific_date: 具体日期
            request_count: 请求计数（用于批次管理）
            
        Returns:
            bool: 是否成功获取并保存数据
        """
        url = f"{self.base_url}{self.endpoint}"
        
        payload = {
            "targetCode": target_code,
            "month": year_month,
            "date": specific_date
        }
        
        self.logger.info(f"开始获取数据: {target_code} - {specific_date} - {year_month}")
        
        # 轮换请求头
        current_headers = self.anti_manager.get_rotated_headers(self.headers)
        
        attempt = 0
        max_retries = self.anti_crawler_config.get('max_retries', 3)
        
        while attempt <= max_retries:
            attempt += 1
            try:
                response = requests.post(
                    url,
                    headers=current_headers,
                    json=payload,
                    timeout=self.timeout
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # 检查API响应是否成功
                    if data.get("retHead") != 0:
                        error_msg = data.get("message", "API返回错误")
                        self.logger.error(f"API错误: {error_msg}")
                        
                        # 如果是API限制，等待更长时间
                        if "限制" in error_msg or "频繁" in error_msg:
                            self.logger.warning("检测到频率限制，等待60秒...")
                            time.sleep(60)
                            continue
                        else:
                            return False
                    
                    # 保存原始数据
                    if self.save_raw:
                        raw_filepath = save_raw_data(
                            data, target_code, specific_date, year_month, 
                            self.organize_by_date, self.organize_by_month
                        )
                        if raw_filepath:
                            self.logger.info(f"原始数据已保存: {raw_filepath}")
                            return True
                        else:
                            self.logger.error(f"保存原始数据失败")
                            return False
                    else:
                        return True
                        
                elif response.status_code == 429:  # 频率限制
                    self.logger.warning("收到429频率限制响应，等待60秒...")
                    time.sleep(60)
                    continue
                    
                else:
                    self.logger.error(f"HTTP请求失败，状态码: {response.status_code}")
                    # 继续重试
                    
            except requests.exceptions.RequestException as e:
                self.logger.error(f"请求异常: {e}")
            
            # 处理失败重试
            if not self.anti_manager.handle_request_failure(attempt, e if 'e' in locals() else None):
                return False
        
        return False
    
    def fetch_batch_data(self, targets: List[str], dates: List[str], expiry_months: List[str]) -> Dict[str, Any]:
        """
        批量获取数据，集成反爬虫策略
        
        Args:
            targets: 标的列表
            dates: 日期列表
            expiry_months: 到期月份列表
            
        Returns:
            采集统计信息
        """
        total_requests = len(targets) * len(dates) * len(expiry_months)
        completed_requests = 0
        successful_requests = 0
        failed_requests = 0
        
        self.logger.info(f"开始批量采集，总任务数: {total_requests}")
        
        for target in targets:
            self.logger.info(f"处理标的: {target}")
            
            for date in dates:
                for month in expiry_months:
                    completed_requests += 1
                    
                    success = self.fetch_single_day(target, month, date, completed_requests)
                    if success:
                        successful_requests += 1
                    else:
                        failed_requests += 1
                    
                    # 智能延迟
                    self.anti_manager.smart_delay(completed_requests)
        
        return {
            'total': total_requests,
            'successful': successful_requests,
            'failed': failed_requests,
            'success_rate': successful_requests / total_requests * 100 if total_requests > 0 else 0
        }