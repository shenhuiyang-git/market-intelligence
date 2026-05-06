"""
分析 Agent - 情报分析与趋势识别

功能:
1. 内容分类
2. 情感分析
3. 趋势识别
4. 告警判断
"""

import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from collections import Counter


@dataclass
class CategoryRule:
    """分类规则"""
    category: str
    keywords: List[str]
    priority: int = 1


class ContentClassifier:
    """内容分类器"""
    
    def __init__(self):
        self.rules = [
            CategoryRule("product", ["版本", "更新", "新功能", "发布", "上线", "升级"], priority=5),
            CategoryRule("pricing", ["价格", "降价", "优惠", "促销", "折扣", "涨价"], priority=5),
            CategoryRule("marketing", ["活动", "推广", "广告", "合作", "联名"], priority=3),
            CategoryRule("user_feedback", ["体验", "评价", "反馈", "投诉", "好评", "差评"], priority=4),
            CategoryRule("partnership", ["合作", "投资", "收购", "合并"], priority=4),
        ]
    
    def classify(self, text: str) -> str:
        """
        分类内容
        
        Args:
            text: 待分类文本
        
        Returns:
            分类名称
        """
        scores: Dict[str, int] = {}
        
        for rule in self.rules:
            score = 0
            for keyword in rule.keywords:
                if keyword in text:
                    score += rule.priority
            scores[rule.category] = score
        
        if not scores or max(scores.values()) == 0:
            return "other"
        
        return max(scores, key=scores.get)


class SentimentAnalyzer:
    """情感分析器"""
    
    # 情感词典 (简化版)
    POSITIVE_WORDS = [
        "优秀", "很好", "推荐", "喜欢", "满意", "方便", "实用", "惊喜",
        "强大", "好用", "完美", "出色", "超值", "划算", "创新"
    ]
    
    NEGATIVE_WORDS = [
        "问题", "故障", "差", "差评", "投诉", "失望", "垃圾", "坑",
        "难用", "糟糕", "后悔", "退款", "投诉", "下架", "漏洞"
    ]
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        分析情感
        
        Args:
            text: 待分析文本
        
        Returns:
            {
                "sentiment": "positive" | "neutral" | "negative",
                "score": float,  # -1 到 1
                "confidence": float  # 0 到 1
            }
        """
        text = text.lower()
        
        positive_count = sum(1 for word in self.POSITIVE_WORDS if word in text)
        negative_count = sum(1 for word in self.NEGATIVE_WORDS if word in text)
        
        total = positive_count + negative_count
        
        if total == 0:
            return {
                "sentiment": "neutral",
                "score": 0.0,
                "confidence": 0.5
            }
        
        score = (positive_count - negative_count) / max(total, 1)
        confidence = min(total / 5, 1.0)  # 最多5个词达到最高置信度
        
        if score > 0.2:
            sentiment = "positive"
        elif score < -0.2:
            sentiment = "negative"
        else:
            sentiment = "neutral"
        
        return {
            "sentiment": sentiment,
            "score": round(score, 3),
            "confidence": round(confidence, 3)
        }


class TrendDetector:
    """趋势检测器"""
    
    def __init__(self, time_window_days: int = 7):
        self.time_window = timedelta(days=time_window_days)
        self.history: List[Dict[str, Any]] = []
    
    def add_record(self, record: Dict[str, Any]):
        """添加记录"""
        self.history.append({
            **record,
            "timestamp": datetime.now()
        })
        
        # 清理过期记录
        cutoff = datetime.now() - self.time_window
        self.history = [r for r in self.history if r["timestamp"] > cutoff]
    
    def detect_frequency_trend(self, competitor: str) -> Dict[str, Any]:
        """
        检测频率趋势
        
        Returns:
            {
                "total_count": int,
                "avg_per_day": float,
                "trend": "increasing" | "stable" | "decreasing"
            }
        """
        competitor_records = [
            r for r in self.history 
            if r.get("competitor") == competitor
        ]
        
        if not competitor_records:
            return {
                "total_count": 0,
                "avg_per_day": 0,
                "trend": "stable"
            }
        
        # 按日期分组
        by_date = Counter()
        for record in competitor_records:
            date_key = record["timestamp"].strftime("%Y-%m-%d")
            by_date[date_key] += 1
        
        total = len(competitor_records)
        days = len(by_date) if by_date else 1
        avg_per_day = total / days
        
        # 检测趋势 (简化: 比较最近两天)
        sorted_dates = sorted(by_date.keys())
        if len(sorted_dates) >= 2:
            recent = by_date[sorted_dates[-1]]
            previous = by_date[sorted_dates[-2]]
            
            if recent > previous * 1.5:
                trend = "increasing"
            elif recent < previous * 0.7:
                trend = "decreasing"
            else:
                trend = "stable"
        else:
            trend = "stable"
        
        return {
            "total_count": total,
            "avg_per_day": round(avg_per_day, 2),
            "trend": trend
        }


class UrgencyAssessor:
    """紧急程度评估器"""
    
    URGENT_KEYWORDS = ["紧急", "故障", "下架", "投诉", "重大", "危机", "漏洞", "安全"]
    WARNING_KEYWORDS = ["注意", "风险", "问题", "异常", "变化"]
    
    def assess(self, text: str) -> Dict[str, Any]:
        """
        评估紧急程度
        
        Returns:
            {
                "level": "high" | "medium" | "low",
                "matched_keywords": List[str],
                "reason": str
            }
        """
        matched_urgent = [kw for kw in self.URGENT_KEYWORDS if kw in text]
        matched_warning = [kw for kw in self.WARNING_KEYWORDS if kw in text]
        
        if matched_urgent:
            return {
                "level": "high",
                "matched_keywords": matched_urgent,
                "reason": f"发现紧急关键词: {', '.join(matched_urgent)}"
            }
        
        if matched_warning:
            return {
                "level": "medium",
                "matched_keywords": matched_warning,
                "reason": f"发现警告关键词: {', '.join(matched_warning)}"
            }
        
        return {
            "level": "low",
            "matched_keywords": [],
            "reason": "无紧急或警告关键词"
        }


class AnalyzerAgent:
    """
    分析 Agent
    
    执行完整的情报分析流程
    """
    
    def __init__(self):
        self.classifier = ContentClassifier()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.trend_detector = TrendDetector()
        self.urgency_assessor = UrgencyAssessor()
        
        self.analysis_history: List[Dict[str, Any]] = []
    
    def analyze(
        self, 
        items: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        执行分析
        
        Args:
            items: 清洗后的数据列表
        
        Returns:
            分析结果
        """
        print(f"\n[分析Agent] 开始分析 {len(items)} 条数据...")
        
        # 1. 单条分析
        analyzed_items = []
        for item in items:
            analyzed = self._analyze_item(item)
            analyzed_items.append(analyzed)
            
            # 记录到趋势检测器
            self.trend_detector.add_record({
                "competitor": item.get("competitor"),
                "category": analyzed["category"],
                "sentiment": analyzed["sentiment"]["sentiment"]
            })
        
        # 2. 按竞品汇总
        by_competitor = self._group_by_competitor(analyzed_items)
        
        # 3. 生成分析报告
        reports = []
        for competitor, comp_items in by_competitor.items():
            report = self._generate_competitor_report(competitor, comp_items)
            reports.append(report)
        
        # 4. 生成告警
        alerts = self._generate_alerts(analyzed_items)
        
        # 5. 生成趋势报告
        trends = self._generate_trends_report(by_competitor)
        
        result = {
            "analyzed_at": datetime.now().isoformat(),
            "total_items": len(items),
            "competitor_reports": reports,
            "alerts": alerts,
            "trends": trends
        }
        
        self.analysis_history.append(result)
        
        print(f"[分析Agent] 完成: {len(reports)} 份竞品报告, {len(alerts)} 条告警")
        
        return result
    
    def _analyze_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """分析单条数据"""
        text = f"{item.get('title', '')} {item.get('content', '')}"
        
        return {
            **item,
            "category": self.classifier.classify(text),
            "sentiment": self.sentiment_analyzer.analyze(text),
            "urgency": self.urgency_assessor.assess(text)
        }
    
    def _group_by_competitor(
        self, 
        items: List[Dict[str, Any]]
    ) -> Dict[str, List[Dict[str, Any]]]:
        """按竞品分组"""
        grouped: Dict[str, List[Dict[str, Any]]] = {}
        for item in items:
            competitor = item.get("competitor", "Unknown")
            if competitor not in grouped:
                grouped[competitor] = []
            grouped[competitor].append(item)
        return grouped
    
    def _generate_competitor_report(
        self, 
        competitor: str, 
        items: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """生成竞品报告"""
        # 分类统计
        categories = Counter(item["category"] for item in items)
        
        # 情感统计
        sentiments = Counter(item["sentiment"]["sentiment"] for item in items)
        
        # 紧急程度统计
        urgency = Counter(item["urgency"]["level"] for item in items)
        
        # 关键变化
        key_changes = []
        for item in items:
            if item["category"] in ["product", "pricing"]:
                key_changes.append({
                    "title": item.get("title"),
                    "category": item["category"],
                    "urgency": item["urgency"]["level"]
                })
        
        # 整体评估
        overall_sentiment = max(sentiments, key=sentiments.get) if sentiments else "neutral"
        overall_urgency = "high" if urgency.get("high", 0) > 0 else \
                         "medium" if urgency.get("medium", 0) > 2 else "low"
        
        # 建议
        recommendation = self._generate_recommendation(
            competitor, 
            categories, 
            overall_urgency
        )
        
        return {
            "competitor": competitor,
            "total_items": len(items),
            "categories": dict(categories),
            "sentiments": dict(sentiments),
            "urgency_summary": dict(urgency),
            "overall_sentiment": overall_sentiment,
            "overall_urgency": overall_urgency,
            "key_changes": key_changes[:5],
            "recommendation": recommendation
        }
    
    def _generate_recommendation(
        self, 
        competitor: str,
        categories: Counter,
        urgency: str
    ) -> str:
        """生成建议"""
        if urgency == "high":
            return f"🚨 {competitor}有重要动态，建议立即评估对自身产品的影响"
        
        if categories.get("pricing", 0) > 0:
            return f"💰 {competitor}有价格调整，建议分析定价策略"
        
        if categories.get("product", 0) > 2:
            return f"📦 {competitor}产品更新频繁，建议关注功能对比"
        
        return f"📊 持续关注{competitor}动态，暂无需特别行动"
    
    def _generate_alerts(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """生成告警"""
        alerts = []
        
        for item in items:
            if item["urgency"]["level"] == "high":
                alerts.append({
                    "level": "critical",
                    "competitor": item.get("competitor"),
                    "title": item.get("title"),
                    "reason": item["urgency"]["reason"],
                    "timestamp": datetime.now().isoformat()
                })
        
        return alerts
    
    def _generate_trends_report(
        self, 
        by_competitor: Dict[str, List[Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """生成趋势报告"""
        trends = {}
        for competitor in by_competitor.keys():
            trends[competitor] = self.trend_detector.detect_frequency_trend(competitor)
        return trends
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.analysis_history:
            return {"message": "暂无分析记录"}
        
        latest = self.analysis_history[-1]
        return {
            "total_analyses": len(self.analysis_history),
            "latest_analysis": {
                "analyzed_at": latest["analyzed_at"],
                "total_items": latest["total_items"],
                "competitors_count": len(latest["competitor_reports"]),
                "alerts_count": len(latest["alerts"])
            }
        }


# Demo 测试
def test_analyzer():
    """测试分析"""
    analyzer = AnalyzerAgent()
    
    # 模拟数据
    items = [
        {
            "competitor": "竞品A",
            "title": "竞品A发布新版本",
            "content": "竞品A今日发布v3.0版本，新增AI功能，用户反馈很好"
        },
        {
            "competitor": "竞品A",
            "title": "竞品A紧急故障",
            "content": "竞品A出现紧急故障，用户投诉"
        },
        {
            "competitor": "竞品B",
            "title": "竞品B降价促销",
            "content": "竞品B推出优惠活动，价格下降20%"
        }
    ]
    
    result = analyzer.analyze(items)
    
    print("\n分析结果:")
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    test_analyzer()
