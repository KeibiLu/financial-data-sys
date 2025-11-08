-- 🗃️ 修复的数据库表结构 - 扩大数值字段范围

USE financial_data;

-- 📈 修复期权汇总数据表
ALTER TABLE option_summary 
MODIFY max_pain DECIMAL(20,4) COMMENT '最大痛点',
MODIFY buy_total_turnover DECIMAL(30,4) COMMENT '买入总成交额',
MODIFY sell_total_turnover DECIMAL(30,4) COMMENT '卖出总成交额',
MODIFY buy_turnover_change DECIMAL(30,4) COMMENT '买入成交额变化',
MODIFY sell_turnover_change DECIMAL(30,4) COMMENT '卖出成交额变化';

-- 📋 修复期权详细数据表
ALTER TABLE option_details 
MODIFY max_pain DECIMAL(20,4) COMMENT '最大痛点',
MODIFY turnover DECIMAL(30,4) COMMENT '成交额';

-- 🔍 验证修改
SELECT 
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE,
    NUMERIC_PRECISION,
    NUMERIC_SCALE
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'financial_data' 
AND TABLE_NAME IN ('option_summary', 'option_details')
AND COLUMN_NAME LIKE '%pain%' OR COLUMN_NAME LIKE '%turnover%'
ORDER BY TABLE_NAME, COLUMN_NAME;