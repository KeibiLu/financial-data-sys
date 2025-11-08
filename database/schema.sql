-- 🗃️ 创建数据库
CREATE DATABASE IF NOT EXISTS financial_data CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE financial_data;

-- 📊 1. 标的物基本信息表
CREATE TABLE IF NOT EXISTS underlying_assets (
    asset_code VARCHAR(20) PRIMARY KEY COMMENT '标的代码',
    asset_name VARCHAR(100) NOT NULL COMMENT '标的名称',
    asset_type ENUM('ETF', 'INDEX') NOT NULL COMMENT '标的类型',
    exchange VARCHAR(10) COMMENT '交易所',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_asset_type (asset_type),
    INDEX idx_exchange (exchange)
) COMMENT '标的物基本信息表';

-- 📈 2. 期权汇总数据表
CREATE TABLE IF NOT EXISTS option_summary (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    trade_date DATE NOT NULL COMMENT '交易日期',
    asset_code VARCHAR(20) NOT NULL COMMENT '标的代码',
    expiry_month VARCHAR(20) NOT NULL COMMENT '到期月份',
    
    -- 买入汇总数据
    buy_total_volume BIGINT COMMENT '买入总成交量',
    buy_total_turnover DECIMAL(20, 4) COMMENT '买入总成交额',
    buy_total_net_purchases BIGINT COMMENT '买入总净买入',
    buy_total_open_interest BIGINT COMMENT '买入总持仓量',
    buy_turnover_change DECIMAL(20, 4) COMMENT '买入成交额变化',
    buy_implied_volatility DECIMAL(10, 6) COMMENT '买入隐含波动率',
    
    -- 卖出汇总数据
    sell_total_volume BIGINT COMMENT '卖出总成交量',
    sell_total_turnover DECIMAL(20, 4) COMMENT '卖出总成交额',
    sell_total_net_purchases BIGINT COMMENT '卖出总净买入',
    sell_total_open_interest BIGINT COMMENT '卖出总持仓量',
    sell_turnover_change DECIMAL(20, 4) COMMENT '卖出成交额变化',
    sell_implied_volatility DECIMAL(10, 6) COMMENT '卖出隐含波动率',
    
    -- 其他数据
    max_pain DECIMAL(10, 4) COMMENT '最大痛点',
    
    -- 数据有效性标志
    has_valid_data BOOLEAN DEFAULT TRUE COMMENT '是否有有效数据',
    
    -- 元数据
    raw_data_file VARCHAR(500) COMMENT '原始数据文件路径',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    UNIQUE KEY uk_trade_date_asset_expiry (trade_date, asset_code, expiry_month),
    INDEX idx_trade_date (trade_date),
    INDEX idx_asset_code (asset_code),
    INDEX idx_expiry_month (expiry_month),
    INDEX idx_has_valid_data (has_valid_data)
) COMMENT '期权汇总数据表';

-- 📋 3. 期权详细数据表
CREATE TABLE IF NOT EXISTS option_details (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    trade_date DATE NOT NULL COMMENT '交易日期',
    asset_code VARCHAR(20) NOT NULL COMMENT '标的代码',
    expiry_month VARCHAR(20) NOT NULL COMMENT '到期月份',
    option_type ENUM('buy', 'sell') NOT NULL COMMENT '期权类型',
    
    -- 期权合约数据（根据实际JSON结构调整）
    type_code DECIMAL(10, 4) COMMENT '行权价', -- ⚠️ 改为可为空，因为可能为null
    volume BIGINT COMMENT '成交量',
    turnover DECIMAL(20, 4) COMMENT '成交额',
    net_purchases BIGINT COMMENT '净买入',
    open_interest BIGINT COMMENT '持仓量',
    open_interest_delta BIGINT COMMENT '持仓量变化',
    implied_volatility DECIMAL(10, 6) COMMENT '隐含波动率',
    max_pain DECIMAL(10, 4) COMMENT '最大痛点',
    
    -- 数据有效性标志
    has_valid_data BOOLEAN DEFAULT TRUE COMMENT '是否有有效数据',
    
    -- 元数据
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE KEY uk_trade_asset_expiry_type_strike (trade_date, asset_code, expiry_month, option_type, type_code),
    INDEX idx_trade_date (trade_date),
    INDEX idx_asset_code (asset_code),
    INDEX idx_expiry_month (expiry_month),
    INDEX idx_option_type (option_type),
    INDEX idx_type_code (type_code),
    INDEX idx_has_valid_data (has_valid_data)
) COMMENT '期权详细数据表';

-- 📝 4. 数据导入日志表
CREATE TABLE IF NOT EXISTS data_import_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    file_path VARCHAR(500) NOT NULL COMMENT '文件路径',
    file_name VARCHAR(255) NOT NULL COMMENT '文件名',
    trade_date DATE COMMENT '交易日期',
    asset_code VARCHAR(20) COMMENT '标的代码',
    expiry_month VARCHAR(20) COMMENT '到期月份',
    record_count INT DEFAULT 0 COMMENT '导入记录数',
    valid_record_count INT DEFAULT 0 COMMENT '有效记录数',
    status ENUM('pending', 'success', 'failed', 'empty_data') DEFAULT 'pending' COMMENT '导入状态',
    error_message TEXT COMMENT '错误信息',
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '开始时间',
    finished_at TIMESTAMP NULL COMMENT '完成时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_file_path (file_path(100)),
    INDEX idx_trade_date (trade_date),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) COMMENT '数据导入日志表';

-- 👤 创建专用数据库用户
CREATE USER IF NOT EXISTS 'financial_user'@'localhost' IDENTIFIED BY 'financial_password_123';
GRANT ALL PRIVILEGES ON financial_data.* TO 'financial_user'@'localhost';
FLUSH PRIVILEGES;

-- 🎯 初始化标的物数据
INSERT IGNORE INTO underlying_assets (asset_code, asset_name, asset_type, exchange) VALUES
('510050', '上证50ETF', 'ETF', 'SH'),
('510300', '沪深300ETF(沪)', 'ETF', 'SH'),
('510500', '中证500ETF(沪)', 'ETF', 'SH'),
('588000', '科创50ETF', 'ETF', 'SH'),
('588080', '科创50ETF易方达', 'ETF', 'SH'),
('159901', '深证100ETF', 'ETF', 'SZ'),
('159915', '创业板ETF', 'ETF', 'SZ'),
('159919', '沪深300ETF(深)', 'ETF', 'SZ'),
('159922', '中证500ETF(深)', 'ETF', 'SZ'),
('000016', '上证50指数', 'INDEX', 'SH'),
('000300', '沪深300指数', 'INDEX', 'SH'),
('000852', '中证1000指数', 'INDEX', 'SH');

-- 🔍 显示创建结果
SELECT '✅ 数据库和表结构创建完成!' as message;
SHOW TABLES;