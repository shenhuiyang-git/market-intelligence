# -*- coding: utf-8 -*-
# Market Intelligence & Competitor Analysis System
# 基于多 Agent 协作的自动化市场情报与竞品分析系统

"""
竞品情报自动采集与分析系统 Demo

核心功能:
1. 爬虫 Agent - 自动抓取竞品动态
2. 清洗 Agent - 数据清洗与去重
3. 分析 Agent - 情报分析与趋势识别
4. 摘要 Agent - 报告生成与推送

技术栈:
- LangGraph: 多 Agent 编排
- OpenAI/DeepSeek: 大语言模型
- APScheduler: 定时调度
- ChromaDB: 向量存储
"""

import asyncio
import json
from datetime import datetime
from typing import Any, Dict, List, Optional, TypedDict

# ============================================================================
# 数据模型定义
# ============================================================================

class CompetitorInfo(TypedDict):
    """竞品信息"""
    name: str
    website: str
    keywords: List[str]
    priority: int  # 1-5, 5 最高


class NewsItem(TypedDict):
    """新闻条目"""
    title: str
    source: str
    url: str
    publish_time: str
    content: str
    competitor: str
    category: str  # pricing, product, marketing, user_feedback


class AnalysisResult(TypedDict):
    """分析结果"""
    competitor: str
    summary: str
    key_changes: List[str]
    sentiment: str  # positive, neutral, negative
    urgency: str  # high, medium, low
    recommendation: str


class Alert(TypedDict):
    """告警信息"""
    level: str  # critical, warning, info
    competitor: str
    message: str
    timestamp: str
    details: Dict[str, Any]


# ============================================================================
# 配置管理
# ============================================================================

class Config:
    """系统配置"""
    
    # 竞品列表
    COMPETITORS: List[CompetitorInfo] = [
        {
            "name": "竞品A",
            "website": "https://competitor-a.com",
            "keywords": ["产品更新", "价格", "新功能"],
            "priority": 5
        },
        {
            "name": "竞品B",
            "website": "https://competitor-b.com",
            "keywords": ["发布", "活动", "促销"],
            "priority": 4
        },
        {
            "name": "竞品C",
            "website": "https://competitor-c.com",
            "keywords": ["版本", "功能", "定价"],
            "priority": 3
        }
    ]
    
    # 告警阈值
    ALERT_THRESHOLDS = {
        "negative_feedback_count": 3,  # 24小时内负面反馈数量
        "price_drop_percentage": 10,   # 降价百分比
        "urgent_keywords": ["紧急", "故障", "下架", "投诉"]
    }
    
    # 调度配置
    SCHEDULE_INTERVAL_HOURS = 6
    
    # LLM 配置
    LLM_PROVIDER = "openai"  # openai, deepseek
    LLM_MODEL = "gpt-4o"
    LLM_TEMPERATURE = 0.3


# ============================================================================
# Agent 基类
# ============================================================================

class BaseAgent:
    """Agent 基类"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.status = "idle"
        self.last_run: Optional[datetime] = None
    
    async def execute(self, input_data: Any) -> Any:
        """执行 Agent 任务"""
        raise NotImplementedError
    
    def log(self, message: str):
        """日志输出"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{self.name}] {message}")


# ============================================================================
# 爬虫 Agent
# ============================================================================

class CrawlerAgent(BaseAgent):
    """
    爬虫 Agent
    
    职责:
    1. 抓取竞品官网动态
    2. 监控社交媒体
    3. 采集新闻源
    """
    
    def __init__(self):
        super().__init__("CrawlerAgent", "竞品信息爬取")
        self.sources = ["官网", "微博", "知乎", "小红书", "新闻源"]
    
    async def execute(self, competitors: List[CompetitorInfo]) -> List[NewsItem]:
        """执行爬取任务"""
        self.status = "running"
        self.log(f"开始爬取 {len(competitors)} 个竞品信息...")
        
        results: List[NewsItem] = []
        
        for competitor in competitors:
            self.log(f"正在爬取: {competitor['name']}")
            
            # Demo: 模拟爬取数据
            demo_news = self._generate_demo_data(competitor)
            results.extend(demo_news)
            
            await asyncio.sleep(0.5)  # 模拟网络延迟
        
        self.last_run = datetime.now()
        self.status = "idle"
        self.log(f"爬取完成, 共获取 {len(results)} 条信息")
        
        return results
    
    def _generate_demo_data(self, competitor: CompetitorInfo) -> List[NewsItem]:
        """生成 Demo 数据"""
        now = datetime.now()
        
        return [
            {
                "title": f"{competitor['name']}发布新版本v3.0",
                "source": "官网",
                "url": f"{competitor['website']}/news/v3.0",
                "publish_time": now.strftime("%Y-%m-%d %H:%M"),
                "content": f"{competitor['name']}今日发布v3.0版本，新增AI辅助功能，优化用户界面体验。",
                "competitor": competitor["name"],
                "category": "product"
            },
            {
                "title": f"{competitor['name']}推出限时优惠活动",
                "source": "微博",
                "url": f"https://weibo.com/{competitor['name']}/sale",
                "publish_time": now.strftime("%Y-%m-%d %H:%M"),
                "content": f"{competitor['name']}春季促销活动开启，所有套餐8折优惠，活动持续至月底。",
                "competitor": competitor["name"],
                "category": "marketing"
            },
            {
                "title": f"用户反馈: {competitor['name']}体验很好",
                "source": "知乎",
                "url": f"https://zhihu.com/question/xxx",
                "publish_time": now.strftime("%Y-%m-%d %H:%M"),
                "content": f"最近使用了{competitor['name']}的新功能，整体体验不错，推荐大家尝试。",
                "competitor": competitor["name"],
                "category": "user_feedback"
            }
        ]


# ============================================================================
# 清洗 Agent
# ============================================================================

class CleanerAgent(BaseAgent):
    """
    清洗 Agent
    
    职责:
    1. 数据去重
    2. 内容清洗
    3. 格式标准化
    """
    
    def __init__(self):
        super().__init__("CleanerAgent", "数据清洗与去重")
        self.seen_hashes: set = set()
    
    async def execute(self, news_items: List[NewsItem]) -> List[NewsItem]:
        """执行清洗任务"""
        self.status = "running"
        self.log(f"开始清洗 {len(news_items)} 条数据...")
        
        cleaned_items: List[NewsItem] = []
        duplicate_count = 0
        
        for item in news_items:
            # 计算内容哈希
            content_hash = hash(f"{item['title']}{item['source']}")
            
            if content_hash in self.seen_hashes:
                duplicate_count += 1
                continue
            
            self.seen_hashes.add(content_hash)
            
            # 清洗内容
            item["title"] = item["title"].strip()
            item["content"] = item["content"].strip()
            
            cleaned_items.append(item)
        
        self.last_run = datetime.now()
        self.status = "idle"
        self.log(f"清洗完成, 去重 {duplicate_count} 条, 保留 {len(cleaned_items)} 条")
        
        return cleaned_items


# ============================================================================
# 分析 Agent
# ============================================================================

class AnalyzerAgent(BaseAgent):
    """
    分析 Agent
    
    职责:
    1. 情报分析
    2. 趋势识别
    3. 告警判断
    """
    
    def __init__(self):
        super().__init__("AnalyzerAgent", "情报分析与趋势识别")
    
    async def execute(self, news_items: List[NewsItem]) -> List[AnalysisResult]:
        """执行分析任务"""
        self.status = "running"
        self.log(f"开始分析 {len(news_items)} 条情报...")
        
        results: List[AnalysisResult] = []
        
        # 按竞品分组
        by_competitor: Dict[str, List[NewsItem]] = {}
        for item in news_items:
            comp = item["competitor"]
            if comp not in by_competitor:
                by_competitor[comp] = []
            by_competitor[comp].append(item)
        
        for competitor, items in by_competitor.items():
            self.log(f"分析竞品: {competitor}")
            
            result = self._analyze_competitor(competitor, items)
            results.append(result)
        
        self.last_run = datetime.now()
        self.status = "idle"
        self.log(f"分析完成, 生成 {len(results)} 份报告")
        
        return results
    
    def _analyze_competitor(
        self, 
        competitor: str, 
        items: List[NewsItem]
    ) -> AnalysisResult:
        """分析单个竞品"""
        
        # 识别关键变化
        key_changes = []
        sentiment_scores = {"positive": 0, "neutral": 0, "negative": 0}
        
        for item in items:
            # 分类统计
            if item["category"] == "product":
                key_changes.append(f"产品更新: {item['title']}")
            elif item["category"] == "marketing":
                key_changes.append(f"营销活动: {item['title']}")
            elif item["category"] == "pricing":
                key_changes.append(f"价格调整: {item['title']}")
            
            # 情感分析 (简化版)
            content = item["content"].lower()
            if any(word in content for word in ["优惠", "很好", "推荐", "新增"]):
                sentiment_scores["positive"] += 1
            elif any(word in content for word in ["问题", "投诉", "故障", "差"]):
                sentiment_scores["negative"] += 1
            else:
                sentiment_scores["neutral"] += 1
        
        # 判断整体情感
        sentiment = max(sentiment_scores, key=sentiment_scores.get)
        
        # 判断紧急程度
        urgency = self._assess_urgency(items)
        
        # 生成建议
        recommendation = self._generate_recommendation(competitor, key_changes, urgency)
        
        return {
            "competitor": competitor,
            "summary": f"{competitor}近期有{len(items)}项动态更新",
            "key_changes": key_changes[:5],  # 最多5条
            "sentiment": sentiment,
            "urgency": urgency,
            "recommendation": recommendation
        }
    
    def _assess_urgency(self, items: List[NewsItem]) -> str:
        """评估紧急程度"""
        for item in items:
            content = item["content"]
            for keyword in Config.ALERT_THRESHOLDS["urgent_keywords"]:
                if keyword in content:
                    return "high"
        
        # 有产品更新或价格调整
        categories = [item["category"] for item in items]
        if "product" in categories or "pricing" in categories:
            return "medium"
        
        return "low"
    
    def _generate_recommendation(
        self, 
        competitor: str, 
        changes: List[str], 
        urgency: str
    ) -> str:
        """生成行动建议"""
        if urgency == "high":
            return f"建议立即关注{competitor}动态，评估对自身产品的影响"
        elif urgency == "medium":
            return f"建议本周内分析{competitor}的最新策略，考虑应对方案"
        else:
            return f"建议持续关注{competitor}动态，暂无需特别行动"


# ============================================================================
# 摘要 Agent
# ============================================================================

class SummarizerAgent(BaseAgent):
    """
    摘要 Agent
    
    职责:
    1. 生成周报
    2. 生成告警
    3. 推送通知
    """
    
    def __init__(self):
        super().__init__("SummarizerAgent", "报告生成与推送")
    
    async def execute(
        self, 
        analysis_results: List[AnalysisResult]
    ) -> Dict[str, Any]:
        """生成报告"""
        self.status = "running"
        self.log("开始生成情报报告...")
        
        # 生成告警
        alerts = self._generate_alerts(analysis_results)
        
        # 生成摘要
        summary = self._generate_summary(analysis_results)
        
        # 生成周报
        weekly_report = self._generate_weekly_report(analysis_results, alerts)
        
        result = {
            "alerts": alerts,
            "summary": summary,
            "weekly_report": weekly_report,
            "generated_at": datetime.now().isoformat()
        }
        
        self.last_run = datetime.now()
        self.status = "idle"
        self.log("报告生成完成")
        
        return result
    
    def _generate_alerts(self, results: List[AnalysisResult]) -> List[Alert]:
        """生成告警"""
        alerts = []
        
        for result in results:
            if result["urgency"] == "high":
                alerts.append({
                    "level": "critical",
                    "competitor": result["competitor"],
                    "message": f"{result['competitor']}有重要动态需要关注",
                    "timestamp": datetime.now().isoformat(),
                    "details": {
                        "key_changes": result["key_changes"],
                        "recommendation": result["recommendation"]
                    }
                })
        
        return alerts
    
    def _generate_summary(self, results: List[AnalysisResult]) -> str:
        """生成摘要"""
        lines = [
            "# 竞品情报摘要",
            f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n",
            "---\n"
        ]
        
        for result in results:
            lines.append(f"## {result['competitor']}\n")
            lines.append(f"**情感倾向**: {result['sentiment']}")
            lines.append(f"**紧急程度**: {result['urgency']}\n")
            lines.append("**关键变化**:")
            for change in result["key_changes"]:
                lines.append(f"- {change}")
            lines.append(f"\n**建议**: {result['recommendation']}\n")
            lines.append("---\n")
        
        return "\n".join(lines)
    
    def _generate_weekly_report(
        self, 
        results: List[AnalysisResult], 
        alerts: List[Alert]
    ) -> str:
        """生成周报"""
        report = [
            "# 竞品情报周报",
            f"\n报告周期: {datetime.now().strftime('%Y年%m月%d日')}\n",
            "---\n",
            "## 执行摘要\n",
            f"本周共监控 {len(results)} 家竞品，",
            f"发现 {len(alerts)} 条重要告警。\n",
            "---\n",
            "## 详细分析\n"
        ]
        
        for result in results:
            report.extend([
                f"### {result['competitor']}\n",
                f"- **动态数量**: {len(result['key_changes'])} 项",
                f"- **情感倾向**: {result['sentiment']}",
                f"- **紧急程度**: {result['urgency']}\n",
                "**关键发现**:\n"
            ])
            
            for change in result["key_changes"]:
                report.append(f"  - {change}\n")
            
            report.append(f"\n**行动建议**: {result['recommendation']}\n")
            report.append("\n---\n")
        
        if alerts:
            report.append("\n## ⚠️ 重要告警\n")
            for alert in alerts:
                report.append(f"- [{alert['level'].upper()}] {alert['message']}\n")
        
        report.extend([
            "\n---\n",
            "\n## 下周计划\n",
            "- 继续监控竞品动态",
            "- 重点关注价格策略变化",
            "- 收集用户反馈数据\n"
        ])
        
        return "".join(report)


# ============================================================================
# Agent 协调器
# ============================================================================

class AgentOrchestrator:
    """
    Agent 协调器
    
    基于 LangGraph 风格的任务编排
    """
    
    def __init__(self):
        self.crawler = CrawlerAgent()
        self.cleaner = CleanerAgent()
        self.analyzer = AnalyzerAgent()
        self.summarizer = SummarizerAgent()
        
        self.execution_history: List[Dict[str, Any]] = []
    
    async def run_pipeline(self) -> Dict[str, Any]:
        """执行完整流水线"""
        start_time = datetime.now()
        print("\n" + "="*60)
        print("🚀 竞品情报分析系统启动")
        print("="*60 + "\n")
        
        try:
            # Step 1: 爬取数据
            print("📍 Step 1: 数据爬取")
            raw_data = await self.crawler.execute(Config.COMPETITORS)
            
            # Step 2: 清洗数据
            print("\n📍 Step 2: 数据清洗")
            clean_data = await self.cleaner.execute(raw_data)
            
            # Step 3: 分析情报
            print("\n📍 Step 3: 情报分析")
            analysis_results = await self.analyzer.execute(clean_data)
            
            # Step 4: 生成报告
            print("\n📍 Step 4: 报告生成")
            final_report = await self.summarizer.execute(analysis_results)
            
            # 记录执行历史
            execution_record = {
                "start_time": start_time.isoformat(),
                "end_time": datetime.now().isoformat(),
                "status": "success",
                "items_collected": len(raw_data),
                "items_cleaned": len(clean_data),
                "analysis_count": len(analysis_results),
                "alert_count": len(final_report["alerts"])
            }
            self.execution_history.append(execution_record)
            
            print("\n" + "="*60)
            print("✅ 分析完成")
            print("="*60 + "\n")
            
            return final_report
            
        except Exception as e:
            print(f"\n❌ 执行失败: {str(e)}")
            return {
                "error": str(e),
                "status": "failed"
            }
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.execution_history:
            return {"message": "暂无执行记录"}
        
        last_run = self.execution_history[-1]
        return {
            "total_runs": len(self.execution_history),
            "last_run": last_run["start_time"],
            "last_status": last_run["status"],
            "last_items": last_run.get("items_collected", 0)
        }


# ============================================================================
# 定时调度器
# ============================================================================

class Scheduler:
    """
    定时调度器
    
    使用 APScheduler 实现定时执行
    Demo 版本使用简单的循环模拟
    """
    
    def __init__(self, orchestrator: AgentOrchestrator):
        self.orchestrator = orchestrator
        self.is_running = False
    
    async def start(self, interval_hours: int = 6):
        """启动定时任务"""
        self.is_running = True
        print(f"⏰ 定时任务已启动，每 {interval_hours} 小时执行一次")
        print("按 Ctrl+C 停止\n")
        
        while self.is_running:
            try:
                await self.orchestrator.run_pipeline()
                
                # 显示报告
                self._display_summary()
                
                # 等待下一次执行
                print(f"\n⏳ {interval_hours} 小时后再次执行...\n")
                await asyncio.sleep(interval_hours * 3600)
                
            except KeyboardInterrupt:
                print("\n\n⏹️ 定时任务已停止")
                self.is_running = False
                break
    
    def stop(self):
        """停止定时任务"""
        self.is_running = False
    
    def _display_summary(self):
        """显示摘要"""
        stats = self.orchestrator.get_stats()
        print("\n📊 执行统计:")
        for key, value in stats.items():
            print(f"  - {key}: {value}")


# ============================================================================
# 主程序入口
# ============================================================================

async def main():
    """主函数"""
    # 创建协调器
    orchestrator = AgentOrchestrator()
    
    # 执行一次完整分析
    report = await orchestrator.run_pipeline()
    
    if "error" not in report:
        # 保存报告
        output_dir = "output"
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # 保存周报
        report_path = os.path.join(output_dir, "weekly_report.md")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report["weekly_report"])
        print(f"\n📄 周报已保存: {report_path}")
        
        # 保存摘要
        summary_path = os.path.join(output_dir, "summary.md")
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(report["summary"])
        print(f"📄 摘要已保存: {summary_path}")
        
        # 显示告警
        if report["alerts"]:
            print("\n⚠️ 重要告警:")
            for alert in report["alerts"]:
                print(f"  [{alert['level'].upper()}] {alert['message']}")
    
    # 显示统计
    print("\n" + "="*60)
    stats = orchestrator.get_stats()
    print("📊 执行统计:")
    for key, value in stats.items():
        print(f"  - {key}: {value}")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
