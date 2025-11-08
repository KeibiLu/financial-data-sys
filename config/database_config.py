"""
数据库配置 - financial_data 数据库
⚠️ 注意：以下配置需要根据你的MySQL设置进行自定义
"""

# ⚠️ 【必须自定义】MySQL数据库配置
DATABASE_CONFIG = {
    'host': 'localhost',           # ⚠️ MySQL服务器地址
    'port': 3306,                  # ⚠️ MySQL端口
    'user': 'financial_user',      # ⚠️ 数据库用户名
    'password': '123456789',  # ⚠️ 数据库密码（必须修改！）
    'database': 'financial_data',  # ⚠️ 数据库名称
    'charset': 'utf8mb4',
    'autocommit': True,
    'pool_name': 'financial_pool', # 连接池名称
    'pool_size': 5,                # ⚠️ 连接池大小（mysql-connector-python 支持）
    # 注意：mysql-connector-python 不支持 pool_recycle 参数
}

# ⚠️ 【可选自定义】数据导入配置
IMPORT_CONFIG = {
    'batch_size': 500,             # ⚠️ 批量插入大小（减少以避免内存问题）
    'max_retries': 3,              # ⚠️ 最大重试次数
    'retry_delay': 5,              # ⚠️ 重试延迟(秒)
    'skip_duplicates': True        # ⚠️ 是否跳过重复记录
}

# ⚠️ 【可选自定义】备份配置
BACKUP_CONFIG = {
    'backup_path': 'data/backups', # ⚠️ 备份文件保存路径
    'keep_days': 30,               # ⚠️ 备份文件保留天数
    'auto_backup': False           # ⚠️ 是否自动备份（测试时建议关闭）
}