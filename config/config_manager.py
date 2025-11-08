"""
配置管理工具
支持从JSON文件加载配置
"""

import json
import os
from typing import Dict, Any

from .crawler_config import DEFAULT_CONFIG, update_config, validate_config


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file=None):
        self.config_file = config_file or "config/user_config.json"
        self.current_config = DEFAULT_CONFIG.copy()
    
    def load_from_file(self) -> bool:
        """
        从文件加载配置
        
        Returns:
            bool: 是否成功加载
        """
        if not os.path.exists(self.config_file):
            print(f"⚠️  配置文件不存在: {self.config_file}")
            return False
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                file_config = json.load(f)
            
            # 更新配置
            self.current_config.update(file_config)
            update_config(self.current_config)
            
            print(f"✅ 从文件加载配置: {self.config_file}")
            return True
            
        except Exception as e:
            print(f"❌ 加载配置文件失败: {e}")
            return False
    
    def save_to_file(self, config: Dict[str, Any] = None) -> bool:
        """
        保存配置到文件
        
        Args:
            config: 要保存的配置，默认为当前配置
            
        Returns:
            bool: 是否成功保存
        """
        config_to_save = config or self.current_config
        
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_to_save, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 配置已保存到: {self.config_file}")
            return True
            
        except Exception as e:
            print(f"❌ 保存配置文件失败: {e}")
            return False
    
    def create_example_config(self):
        """创建示例配置文件"""
        example_config = {
            "targets": ["510050", "510300"],
            "dates": ["2025-02-11", "2025-02-12"],
            "expiry_months": ["2025年2月", "2025年3月"],
            "crawler_settings": {
                "save_raw_data": True,
                "request_delay": 1,
                "timeout": 30
            },
            "output_settings": {
                "save_format": "csv",
                "include_summary": True
            }
        }
        
        return self.save_to_file(example_config)
    
    def get_config(self) -> Dict[str, Any]:
        """获取当前配置"""
        return self.current_config.copy()