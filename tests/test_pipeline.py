"""
竞品情报分析系统 - 测试用例
"""

import asyncio
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.crawler import CrawlerAgent
from agents.cleaner import CleanerAgent
from agents.analyzer import AnalyzerAgent
from agents.summarizer import SummarizerAgent


async def test_full_pipeline():
    """测试完整流程"""
    print("="*60)
    print("🧪 竞品情报分析系统 - 完整流程测试")
    print("="*60)
    
    # 1. 爬虫测试
    print("\n📍 Step 1: 爬虫 Agent 测试")
    crawler = CrawlerAgent()
    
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
    
    raw_data = await crawler.crawl_all(competitors)
    print(f"  ✓ 爬取数据: {len(raw_data)} 条")
    assert len(raw_data) > 0, "爬取数据不能为空"
    
    # 2. 清洗测试
    print("\n📍 Step 2: 清洗 Agent 测试")
    cleaner = CleanerAgent()
    
    # 添加重复数据测试去重
    test_data = raw_data + raw_data[:2]  # 故意添加重复
    cleaned_data = cleaner.clean(test_data)
    print(f"  ✓ 清洗后数据: {len(cleaned_data)} 条")
    assert len(cleaned_data) < len(test_data), "去重后数据应该更少"
    
    # 3. 分析测试
    print("\n📍 Step 3: 分析 Agent 测试")
    analyzer = AnalyzerAgent()
    
    analysis_result = analyzer.analyze(cleaned_data)
    print(f"  ✓ 分析报告: {len(analysis_result['competitor_reports'])} 份")
    assert len(analysis_result["competitor_reports"]) > 0, "分析报告不能为空"
    
    # 4. 摘要测试
    print("\n📍 Step 4: 摘要 Agent 测试")
    summarizer = SummarizerAgent()
    
    summary_result = await summarizer.process(analysis_result)
    print(f"  ✓ 摘要长度: {len(summary_result['daily_summary'])} 字符")
    assert len(summary_result["daily_summary"]) > 100, "摘要内容应该充足"
    
    # 5. 显示结果
    print("\n" + "="*60)
    print("✅ 所有测试通过!")
    print("="*60)
    
    # 显示报告
    print("\n📄 每日摘要预览:")
    print("-"*60)
    print(summary_result["daily_summary"][:500] + "...")
    
    # 显示告警
    if analysis_result.get("alerts"):
        print("\n⚠️ 告警:")
        for alert in analysis_result["alerts"]:
            print(f"  - [{alert['level'].upper()}] {alert['title']}")
    
    # 显示统计
    print("\n📊 统计信息:")
    print(f"  - 爬取: {len(raw_data)} 条")
    print(f"  - 清洗后: {len(cleaned_data)} 条")
    print(f"  - 竞品报告: {len(analysis_result['competitor_reports'])} 份")
    print(f"  - 告警: {len(analysis_result.get('alerts', []))} 条")
    
    return True


async def test_individual_agents():
    """测试各个 Agent"""
    print("\n" + "="*60)
    print("🧪 各 Agent 单元测试")
    print("="*60)
    
    # 测试爬虫
    print("\n📍 爬虫 Agent")
    crawler = CrawlerAgent()
    data = await crawler.crawl_all([{
        "name": "测试竞品",
        "keywords": ["测试"],
        "sources": ["官网"]
    }])
    print(f"  ✓ 爬取成功: {len(data)} 条")
    
    # 测试清洗
    print("\n📍 清洗 Agent")
    cleaner = CleanerAgent()
    cleaned = cleaner.clean(data)
    print(f"  ✓ 清洗成功: {len(cleaned)} 条")
    
    # 测试分析
    print("\n📍 分析 Agent")
    analyzer = AnalyzerAgent()
    result = analyzer.analyze(cleaned)
    print(f"  ✓ 分析成功: {len(result['competitor_reports'])} 份报告")
    
    # 测试摘要
    print("\n📍 摘要 Agent")
    summarizer = SummarizerAgent()
    summary = await summarizer.process(result)
    print(f"  ✓ 摘要成功: {len(summary['daily_summary'])} 字符")


def main():
    """主测试入口"""
    print("\n🚀 开始测试竞品情报分析系统...\n")
    
    try:
        # 运行完整流程测试
        asyncio.run(test_full_pipeline())
        
        # 运行单元测试
        asyncio.run(test_individual_agents())
        
        print("\n" + "="*60)
        print("✅ 所有测试完成!")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {str(e)}")
        return 1
    except Exception as e:
        print(f"\n❌ 测试异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
