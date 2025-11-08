"""
配置文件
"""

# API配置
API_BASE_URL = "https://cloud.pobo.net.cn:8111"
API_ENDPOINT = "/pbfundinfo/v0.0.1/backmanagement/queryOptionStatisticsInfo"

# 请求头配置
DEFAULT_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
    "Connection": "keep-alive",
    "Content-Type": "application/json",
    "Host": "cloud.pobo.net.cn:8111",
    "Origin": "https://plugin.huidian.net",
    "Referer": "https://plugin.huidian.net/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "cross-site",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 Edg/141.0.0.0",
    "sec-ch-ua": '"Microsoft Edge";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"'
}

# 爬虫配置
REQUEST_TIMEOUT = 30
RETRY_TIMES = 3
DELAY_BETWEEN_REQUESTS = 1  # 秒

# 完整标的代码配置
SUPPORTED_TARGETS = {
    "510050": "上证50ETF",
    "510300": "沪深300ETF(沪)",
    "510500": "中证500ETF(沪)", 
    "588000": "科创50ETF",
    "588080": "科创50ETF易方达",
    "159901": "深证100ETF",
    "159915": "创业板ETF",
    "159919": "沪深300ETF(深)",
    "159922": "中证500ETF(深)",
    "000016": "上证50指数",
    "000300": "沪深300指数",
    "000852": "中证1000指数"
}

# 标的分类（便于分组处理）
TARGET_CATEGORIES = {
    "etf_sh": ["510050", "510300", "510500", "588000", "588080"],  # 上海ETF
    "etf_sz": ["159901", "159915", "159919", "159922"],  # 深圳ETF
    "index": ["000016", "000300", "000852"]  # 指数
}

# 文件路径配置
DATA_SAVE_PATH = "data/"
RAW_DATA_PATH = "data/raw/"  # 原始数据存储路径
PROCESSED_DATA_PATH = "data/processed/"  # 处理后的数据存储路径
LOG_SAVE_PATH = "logs/"