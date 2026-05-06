"""
爬虫 Agent - 负责数据采集

支持多种数据源:
1. 网页爬取 (静态/动态)
2. RSS 订阅
3. API 接口
4. 社交媒体监控
"""

import asyncio
import json
import hashlib
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class SourceConfig:
    """数据源配置"""
    name: str
    type: str  # web, rss, api, social
    url: Optional[str] = None
    priority: int = 3
    enabled: bool = True


class BaseCrawler(ABC):
    """爬虫基类"""
    
    def __init__(self, config: SourceConfig):
        self.config = config
        self.status = "idle"
        self.last_crawl: Optional[datetime] = None
        self.error_count = 0
    
    @abstractmethod
    async def crawl(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """执行爬取"""
        pass
    
    def generate_id(self, content: str) -> str:
        """生成唯一ID"""
        return hashlib.md5(content.encode()).hexdigest()[:16]


class WebCrawler(BaseCrawler):
    """网页爬虫"""
    
    async def crawl(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """爬取网页内容"""
        self.status = "running"
        
        # Demo: 模拟爬取
        await asyncio.sleep(0.5)
        
        results = []
        for keyword in keywords[:2]:
            results.append({
                "id": self.generate_id(f"{keyword}{datetime.now()}"),
                "source": self.config.name,
                "type": "web",
                "keyword": keyword,
                "title": f"关于{keyword}的最新动态",
                "content": f"这是关于{keyword}的详细内容...",
                "url": f"{self.config.url}/news/{keyword}",
                "publish_time": datetime.now().isoformat(),
                "crawled_at": datetime.now().isoformat()
            })
        
        self.last_crawl = datetime.now()
        self.status = "idle"
        return results


class RSSCrawler(BaseCrawler):
    """RSS 订阅爬虫"""
    
    async def crawl(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """爬取 RSS 源"""
        self.status = "running"
        
        # Demo: 模拟 RSS 解析
        await asyncio.sleep(0.3)
        
        results = []
        for keyword in keywords[:1]:
            results.append({
                "id": self.generate_id(f"rss_{keyword}"),
                "source": self.config.name,
                "type": "rss",
                "keyword": keyword,
                "title": f"RSS订阅: {keyword}",
                "content": f"RSS内容: {keyword}相关更新",
                "url": f"{self.config.url}/feed/{keyword}",
                "publish_time": (datetime.now() - timedelta(hours=2)).isoformat(),
                "crawled_at": datetime.now().isoformat()
            })
        
        self.last_crawl = datetime.now()
        self.status = "idle"
        return results


class SocialCrawler(BaseCrawler):
    """社交媒体爬虫"""
    
    async def crawl(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """爬取社交媒体"""
        self.status = "running"
        
        # Demo: 模拟社交媒体监控
        await asyncio.sleep(0.4)
        
        results = []
        for keyword in keywords[:2]:
            results.append({
                "id": self.generate_id(f"social_{keyword}"),
                "source": self.config.name,
                "type": "social",
                "keyword": keyword,
                "title": f"用户讨论: {keyword}",
                "content": f"用户在{self.config.name}上讨论{keyword}...",
                "url": f"https://{self.config.name.lower()}.com/topic/{keyword}",
                "publish_time": datetime.now().isoformat(),
                "crawled_at": datetime.now().isoformat(),
                "engagement": {
                    "likes": 100,
                    "comments": 20,
                    "shares": 5
                }
            })
        
        self.last_crawl = datetime.now()
        self.status = "idle"
        return results


class CrawlerAgent:
    """
    爬虫 Agent
    
    管理多个爬虫实例，协调数据采集任务
    """
    
    def __init__(self):
        self.crawlers: Dict[str, BaseCrawler] = {}
        self.crawl_history: List[Dict[str, Any]] = []
        self._init_default_crawlers()
    
    def _init_default_crawlers(self):
        """初始化默认爬虫"""
        # 官网爬虫
        self.register_crawler(WebCrawler(SourceConfig(
            name="官网",
            type="web",
            priority=5
        )))
        
        # 微博爬虫
        self.register_crawler(SocialCrawler(SourceConfig(
            name="微博",
            type="social",
            priority=4
        )))
        
        # 知乎爬虫
        self.register_crawler(SocialCrawler(SourceConfig(
            name="知乎",
            type="social",
            priority=3
        )))
        
        # 小红书爬虫
        self.register_crawler(SocialCrawler(SourceConfig(
            name="小红书",
            type="social",
            priority=3
        )))
        
        # RSS 爬虫
        self.register_crawler(RSSCrawler(SourceConfig(
            name="新闻源",
            type="rss",
            priority=4
        )))
    
    def register_crawler(self, crawler: BaseCrawler):
        """注册爬虫"""
        self.crawlers[crawler.config.name] = crawler
    
    async def crawl_all(
        self, 
        competitors: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        对所有竞品执行全量爬取
        
        Args:
            competitors: 竞品配置列表
        
        Returns:
            所有爬取到的数据
        """
        all_results = []
        timestamp = datetime.now()
        
        print(f"\n[爬虫Agent] 开始爬取 {len(competitors)} 个竞品数据...")
        
        for competitor in competitors:
            name = competitor.get("name", "Unknown")
            keywords = competitor.get("keywords", [])
            sources = competitor.get("sources", list(self.crawlers.keys()))
            
            print(f"  → 爬取 {name} (关键词: {len(keywords)})")
            
            # 对每个数据源爬取
            for source_name in sources:
                if source_name not in self.crawlers:
                    continue
                
                crawler = self.crawlers[source_name]
                
                try:
                    results = await crawler.crawl(keywords)
                    
                    # 添加竞品信息
                    for result in results:
                        result["competitor"] = name
                        result["competitor_priority"] = competitor.get("priority", 3)
                    
                    all_results.extend(results)
                    print(f"    ✓ {source_name}: {len(results)} 条")
                    
                except Exception as e:
                    print(f"    ✗ {source_name}: 失败 - {str(e)}")
        
        # 记录爬取历史
        self.crawl_history.append({
            "timestamp": timestamp.isoformat(),
            "competitors_count": len(competitors),
            "results_count": len(all_results),
            "sources_used": list(self.crawlers.keys())
        })
        
        print(f"\n[爬虫Agent] 完成，共获取 {len(all_results)} 条数据")
        
        return all_results
    
    def get_status(self) -> Dict[str, Any]:
        """获取爬虫状态"""
        return {
            "total_crawlers": len(self.crawlers),
            "crawlers_status": {
                name: {
                    "status": crawler.status,
                    "last_crawl": crawler.last_crawl.isoformat() if crawler.last_crawl else None,
                    "error_count": crawler.error_count
                }
                for name, crawler in self.crawlers.items()
            },
            "crawl_history_count": len(self.crawl_history)
        }


# Demo 测试
async def test_crawler():
    """测试爬虫"""
    crawler_agent = CrawlerAgent()
    
    competitors = [
        {
            "name": "竞品A",
            "keywords": ["产品更新", "价格", "新功能"],
            "sources": ["官网", "微博"],
            "priority": 5
        },
        {
            "name": "竞品B",
            "keywords": ["活动", "促销"],
            "sources": ["小红书"],
            "priority": 4
        }
    ]
    
    results = await crawler_agent.crawl_all(competitors)
    
    print("\n爬取结果:")
    for item in results:
        print(f"  - [{item['source']}] {item['title']}")
    
    print("\n状态:")
    print(json.dumps(crawler_agent.get_status(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(test_crawler())
