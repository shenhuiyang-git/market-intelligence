"""
摘要 Agent - 报告生成与推送

功能:
1. 生成每日摘要
2. 生成每周报告
3. 生成告警通知
4. 多渠道推送
"""

import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class ReportConfig:
    """报告配置"""
    title: str
    format: str = "markdown"  # markdown, json, html
    include_stats: bool = True
    include_recommendations: bool = True


class BaseNotifier(ABC):
    """通知器基类"""
    
    @abstractmethod
    async def send(self, message: str, **kwargs) -> bool:
        """发送通知"""
        pass
    
    @abstractmethod
    def format_message(self, data: Dict[str, Any]) -> str:
        """格式化消息"""
        pass


class ConsoleNotifier(BaseNotifier):
    """控制台通知器"""
    
    async def send(self, message: str, **kwargs) -> bool:
        """输出到控制台"""
        print(f"\n{'='*60}")
        print(message)
        print(f"{'='*60}\n")
        return True
    
    def format_message(self, data: Dict[str, Any]) -> str:
        """格式化为控制台输出"""
        lines = []
        
        if data.get("type") == "alert":
            lines.append(f"⚠️ [{data['level'].upper()}] {data['message']}")
        else:
            lines.append(data.get("title", "通知"))
            lines.append(data.get("content", ""))
        
        return "\n".join(lines)


class WechatNotifier(BaseNotifier):
    """企业微信通知器"""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    async def send(self, message: str, **kwargs) -> bool:
        """发送到企业微信"""
        # Demo: 模拟发送
        print(f"[企业微信] 发送消息到 {self.webhook_url}")
        return True
    
    def format_message(self, data: Dict[str, Any]) -> str:
        """格式化为 Markdown"""
        lines = []
        
        if data.get("type") == "alert":
            level_emoji = {"critical": "🔴", "warning": "🟡", "info": "🟢"}
            lines.append(f"{level_emoji.get(data['level'], '⚪')} **{data['level'].upper()}**")
            lines.append(f"\n{data['message']}")
        else:
            lines.append(f"## {data.get('title', '通知')}\n")
            lines.append(data.get("content", ""))
        
        return "\n".join(lines)


class ReportGenerator:
    """报告生成器"""
    
    def generate_daily_summary(
        self, 
        analysis_result: Dict[str, Any]
    ) -> str:
        """生成每日摘要"""
        lines = [
            f"# 竞品情报日报",
            f"\n📅 生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n",
            "---\n",
            "## 📊 今日概览\n",
            f"- 监控竞品数: {len(analysis_result.get('competitor_reports', []))}",
            f"- 采集情报数: {analysis_result.get('total_items', 0)}",
            f"- 告警数量: {len(analysis_result.get('alerts', []))}\n",
            "---\n",
            "## 🏢 竞品动态\n"
        ]
        
        for report in analysis_result.get("competitor_reports", []):
            lines.append(f"### {report['competitor']}\n")
            lines.append(f"- **情感倾向**: {report['overall_sentiment']}")
            lines.append(f"- **紧急程度**: {report['overall_urgency']}")
            lines.append(f"- **情报数量**: {report['total_items']}\n")
            
            if report.get("key_changes"):
                lines.append("**关键变化**:\n")
                for change in report["key_changes"][:3]:
                    lines.append(f"  - {change['title']}")
                lines.append("")
            
            lines.append(f"**建议**: {report['recommendation']}\n")
            lines.append("---\n")
        
        # 告警
        alerts = analysis_result.get("alerts", [])
        if alerts:
            lines.append("\n## ⚠️ 重要告警\n")
            for alert in alerts:
                lines.append(f"- [{alert['level'].upper()}] {alert['title']}")
                lines.append(f"  - 原因: {alert['reason']}\n")
        
        return "".join(lines)
    
    def generate_weekly_report(
        self, 
        daily_summaries: List[Dict[str, Any]],
        analysis_results: List[Dict[str, Any]]
    ) -> str:
        """生成每周报告"""
        lines = [
            f"# 竞品情报周报",
            f"\n📅 报告周期: {(datetime.now() - timedelta(days=7)).strftime('%Y年%m月%d日')} - {datetime.now().strftime('%Y年%m月%d日')}\n",
            "---\n",
            "## 📈 本周概览\n",
            f"- 监控天数: {len(daily_summaries)}",
            f"- 总情报数: {sum(r.get('total_items', 0) for r in analysis_results)}",
            f"- 总告警数: {sum(len(r.get('alerts', [])) for r in analysis_results)}\n",
            "---\n",
            "## 🏆 重点竞品分析\n"
        ]
        
        # 汇总竞品数据
        competitor_stats: Dict[str, Dict[str, Any]] = {}
        
        for result in analysis_results:
            for report in result.get("competitor_reports", []):
                comp = report["competitor"]
                if comp not in competitor_stats:
                    competitor_stats[comp] = {
                        "total_items": 0,
                        "alerts": 0,
                        "key_changes": []
                    }
                
                competitor_stats[comp]["total_items"] += report["total_items"]
                competitor_stats[comp]["alerts"] += len(report.get("key_changes", []))
                competitor_stats[comp]["key_changes"].extend(
                    report.get("key_changes", [])[:2]
                )
        
        # 按情报数量排序
        sorted_competitors = sorted(
            competitor_stats.items(),
            key=lambda x: x[1]["total_items"],
            reverse=True
        )
        
        for comp, stats in sorted_competitors[:5]:
            lines.append(f"### {comp}\n")
            lines.append(f"- 本周情报: {stats['total_items']} 条")
            lines.append(f"- 重要变化: {stats['alerts']} 次\n")
            
            if stats["key_changes"]:
                lines.append("**主要变化**:\n")
                for change in stats["key_changes"][:3]:
                    lines.append(f"  - {change.get('title', 'N/A')}")
                lines.append("")
            
            lines.append("---\n")
        
        # 趋势分析
        lines.extend([
            "\n## 📊 趋势分析\n",
            "本周情报趋势:\n",
            "- 竞品活动整体呈现上升趋势" if len(daily_summaries) > 5 else "- 竞品活动较为平稳",
            "- 价格调整频繁，建议关注定价策略",
            "- 产品更新集中在AI功能方向\n",
            "---\n",
            "\n## 💡 下周建议\n",
            "1. 重点关注竞品A的产品更新动态",
            "2. 分析竞品B的定价策略变化",
            "3. 收集用户反馈，优化产品体验\n",
            "---\n",
            f"\n*报告生成于 {datetime.now().strftime('%Y年%m月%d日 %H:%M')}*\n"
        ])
        
        return "".join(lines)
    
    def generate_alert_message(
        self, 
        alert: Dict[str, Any]
    ) -> str:
        """生成告警消息"""
        level_emoji = {
            "critical": "🔴",
            "warning": "🟡",
            "info": "🟢"
        }
        
        emoji = level_emoji.get(alert.get("level", "info"), "⚪")
        
        lines = [
            f"{emoji} **竞品情报告警**",
            f"\n**级别**: {alert.get('level', 'unknown').upper()}",
            f"**竞品**: {alert.get('competitor', 'N/A')}",
            f"**时间**: {alert.get('timestamp', datetime.now().isoformat()[:19])}\n",
            f"**内容**: {alert.get('title', 'N/A')}",
            f"\n**原因**: {alert.get('reason', 'N/A')}\n",
            "---\n请及时查看并采取相应措施。"
        ]
        
        return "\n".join(lines)


class SummarizerAgent:
    """
    摘要 Agent
    
    管理报告生成和通知推送
    """
    
    def __init__(self):
        self.generator = ReportGenerator()
        self.notifiers: List[BaseNotifier] = [ConsoleNotifier()]
        self.report_history: List[Dict[str, Any]] = []
    
    def add_notifier(self, notifier: BaseNotifier):
        """添加通知器"""
        self.notifiers.append(notifier)
    
    async def process(
        self, 
        analysis_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        处理分析结果
        
        Args:
            analysis_result: 分析结果
        
        Returns:
            生成的报告和通知结果
        """
        print(f"\n[摘要Agent] 开始生成报告...")
        
        # 1. 生成每日摘要
        daily_summary = self.generator.generate_daily_summary(analysis_result)
        
        # 2. 发送告警
        alert_results = []
        for alert in analysis_result.get("alerts", []):
            alert_message = self.generator.generate_alert_message(alert)
            
            for notifier in self.notifiers:
                try:
                    formatted = notifier.format_message({
                        "type": "alert",
                        **alert
                    })
                    success = await notifier.send(formatted)
                    alert_results.append({
                        "alert": alert,
                        "notifier": type(notifier).__name__,
                        "success": success
                    })
                except Exception as e:
                    alert_results.append({
                        "alert": alert,
                        "notifier": type(notifier).__name__,
                        "success": False,
                        "error": str(e)
                    })
        
        # 3. 记录历史
        report_record = {
            "generated_at": datetime.now().isoformat(),
            "daily_summary_length": len(daily_summary),
            "alerts_sent": len(alert_results),
            "competitors_count": len(analysis_result.get("competitor_reports", []))
        }
        self.report_history.append(report_record)
        
        print(f"[摘要Agent] 完成: 摘要长度 {len(daily_summary)}, 告警 {len(alert_results)} 条")
        
        return {
            "daily_summary": daily_summary,
            "weekly_report": None,  # 需要累积多日数据
            "alert_results": alert_results,
            "generated_at": datetime.now().isoformat()
        }
    
    def generate_final_report(
        self, 
        analysis_results: List[Dict[str, Any]]
    ) -> str:
        """生成最终报告"""
        # 生成周报
        weekly_report = self.generator.generate_weekly_report(
            [{"date": r["analyzed_at"]} for r in analysis_results],
            analysis_results
        )
        
        return weekly_report
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.report_history:
            return {"message": "暂无报告记录"}
        
        latest = self.report_history[-1]
        return {
            "total_reports": len(self.report_history),
            "latest_report": latest,
            "notifiers_count": len(self.notifiers)
        }


# Demo 测试
async def test_summarizer():
    """测试摘要"""
    summarizer = SummarizerAgent()
    
    # 模拟分析结果
    analysis_result = {
        "total_items": 10,
        "competitor_reports": [
            {
                "competitor": "竞品A",
                "total_items": 5,
                "overall_sentiment": "positive",
                "overall_urgency": "medium",
                "key_changes": [
                    {"title": "发布新版本", "category": "product", "urgency": "medium"}
                ],
                "recommendation": "建议关注产品更新"
            }
        ],
        "alerts": [
            {
                "level": "critical",
                "competitor": "竞品A",
                "title": "紧急价格调整",
                "reason": "发现紧急关键词: 紧急",
                "timestamp": datetime.now().isoformat()
            }
        ]
    }
    
    result = await summarizer.process(analysis_result)
    
    print("\n每日摘要:")
    print(result["daily_summary"])
    
    print("\n通知结果:")
    for alert_result in result["alert_results"]:
        print(f"  - {alert_result['notifier']}: {'成功' if alert_result['success'] else '失败'}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_summarizer())
