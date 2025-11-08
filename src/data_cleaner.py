"""
数据清洗器 - 处理超出范围的值
"""

import logging
from typing import Dict, Any


class DataCleaner:
    """数据清洗器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # 字段范围限制
        self.field_limits = {
            'max_pain': {
                'max_value': 9999999999999999.9999,  # DECIMAL(20,4)
                'min_value': -9999999999999999.9999
            },
            'turnover': {
                'max_value': 9999999999999999.9999,  # DECIMAL(30,4)
                'min_value': -9999999999999999.9999
            },
            'buy_total_turnover': {
                'max_value': 9999999999999999.9999,
                'min_value': -9999999999999999.9999
            },
            'sell_total_turnover': {
                'max_value': 9999999999999999.9999,
                'min_value': -9999999999999999.9999
            }
        }
    
    def clean_numeric_value(self, value: Any, field_name: str) -> Any:
        """清洗数值字段"""
        if value is None:
            return None
        
        try:
            numeric_value = float(value)
            
            # 检查是否在范围内
            if field_name in self.field_limits:
                limits = self.field_limits[field_name]
                if numeric_value > limits['max_value']:
                    self.logger.warning(f"📏 字段 {field_name} 值 {numeric_value} 超出上限，截断为 {limits['max_value']}")
                    return limits['max_value']
                elif numeric_value < limits['min_value']:
                    self.logger.warning(f"📏 字段 {field_name} 值 {numeric_value} 超出下限，截断为 {limits['min_value']}")
                    return limits['min_value']
            
            return numeric_value
            
        except (ValueError, TypeError):
            self.logger.warning(f"🔄 字段 {field_name} 值 {value} 无法转换为数值，设置为NULL")
            return None
    
    def clean_summary_data(self, summary_data: Dict[str, Any]) -> Dict[str, Any]:
        """清洗汇总数据"""
        cleaned_data = summary_data.copy()
        
        numeric_fields = [
            'max_pain', 'buy_total_turnover', 'sell_total_turnover',
            'buy_turnover_change', 'sell_turnover_change'
        ]
        
        for field in numeric_fields:
            if field in cleaned_data:
                cleaned_data[field] = self.clean_numeric_value(cleaned_data[field], field)
        
        return cleaned_data
    
    def clean_detail_data(self, detail_data: Dict[str, Any]) -> Dict[str, Any]:
        """清洗详细数据"""
        cleaned_data = detail_data.copy()
        
        numeric_fields = [
            'max_pain', 'turnover'
        ]
        
        for field in numeric_fields:
            if field in cleaned_data:
                cleaned_data[field] = self.clean_numeric_value(cleaned_data[field], field)
        
        return cleaned_data