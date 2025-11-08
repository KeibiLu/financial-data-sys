"""
反爬虫工具模块
"""

import random
import time
import logging
from typing import List, Dict, Optional
import requests


class AntiCrawlerManager:
    """反爬虫管理器"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.anti_config = config.get('anti_anti_crawler', {})
        self.logger = logging.getLogger(__name__)
        self.user_agent_rotator = None
        
        if self.anti_config.get('rotate_user_agents', False):
            try:
                # 尝试导入fake_useragent，如果失败则使用备用方案
                from fake_useragent import UserAgent
                self.user_agent_rotator = UserAgent()
                self.logger.info("User-Agent轮换器初始化成功")
            except ImportError:
                self.logger.warning("fake-useragent未安装，使用备用User-Agent列表")
                self.user_agent_rotator = None
            except Exception as e:
                self.logger.warning(f"User-Agent轮换器初始化失败: {e}")
                self.user_agent_rotator = None
    
    def _get_fallback_user_agent(self) -> str:
        """备用User-Agent列表"""
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0"
        ]
        return random.choice(user_agents)
    
    def get_random_delay(self) -> float:
        """获取随机延迟时间"""
        if not self.anti_config.get('random_delay', False):
            return self.config.get('request_delay', 1)
        
        min_delay = self.anti_config.get('min_delay', 1)
        max_delay = self.anti_config.get('max_delay', 5)
        return random.uniform(min_delay, max_delay)
    
    def get_rotated_headers(self, original_headers: Dict) -> Dict:
        """获取轮换后的请求头"""
        if not self.anti_config.get('rotate_user_agents', False):
            return original_headers
        
        try:
            new_headers = original_headers.copy()
            if self.user_agent_rotator:
                new_headers['User-Agent'] = self.user_agent_rotator.random
            else:
                new_headers['User-Agent'] = self._get_fallback_user_agent()
            return new_headers
        except Exception as e:
            self.logger.warning(f"轮换User-Agent失败: {e}")
            return original_headers
    
    def should_take_batch_break(self, request_count: int) -> bool:
        """判断是否应该进行批次休息"""
        if not self.anti_config.get('enabled', False):
            return False
        
        batch_size = self.anti_config.get('batch_size', 50)
        return request_count > 0 and request_count % batch_size == 0
    
    def take_batch_break(self):
        """执行批次休息"""
        if not self.anti_config.get('enabled', False):
            return
        
        batch_delay = self.anti_config.get('batch_delay', 60)
        self.logger.info(f"🎯 已完成一个批次，休息 {batch_delay} 秒...")
        
        # 显示倒计时
        for i in range(batch_delay, 0, -1):
            print(f"\r   剩余休息时间: {i}秒", end="", flush=True)
            time.sleep(1)
        print("\r   休息结束，继续采集...")
    
    def smart_delay(self, request_count: int):
        """智能延迟"""
        if not self.anti_config.get('enabled', False):
            time.sleep(self.config.get('request_delay', 1))
            return
        
        # 批次休息
        if self.should_take_batch_break(request_count):
            self.take_batch_break()
        
        # 随机延迟
        delay = self.get_random_delay()
        time.sleep(delay)
    
    def handle_request_failure(self, attempt: int, error: Exception = None) -> bool:
        """处理请求失败"""
        max_retries = self.anti_config.get('max_retries', 3)
        
        if attempt >= max_retries:
            self.logger.error(f"请求失败，已达到最大重试次数 {max_retries}")
            return False
        
        retry_delay = self.anti_config.get('retry_delay', 10)
        self.logger.warning(f"第 {attempt} 次请求失败，{retry_delay}秒后重试...")
        if error:
            self.logger.warning(f"错误信息: {error}")
        
        time.sleep(retry_delay)
        return True