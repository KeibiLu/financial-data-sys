USE option_data;

-- 插入标的物基础数据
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