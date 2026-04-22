"""数据采集器"""
from .base import BaseCollector
from .efinance_collector import EFinanceCollector
from .akshare_collector import AKShareCollector

__all__ = ["BaseCollector", "EFinanceCollector", "AKShareCollector"]
