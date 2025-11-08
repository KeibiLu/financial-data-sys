import unittest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.crawler import OptionCrawler
from src.data_processor import DataProcessor
from src.utils import validate_date


class TestOptionCrawler(unittest.TestCase):
    
    def setUp(self):
        self.crawler = OptionCrawler()
        self.processor = DataProcessor()
    
    def test_validate_date(self):
        self.assertTrue(validate_date("2025-02-11"))
        self.assertFalse(validate_date("2025-02-31"))
        self.assertFalse(validate_date("invalid-date"))
    
    def test_crawler_initialization(self):
        self.assertIsNotNone(self.crawler.headers)
        self.assertIsNotNone(self.crawler.base_url)
    
    # 可以添加更多测试用例...


if __name__ == '__main__':
    unittest.main()