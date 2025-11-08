"""
JSON数据导入器 - 支持空数据处理
"""

import json
import os
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import re

from src.database_manager import DatabaseManager
from src.utils import get_target_name


class DataImporter:
    """数据导入器 - 增强版，支持空数据检测"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.logger = logging.getLogger(__name__)
    


    def parse_filename(self, filename: str) -> Dict[str, str]:
        """解析文件名获取元数据 - 修复版本"""
    
        # 尝试新格式匹配 (8位日期-6位代码-4位月份)
        pattern_new = r'(\d{8})-(\d{6})-(\d{4})\.json'
        match_new = re.match(pattern_new, filename)
    
        if match_new:
            date_str = match_new.group(1)
            asset_code = match_new.group(2)
            expiry_month = match_new.group(3)

            # 格式化日期
            trade_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"

            # 格式化到期月份 (4位数字转年月格式)
            expiry_month_formatted = f"{expiry_month[:4]}年{int(expiry_month[4:])}月"

            return {
                'trade_date': trade_date,
                'asset_code': asset_code,
                'expiry_month': expiry_month_formatted
            }

        # 尝试旧格式匹配 (8位日期-6位代码-6位月份)
        pattern_old = r'(\d{8})-(\d{6})-(\d{6})\.json'
        match_old = re.match(pattern_old, filename)

        if match_old:
            date_str = match_old.group(1)
            asset_code = match_old.group(2)
            expiry_month = match_old.group(3)

            # 格式化日期
            trade_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"

            # 格式化到期月份 (6位数字转年月格式)
            expiry_month_formatted = f"{expiry_month[:4]}年{int(expiry_month[4:6])}月"

            return {
                'trade_date': trade_date,
                'asset_code': asset_code,
                'expiry_month': expiry_month_formatted
            }

        # 如果都不匹配，尝试通用匹配
        pattern_generic = r'(\d{8})-(\d+)-(\d+)\.json'
        match_generic = re.match(pattern_generic, filename)

        if match_generic:
            date_str = match_generic.group(1)
            asset_code = match_generic.group(2)
            expiry_digits = match_generic.group(3)

            # 格式化日期
            trade_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"

            # 智能解析到期月份
            if len(expiry_digits) == 4:
                # 4位数字: YYYYMM
                expiry_month_formatted = f"{expiry_digits[:4]}年{int(expiry_digits[4:])}月"
            elif len(expiry_digits) == 6:
                # 6位数字: YYYYMM
                expiry_month_formatted = f"{expiry_digits[:4]}年{int(expiry_digits[4:6])}月"
            else:
                # 其他格式，直接使用
                expiry_month_formatted = f"{expiry_digits}月"

            return {
                'trade_date': trade_date,
                'asset_code': asset_code,
                'expiry_month': expiry_month_formatted
            }

        self.logger.warning(f"文件名格式不匹配: {filename}")
        self.logger.info(f"💡 期望格式: YYYYMMDD-CODE-YYYYMM.json 或 YYYYMMDD-CODE-YYYYMMDD.json")
        return {}
    
    def load_json_data(self, file_path: str) -> Optional[Dict]:
        """加载JSON数据"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"加载JSON文件失败 {file_path}: {e}")
            return None
    
    def is_empty_data(self, data: Dict) -> bool:
        """
        检查数据是否为空（所有字段都为null）
        
        Args:
            data: JSON数据字典
            
        Returns:
            bool: 是否为空数据
        """
        try:
            data_section = data.get('data', {})
            
            # 检查汇总字段是否全部为null
            summary_fields = [
                'buyTotalVolume', 'buyTotalTurnover', 'buyTotalNetPurchases',
                'sellTotalVolume', 'sellTotalTurnover', 'sellTotalNetPurchases',
                'maxPain'
            ]
            
            # 如果所有汇总字段都是null，认为是空数据
            all_summary_null = all(data_section.get(field) is None for field in summary_fields)
            
            if all_summary_null:
                return True
            
            # 检查buy和sell数组是否只有空数据
            buy_data = data_section.get('buy', [])
            sell_data = data_section.get('sell', [])
            
            # 如果buy和sell数组都只有空记录，认为是空数据
            if buy_data and sell_data:
                first_buy = buy_data[0]
                first_sell = sell_data[0]
                
                buy_all_null = all(first_buy.get(field) is None for field in [
                    'typeCode', 'volume', 'turnover', 'netPurchases'
                ])
                sell_all_null = all(first_sell.get(field) is None for field in [
                    'typeCode', 'volume', 'turnover', 'netPurchases'
                ])
                
                if buy_all_null and sell_all_null:
                    return True
            
            return False
            
        except Exception as e:
            self.logger.warning(f"检查空数据时出错: {e}")
            return False
    
    def has_valid_detail_data(self, detail_item: Dict) -> bool:
        """
        检查详细数据项是否有有效数据
        
        Args:
            detail_item: 详细数据项
            
        Returns:
            bool: 是否有有效数据
        """
        if not detail_item:
            return False
        
        # 检查关键字段是否有非null值
        key_fields = ['typeCode', 'volume', 'turnover', 'netPurchases', 'openInterest']
        
        for field in key_fields:
            if detail_item.get(field) is not None:
                return True
        
        return False
    
    def transform_summary_data(self, raw_data: Dict, metadata: Dict) -> Optional[Dict]:
        """转换汇总数据"""
        try:
            data = raw_data.get('data', {})
            
            # 检查是否有有效数据
            has_valid_data = not self.is_empty_data(raw_data)
            
            summary = {
                'trade_date': metadata['trade_date'],
                'asset_code': metadata['asset_code'],
                'expiry_month': metadata['expiry_month'],
                
                # 买入汇总数据
                'buy_total_volume': data.get('buyTotalVolume'),
                'buy_total_turnover': data.get('buyTotalTurnover'),
                'buy_total_net_purchases': data.get('buyTotalNetPurchases'),
                'buy_total_open_interest': data.get('buyTotalOpenInterest'),
                'buy_turnover_change': data.get('buyTurnoverChange'),
                'buy_implied_volatility': data.get('buyImpliedVolatility'),
                
                # 卖出汇总数据
                'sell_total_volume': data.get('sellTotalVolume'),
                'sell_total_turnover': data.get('sellTotalTurnover'),
                'sell_total_net_purchases': data.get('sellTotalNetPurchases'),
                'sell_total_open_interest': data.get('sellTotalOpenInterest'),
                'sell_turnover_change': data.get('sellTurnoverChange'),
                'sell_implied_volatility': data.get('sellImpliedVolatility'),
                
                # 其他数据
                'max_pain': data.get('maxPain'),
                
                # 数据有效性标志
                'has_valid_data': has_valid_data,
                
                # 元数据
                'raw_data_file': metadata.get('file_path', '')
            }
            
            # 清理None值，但保留has_valid_data
            summary = {k: v for k, v in summary.items() if k == 'has_valid_data' or v is not None}
            
            return summary
            
        except Exception as e:
            self.logger.error(f"转换汇总数据失败: {e}")
            return None
    
    def transform_detail_data(self, raw_data: Dict, metadata: Dict) -> List[Dict]:
        """转换详细数据 - 过滤空数据"""
        detail_records = []
        data = raw_data.get('data', {})
        
        try:
            # 检查整体数据是否为空
            is_empty = self.is_empty_data(raw_data)
            
            # 处理买入期权数据
            buy_data = data.get('buy', [])
            for item in buy_data:
                # 检查单个数据项是否有效
                has_valid_item_data = not is_empty and self.has_valid_detail_data(item)
                
                record = self._transform_detail_item(item, metadata, 'buy', has_valid_item_data)
                if record:
                    detail_records.append(record)
            
            # 处理卖出期权数据
            sell_data = data.get('sell', [])
            for item in sell_data:
                # 检查单个数据项是否有效
                has_valid_item_data = not is_empty and self.has_valid_detail_data(item)
                
                record = self._transform_detail_item(item, metadata, 'sell', has_valid_item_data)
                if record:
                    detail_records.append(record)
                    
        except Exception as e:
            self.logger.error(f"转换详细数据失败: {e}")
        
        return detail_records
    
    def _transform_detail_item(self, item: Dict, metadata: Dict, option_type: str, has_valid_data: bool) -> Optional[Dict]:
        """转换单个详细数据项"""
        try:
            record = {
                'trade_date': metadata['trade_date'],
                'asset_code': metadata['asset_code'],
                'expiry_month': metadata['expiry_month'],
                'option_type': option_type,
                
                # 期权合约数据（允许为null）
                'type_code': item.get('typeCode'),  # ⚠️ 可能为null
                'volume': item.get('volume'),
                'turnover': item.get('turnover'),
                'net_purchases': item.get('netPurchases'),
                'open_interest': item.get('openInterest'),
                'open_interest_delta': item.get('openInterestDelta'),
                'implied_volatility': item.get('impliedVolatility'),
                'max_pain': item.get('maxPain'),
                
                # 数据有效性标志
                'has_valid_data': has_valid_data
            }
            
            # 对于空数据，我们仍然保存记录，但标记为无效
            # 这样可以在数据库中区分"没有数据"和"数据为空"的情况
            
            return record
            
        except Exception as e:
            self.logger.error(f"转换详细数据项失败: {e}")
            return None
    
    def import_single_file(self, file_path: str) -> bool:
        """导入单个文件"""
        # 检查文件是否已经导入
        if self.db_manager.check_file_imported(file_path):
            self.logger.info(f"文件已导入，跳过: {file_path}")
            return True
        
        # 记录导入开始
        self.db_manager.log_import_status(file_path, 'pending')
        
        try:
            # 解析文件名获取元数据
            filename = os.path.basename(file_path)
            metadata = self.parse_filename(filename)
            metadata['file_path'] = file_path
            
            if not metadata:
                self.db_manager.log_import_status(
                    file_path, 'failed', 
                    error_message="文件名格式错误"
                )
                return False
            
            # 加载JSON数据
            raw_data = self.load_json_data(file_path)
            if not raw_data:
                self.db_manager.log_import_status(
                    file_path, 'failed',
                    error_message="JSON文件加载失败"
                )
                return False
            
            # 检查API响应是否成功
            if raw_data.get('retHead') != 0:
                self.db_manager.log_import_status(
                    file_path, 'failed',
                    error_message=f"API响应错误: {raw_data.get('message')}"
                )
                return False
            
            # 检查是否为空数据
            is_empty_data = self.is_empty_data(raw_data)
            if is_empty_data:
                self.logger.info(f"检测到空数据文件: {filename}")
                
                # 记录空数据状态
                self.db_manager.log_import_status(
                    file_path, 'empty_data', 0, 0,
                    trade_date=metadata['trade_date'],
                    asset_code=metadata['asset_code'],
                    expiry_month=metadata['expiry_month']
                )
                return True
            
            # 转换和导入数据
            total_records = 0
            valid_records = 0
            
            # 导入汇总数据
            summary_data = self.transform_summary_data(raw_data, metadata)
            if summary_data:
                inserted = self.db_manager.batch_insert('option_summary', [summary_data])
                total_records += inserted
                if summary_data.get('has_valid_data', True):
                    valid_records += inserted
            
            # 导入详细数据
            detail_data = self.transform_detail_data(raw_data, metadata)
            if detail_data:
                inserted = self.db_manager.batch_insert('option_details', detail_data)
                total_records += inserted
                # 计算有效记录数
                valid_records += sum(1 for record in detail_data if record.get('has_valid_data', True))
            
            # 记录导入成功
            self.db_manager.log_import_status(
                file_path, 'success', total_records, valid_records,
                trade_date=metadata['trade_date'],
                asset_code=metadata['asset_code'],
                expiry_month=metadata['expiry_month']
            )
            
            self.logger.info(f"成功导入文件: {filename}, 总记录数: {total_records}, 有效记录数: {valid_records}")
            return True
            
        except Exception as e:
            error_msg = f"导入文件失败: {str(e)}"
            self.logger.error(error_msg)
            self.db_manager.log_import_status(
                file_path, 'failed', 
                error_message=error_msg
            )
            return False
    
    def import_directory(self, directory_path: str, recursive: bool = True) -> Dict[str, Any]:
        """导入整个目录的数据"""
        stats = {
            'total_files': 0,
            'success_files': 0,
            'failed_files': 0,
            'empty_files': 0,
            'total_records': 0,
            'valid_records': 0
        }
        
        self.logger.info(f"📁 开始导入目录: {directory_path}")
        if recursive:
            self.logger.info("🔍 递归处理子目录")
        
        # 遍历目录
        for root, dirs, files in os.walk(directory_path):
            json_files = [f for f in files if f.endswith('.json')]
            
            for file in json_files:
                file_path = os.path.join(root, file)
                stats['total_files'] += 1
                
                # 显示进度
                if stats['total_files'] % 10 == 0:
                    self.logger.info(f"📊 导入进度: {stats['total_files']} 文件")
                
                success = self.import_single_file(file_path)
                if success:
                    # 检查导入日志获取更详细的信息
                    try:
                        connection = self.db_manager.get_connection()
                        cursor = connection.cursor(dictionary=True)
                        cursor.execute(
                            "SELECT status, record_count, valid_record_count FROM data_import_logs WHERE file_path = %s ORDER BY created_at DESC LIMIT 1",
                            (file_path,)
                        )
                        log_info = cursor.fetchone()
                        cursor.close()
                        connection.close()
                        
                        if log_info:
                            if log_info['status'] == 'success':
                                stats['success_files'] += 1
                                stats['total_records'] += log_info['record_count'] or 0
                                stats['valid_records'] += log_info['valid_record_count'] or 0
                            elif log_info['status'] == 'empty_data':
                                stats['empty_files'] += 1
                    except Exception as e:
                        # 如果查询日志失败，默认认为是成功
                        stats['success_files'] += 1
                else:
                    stats['failed_files'] += 1
            
            # 如果不是递归，只处理第一层目录
            if not recursive:
                break
        
        self.logger.info(f"✅ 目录导入完成: 成功 {stats['success_files']}/{stats['total_files']} 文件")
        self.logger.info(f"   空数据: {stats['empty_files']} 文件, 失败: {stats['failed_files']} 文件")
        self.logger.info(f"   总记录: {stats['total_records']}, 有效记录: {stats['valid_records']}")
        
        return stats