"""
数据库管理类 - 修复连接池问题
"""

import logging
import mysql.connector
from mysql.connector import Error, pooling
from typing import Dict, List, Optional, Any
import json
import os
from datetime import datetime

from config.database_config import DATABASE_CONFIG, IMPORT_CONFIG


class DatabaseManager:
    """数据库管理类 - 修复版本"""
    
    def __init__(self):
        self.config = DATABASE_CONFIG
        self.import_config = IMPORT_CONFIG
        self.connection_pool = None
        self.logger = logging.getLogger(__name__)
        self._setup_connection_pool()
    
    def _setup_connection_pool(self):
        """设置数据库连接池 - 修复版本"""
        try:
            # 创建连接池配置，移除不支持的参数
            pool_config = {
                'pool_name': self.config.get('pool_name', 'financial_pool'),
                'pool_size': self.config.get('pool_size', 5),
                'host': self.config['host'],
                'port': self.config['port'],
                'user': self.config['user'],
                'password': self.config['password'],
                'database': self.config['database'],
                'charset': self.config.get('charset', 'utf8mb4'),
                'autocommit': self.config.get('autocommit', True)
            }
            
            self.connection_pool = pooling.MySQLConnectionPool(**pool_config)
            self.logger.info("✅ 数据库连接池初始化成功")
        except Error as e:
            self.logger.error(f"❌ 数据库连接池初始化失败: {e}")
            # 如果连接池失败，回退到普通连接
            self.connection_pool = None
            self.logger.info("⚠️  使用普通连接模式")
    
    def get_connection(self):
        """从连接池获取连接，如果连接池不可用则创建新连接"""
        try:
            if self.connection_pool:
                return self.connection_pool.get_connection()
            else:
                # 连接池不可用，创建新连接
                return mysql.connector.connect(
                    host=self.config['host'],
                    port=self.config['port'],
                    user=self.config['user'],
                    password=self.config['password'],
                    database=self.config['database'],
                    charset=self.config.get('charset', 'utf8mb4'),
                    autocommit=self.config.get('autocommit', True)
                )
        except Error as e:
            self.logger.error(f"❌ 获取数据库连接失败: {e}")
            raise
    
    def execute_query(self, query: str, params: tuple = None, fetch: bool = False):
        """执行查询"""
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)
            
            cursor.execute(query, params or ())
            
            if fetch:
                result = cursor.fetchall()
                return result
            else:
                connection.commit()
                return cursor.rowcount
                
        except Error as e:
            self.logger.error(f"❌ 执行查询失败: {e}")
            self.logger.error(f"   查询: {query}")
            self.logger.error(f"   参数: {params}")
            if connection:
                connection.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def batch_insert(self, table: str, data: List[Dict], batch_size: int = None):
        """批量插入数据"""
        if not data:
            self.logger.info(f"⚠️  没有数据需要插入到 {table}")
            return 0
        
        batch_size = batch_size or self.import_config['batch_size']
        total_inserted = 0
        
        self.logger.info(f"📥 开始批量插入 {table}，数据量: {len(data)} 条，批次大小: {batch_size}")
        
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            inserted = self._insert_batch(table, batch)
            total_inserted += inserted
            
            if i + batch_size < len(data):
                self.logger.info(f"  进度: {min(i + batch_size, len(data))}/{len(data)}")
        
        self.logger.info(f"✅ 批量插入完成: {table}，成功插入 {total_inserted} 条记录")
        return total_inserted
    
    def _insert_batch(self, table: str, batch: List[Dict]):
        """插入单个批次"""
        if not batch:
            return 0
        
        # 构建插入语句
        columns = list(batch[0].keys())
        placeholders = ', '.join(['%s'] * len(columns))
        columns_str = ', '.join(columns)
        
        # 构建ON DUPLICATE KEY UPDATE子句
        update_columns = [col for col in columns if col != 'id']
        update_clause = ', '.join([f"{col}=VALUES({col})" for col in update_columns])
        
        query = f"""
        INSERT INTO {table} ({columns_str})
        VALUES ({placeholders})
        ON DUPLICATE KEY UPDATE {update_clause}
        """
        
        # 准备数据
        values = []
        for item in batch:
            row_values = []
            for col in columns:
                value = item.get(col)
                # 处理特殊值
                if value is None:
                    row_values.append(None)
                else:
                    row_values.append(value)
            values.append(tuple(row_values))
        
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            
            cursor.executemany(query, values)
            connection.commit()
            
            inserted_count = cursor.rowcount
            self.logger.debug(f"📝 批量插入 {table}: {inserted_count} 条记录")
            
            return inserted_count
            
        except Error as e:
            self.logger.error(f"❌ 批量插入失败: {e}")
            self.logger.error(f"   表: {table}")
            self.logger.error(f"   批次大小: {len(batch)}")
            if connection:
                connection.rollback()
            return 0
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def log_import_status(self, file_path: str, status: str, record_count: int = 0, 
                         valid_record_count: int = 0, error_message: str = None, 
                         trade_date: str = None, asset_code: str = None, expiry_month: str = None):
        """记录导入状态"""
        query = """
        INSERT INTO data_import_logs 
        (file_path, file_name, trade_date, asset_code, expiry_month, record_count, valid_record_count, status, error_message, finished_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        file_name = os.path.basename(file_path)
        finished_at = datetime.now() if status in ['success', 'failed', 'empty_data'] else None
        
        params = (file_path, file_name, trade_date, asset_code, expiry_month, 
                 record_count, valid_record_count, status, error_message, finished_at)
        
        try:
            self.execute_query(query, params)
            self.logger.info(f"📝 记录导入状态: {file_name} - {status}")
        except Error as e:
            self.logger.error(f"❌ 记录导入状态失败: {e}")
    
    def check_file_imported(self, file_path: str) -> bool:
        """检查文件是否已经导入"""
        query = """
        SELECT COUNT(*) as count 
        FROM data_import_logs 
        WHERE file_path = %s AND status IN ('success', 'empty_data')
        """
        
        try:
            result = self.execute_query(query, (file_path,), fetch=True)
            return result[0]['count'] > 0
        except Error as e:
            self.logger.error(f"❌ 检查文件导入状态失败: {e}")
            return False
    
    def get_import_statistics(self) -> Dict[str, Any]:
        """获取导入统计信息"""
        queries = {
            'total_files': "SELECT COUNT(*) as count FROM data_import_logs",
            'success_files': "SELECT COUNT(*) as count FROM data_import_logs WHERE status = 'success'",
            'failed_files': "SELECT COUNT(*) as count FROM data_import_logs WHERE status = 'failed'",
            'empty_files': "SELECT COUNT(*) as count FROM data_import_logs WHERE status = 'empty_data'",
            'total_summary_records': "SELECT COUNT(*) as count FROM option_summary",
            'total_detail_records': "SELECT COUNT(*) as count FROM option_details",
            'valid_summary_records': "SELECT COUNT(*) as count FROM option_summary WHERE has_valid_data = TRUE",
            'valid_detail_records': "SELECT COUNT(*) as count FROM option_details WHERE has_valid_data = TRUE",
            'date_range': "SELECT MIN(trade_date) as min_date, MAX(trade_date) as max_date FROM option_summary WHERE has_valid_data = TRUE",
            'asset_count': "SELECT COUNT(DISTINCT asset_code) as count FROM option_summary WHERE has_valid_data = TRUE"
        }
        
        stats = {}
        for key, query in queries.items():
            try:
                result = self.execute_query(query, fetch=True)
                if result and len(result) > 0:
                    stats[key] = result[0]['count'] if 'count' in result[0] else result[0]
                else:
                    stats[key] = 0
            except Error as e:
                self.logger.warning(f"⚠️ 获取统计信息失败 {key}: {e}")
                stats[key] = 0
        
        return stats
    
    def test_connection(self) -> bool:
        """测试数据库连接"""
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            cursor.close()
            connection.close()
            
            self.logger.info("✅ 数据库连接测试成功")
            return True
        except Error as e:
            self.logger.error(f"❌ 数据库连接测试失败: {e}")
            return False