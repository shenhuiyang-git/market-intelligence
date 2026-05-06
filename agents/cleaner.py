"""
清洗 Agent - 数据清洗与去重

功能:
1. 内容去重 (哈希/语义相似度)
2. 数据清洗 (HTML移除、格式标准化)
3. 质量过滤 (长度、完整性)
"""

import re
import hashlib
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
from dataclasses import dataclass


@dataclass
class CleaningStats:
    """清洗统计"""
    total_input: int = 0
    duplicates_removed: int = 0
    low_quality_removed: int = 0
    total_output: int = 0
    processing_time_ms: float = 0


class ContentCleaner:
    """内容清洗器"""
    
    @staticmethod
    def remove_html(text: str) -> str:
        """移除 HTML 标签"""
        clean = re.compile(r'<[^>]+>')
        return clean.sub('', text)
    
    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """规范化空白字符"""
        # 多个空格变单个
        text = re.sub(r' +', ' ', text)
        # 多个换行变两个
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()
    
    @staticmethod
    def remove_emoji(text: str) -> str:
        """移除表情符号"""
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"
            "\U0001F300-\U0001F5FF"
            "\U0001F680-\U0001F6FF"
            "\U0001F700-\U0001F77F"
            "\U0001F780-\U0001F7FF"
            "\U0001F800-\U0001F8FF"
            "\U0001F900-\U0001F9FF"
            "\U0001FA00-\U0001FA6F"
            "\U0001FA70-\U0001FAFF"
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "]+",
            flags=re.UNICODE
        )
        return emoji_pattern.sub('', text)
    
    @staticmethod
    def clean_text(text: str, remove_html: bool = True, remove_emoji: bool = False) -> str:
        """完整清洗流程"""
        if not text:
            return ""
        
        if remove_html:
            text = ContentCleaner.remove_html(text)
        
        if remove_emoji:
            text = ContentCleaner.remove_emoji(text)
        
        text = ContentCleaner.normalize_whitespace(text)
        
        return text


class Deduplicator:
    """去重器"""
    
    def __init__(self, method: str = "content_hash"):
        """
        Args:
            method: 去重方法
                - content_hash: 内容哈希
                - title_hash: 标题哈希
                - semantic: 语义相似度 (需要向量模型)
        """
        self.method = method
        self.seen_hashes: Set[str] = set()
        self.hash_history: List[Dict[str, Any]] = []
    
    def compute_hash(self, item: Dict[str, Any]) -> str:
        """计算哈希值"""
        if self.method == "title_hash":
            content = item.get("title", "")
        else:  # content_hash
            content = f"{item.get('title', '')}{item.get('content', '')}"
        
        return hashlib.md5(content.encode()).hexdigest()
    
    def is_duplicate(self, item: Dict[str, Any]) -> bool:
        """判断是否重复"""
        item_hash = self.compute_hash(item)
        
        if item_hash in self.seen_hashes:
            return True
        
        self.seen_hashes.add(item_hash)
        self.hash_history.append({
            "hash": item_hash,
            "title": item.get("title", ""),
            "timestamp": datetime.now().isoformat()
        })
        
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "total_hashes": len(self.seen_hashes),
            "method": self.method
        }


class QualityFilter:
    """质量过滤器"""
    
    def __init__(
        self,
        min_length: int = 20,
        min_title_length: int = 5,
        require_url: bool = False
    ):
        self.min_length = min_length
        self.min_title_length = min_title_length
        self.require_url = require_url
    
    def is_valid(self, item: Dict[str, Any]) -> tuple[bool, str]:
        """
        检查数据质量
        
        Returns:
            (是否有效, 原因)
        """
        # 检查标题
        title = item.get("title", "")
        if len(title) < self.min_title_length:
            return False, f"标题过短: {len(title)} < {self.min_title_length}"
        
        # 检查内容
        content = item.get("content", "")
        if len(content) < self.min_length:
            return False, f"内容过短: {len(content)} < {self.min_length}"
        
        # 检查 URL
        if self.require_url and not item.get("url"):
            return False, "缺少 URL"
        
        return True, "通过"
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "min_length": self.min_length,
            "min_title_length": self.min_title_length,
            "require_url": self.require_url
        }


class CleanerAgent:
    """
    清洗 Agent
    
    执行完整的数据清洗流程
    """
    
    def __init__(
        self,
        dedup_method: str = "content_hash",
        min_length: int = 20,
        remove_html: bool = True,
        remove_emoji: bool = False
    ):
        self.cleaner = ContentCleaner()
        self.deduplicator = Deduplicator(method=dedup_method)
        self.quality_filter = QualityFilter(min_length=min_length)
        
        self.remove_html = remove_html
        self.remove_emoji = remove_emoji
        
        self.stats_history: List[CleaningStats] = []
    
    def clean(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        执行清洗流程
        
        Args:
            items: 原始数据列表
        
        Returns:
            清洗后的数据列表
        """
        start_time = datetime.now()
        stats = CleaningStats(total_input=len(items))
        
        cleaned_items: List[Dict[str, Any]] = []
        
        print(f"\n[清洗Agent] 开始清洗 {len(items)} 条数据...")
        
        for item in items:
            # 1. 内容清洗
            if "title" in item:
                item["title"] = self.cleaner.clean_text(
                    item["title"],
                    remove_html=self.remove_html,
                    remove_emoji=self.remove_emoji
                )
            
            if "content" in item:
                item["content"] = self.cleaner.clean_text(
                    item["content"],
                    remove_html=self.remove_html,
                    remove_emoji=self.remove_emoji
                )
            
            # 2. 去重
            if self.deduplicator.is_duplicate(item):
                stats.duplicates_removed += 1
                continue
            
            # 3. 质量过滤
            is_valid, reason = self.quality_filter.is_valid(item)
            if not is_valid:
                stats.low_quality_removed += 1
                continue
            
            # 4. 标准化字段
            item["cleaned_at"] = datetime.now().isoformat()
            
            cleaned_items.append(item)
        
        # 统计
        stats.total_output = len(cleaned_items)
        stats.processing_time_ms = (datetime.now() - start_time).total_seconds() * 1000
        self.stats_history.append(stats)
        
        print(f"[清洗Agent] 完成: 去重 {stats.duplicates_removed} 条, "
              f"过滤 {stats.low_quality_removed} 条, "
              f"保留 {stats.total_output} 条")
        
        return cleaned_items
    
    def get_stats(self) -> Dict[str, Any]:
        """获取清洗统计"""
        if not self.stats_history:
            return {"message": "暂无清洗记录"}
        
        latest = self.stats_history[-1]
        return {
            "latest_run": {
                "input": latest.total_input,
                "output": latest.total_output,
                "duplicates_removed": latest.duplicates_removed,
                "low_quality_removed": latest.low_quality_removed,
                "processing_time_ms": round(latest.processing_time_ms, 2)
            },
            "deduplicator": self.deduplicator.get_stats(),
            "quality_filter": self.quality_filter.get_stats()
        }
    
    def reset(self):
        """重置状态 (清空去重缓存)"""
        self.deduplicator.seen_hashes.clear()
        self.deduplicator.hash_history.clear()


# Demo 测试
def test_cleaner():
    """测试清洗"""
    cleaner = CleanerAgent()
    
    # 模拟数据
    items = [
        {
            "title": "  竞品A发布新版本  ",
            "content": "<p>竞品A今日发布v3.0版本，新增AI功能</p>",
            "url": "https://example.com/1"
        },
        {
            "title": "竞品A发布新版本",  # 重复
            "content": "竞品A今日发布v3.0版本，新增AI功能",
            "url": "https://example.com/2"
        },
        {
            "title": "短",
            "content": "内容太短",
            "url": "https://example.com/3"
        },
        {
            "title": "正常内容",
            "content": "这是一条正常的内容，长度足够进行质量检查",
            "url": "https://example.com/4"
        }
    ]
    
    cleaned = cleaner.clean(items)
    
    print("\n清洗结果:")
    for item in cleaned:
        print(f"  - {item['title']}")
    
    print("\n统计信息:")
    import json
    print(json.dumps(cleaner.get_stats(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    test_cleaner()
