import pandas as pd
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Union, Any
import os

from config import settings


class DataProcessor:
    """数据处理类"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def process_data(self, data: Union[Dict, List], data_type: str = "auto") -> Optional[pd.DataFrame]:
        """
        处理原始数据
        
        Args:
            data: 原始数据 (字典或列表)
            data_type: 数据类型 ('single', 'batch', 'auto')
            
        Returns:
            处理后的DataFrame
        """
        if not data:
            self.logger.warning("无有效数据可处理")
            return None
        
        if data_type == "auto":
            data_type = self._detect_data_type(data)
        
        try:
            if data_type == "single":
                df = self._process_option_data(data)
            elif data_type == "batch":
                df = self._process_batch_data(data)
            else:
                self.logger.error(f"未知的数据类型: {type(data)}")
                return None
            
            self.logger.info(f"数据处理完成，共 {len(df)} 行，{len(df.columns)} 列")
            return df
            
        except Exception as e:
            self.logger.error(f"数据处理异常: {e}")
            return None
    
    def _detect_data_type(self, data: Union[Dict, List]) -> str:
        """自动检测数据类型"""
        if isinstance(data, list):
            return "batch"
        elif isinstance(data, dict):
            return "single"
        else:
            return "single"
    
    def _process_option_data(self, data: Dict) -> pd.DataFrame:
        """处理期权数据 - 根据实际的API响应结构"""
        if not data:
            return pd.DataFrame()
        
        # 提取汇总数据
        summary_data = self._extract_summary_data(data)
        
        # 提取买入期权数据
        buy_data = self._extract_detailed_data(data.get('buy', []), 'buy')
        
        # 提取卖出期权数据
        sell_data = self._extract_detailed_data(data.get('sell', []), 'sell')
        
        # 合并所有数据
        all_data = buy_data + sell_data
        
        if all_data:
            df = pd.DataFrame(all_data)
            # 添加汇总信息到每一行
            for key, value in summary_data.items():
                df[key] = value
            
            # 添加元数据
            if 'target_code' in data:
                df['target_code'] = data['target_code']
            if 'query_date' in data:
                df['query_date'] = data['query_date']
            if 'query_month' in data:
                df['query_month'] = data['query_month']
                
            return df
        else:
            self.logger.warning("未找到详细的期权数据")
            return pd.DataFrame([summary_data])
    
    def _extract_summary_data(self, data: Dict) -> Dict:
        """提取汇总数据"""
        summary = {}
        
        # 总览字段
        summary_fields = [
            'buyTotalVolume', 'buyTotalTurnover', 'buyTotalNetPurchases', 'buyTotalOpenInterest',
            'buyTurnoverChange', 'buyImpliedVolatility', 'sellTotalVolume', 'sellTotalTurnover',
            'sellTotalNetPurchases', 'sellTotalOpenInterest', 'sellTurnoverChange', 
            'sellImpliedVolatility', 'maxPain'
        ]
        
        for field in summary_fields:
            if field in data:
                summary[field] = data[field]
            else:
                summary[field] = None
        
        return summary
    
    def _extract_detailed_data(self, data_list: List, option_type: str) -> List[Dict]:
        """提取详细的期权数据"""
        detailed_data = []
        
        for item in data_list:
            if isinstance(item, dict):
                record = {
                    'option_type': option_type,
                    'type_code': item.get('typeCode'),
                    'volume': item.get('volume'),
                    'turnover': item.get('turnover'),
                    'net_purchases': item.get('netPurchases'),
                    'open_interest': item.get('openInterest'),
                    'open_interest_delta': item.get('openInterestDelta'),
                    'implied_volatility': item.get('impliedVolatility'),
                    'max_pain': item.get('maxPain')
                }
                detailed_data.append(record)
        
        return detailed_data
    
    def _process_batch_data(self, data: List) -> pd.DataFrame:
        """处理批量数据"""
        if not data:
            return pd.DataFrame()
        
        all_processed_data = []
        
        for item in data:
            if isinstance(item, dict):
                # 处理单个数据项
                processed_df = self._process_option_data(item)
                if not processed_df.empty:
                    all_processed_data.append(processed_df)
        
        if all_processed_data:
            # 合并所有DataFrame
            final_df = pd.concat(all_processed_data, ignore_index=True)
            return final_df
        else:
            self.logger.warning("批量处理未生成有效数据")
            return pd.DataFrame()
    
    def save_to_csv(self, df: pd.DataFrame, filename: str = None) -> str:
        """
        保存数据到CSV文件
        
        Args:
            df: DataFrame数据
            filename: 文件名
            
        Returns:
            保存的文件路径
        """
        if df is None or df.empty:
            self.logger.warning("无数据可保存")
            return ""
        
        # 生成文件名
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"option_data_{timestamp}.csv"
        elif not filename.endswith('.csv'):
            filename += '.csv'
        
        # 确保目录存在
        os.makedirs(settings.PROCESSED_DATA_PATH, exist_ok=True)
        filepath = os.path.join(settings.PROCESSED_DATA_PATH, filename)
        
        try:
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            self.logger.info(f"处理后的数据已保存到: {filepath}")
            return filepath
        except Exception as e:
            self.logger.error(f"保存文件失败: {e}")
            return ""
    
    def save_to_excel(self, df: pd.DataFrame, filename: str = None) -> str:
        """
        保存数据到Excel文件
        """
        if df is None or df.empty:
            self.logger.warning("无数据可保存")
            return ""
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"option_data_{timestamp}.xlsx"
        elif not filename.endswith('.xlsx'):
            filename += '.xlsx'
        
        os.makedirs(settings.PROCESSED_DATA_PATH, exist_ok=True)
        filepath = os.path.join(settings.PROCESSED_DATA_PATH, filename)
        
        try:
            df.to_excel(filepath, index=False)
            self.logger.info(f"处理后的数据已保存到: {filepath}")
            return filepath
        except Exception as e:
            self.logger.error(f"保存Excel文件失败: {e}")
            return ""
    
    def get_data_info(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        获取数据基本信息
        
        Args:
            df: DataFrame数据
            
        Returns:
            数据信息字典
        """
        if df is None or df.empty:
            return {}
        
        info = {
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": list(df.columns),
            "memory_usage": df.memory_usage(deep=True).sum(),
            "data_types": df.dtypes.to_dict(),
            "sample_data": df.head(3).to_dict('records')
        }
        
        # 添加期权特定统计
        if 'option_type' in df.columns:
            info['option_type_counts'] = df['option_type'].value_counts().to_dict()
        if 'type_code' in df.columns:
            info['unique_strike_prices'] = df['type_code'].nunique()
        
        return info
    
    def analyze_option_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        分析期权数据
        
        Args:
            df: 期权DataFrame数据
            
        Returns:
            分析结果字典
        """
        if df is None or df.empty:
            return {}
        
        analysis = {}
        
        # 基本统计
        analysis['total_records'] = len(df)
        analysis['unique_strikes'] = df['type_code'].nunique() if 'type_code' in df.columns else 0
        
        # 按期权类型分析
        if 'option_type' in df.columns:
            for option_type in df['option_type'].unique():
                type_data = df[df['option_type'] == option_type]
                analysis[f'{option_type}_records'] = len(type_data)
                analysis[f'{option_type}_total_volume'] = type_data['volume'].sum() if 'volume' in type_data.columns else 0
                analysis[f'{option_type}_total_turnover'] = type_data['turnover'].sum() if 'turnover' in type_data.columns else 0
        
        return analysis