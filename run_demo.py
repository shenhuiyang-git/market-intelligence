# -*- coding: utf-8 -*-
"""
启动脚本 - 快速运行 Demo
"""

import asyncio
import sys
import os

# Windows 控制台编码修复
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import AgentOrchestrator, Scheduler


async def run_once():
    """执行一次分析"""
    orchestrator = AgentOrchestrator()
    report = await orchestrator.run_pipeline()
    
    if "error" not in report:
        # 保存报告
        output_dir = os.path.join(os.path.dirname(__file__), "output")
        os.makedirs(output_dir, exist_ok=True)
        
        # 保存周报
        with open(os.path.join(output_dir, "weekly_report.md"), "w", encoding="utf-8") as f:
            f.write(report["weekly_report"])
        
        # 保存摘要
        with open(os.path.join(output_dir, "summary.md"), "w", encoding="utf-8") as f:
            f.write(report["summary"])
        
        print(f"\n✅ 报告已保存到 {output_dir}/ 目录")
        
        # 显示告警
        if report["alerts"]:
            print("\n⚠️ 发现重要告警:")
            for alert in report["alerts"]:
                print(f"  [{alert['level'].upper()}] {alert['message']}")


async def run_scheduled(interval_hours: int = 6):
    """启动定时任务"""
    orchestrator = AgentOrchestrator()
    scheduler = Scheduler(orchestrator)
    await scheduler.start(interval_hours)


def main():
    """主入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="竞品情报分析系统")
    parser.add_argument(
        "--schedule", 
        action="store_true",
        help="启动定时任务模式"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=6,
        help="定时任务间隔(小时)，默认6小时"
    )
    
    args = parser.parse_args()
    
    if args.schedule:
        print(f"🚀 启动定时任务，每 {args.interval} 小时执行一次")
        asyncio.run(run_scheduled(args.interval))
    else:
        print("🚀 执行单次分析")
        asyncio.run(run_once())


if __name__ == "__main__":
    main()
