#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
margin-calc.py — 毛利核算脚本
输入收入/成本/费用，输出毛利率与风险等级。
对应卡 F：多项目比价 / 周报 / 毛利预测

公式（硬口径）：
  毛利率 = (收入 − 成本 − 费用) / 收入 × 100%

风险标注：
  🔴 高危：毛利率 < 20%
  🟠 警戒：20% ≤ 毛利率 < 目标线（默认 25%）
  🟡 正常：毛利率 ≥ 目标线

依赖：Python 3.10+（纯计算，无第三方依赖）

用法：
  python margin-calc.py --revenue 100000 --cost 60000 --expense 10000
  python margin-calc.py --revenue 100000 --cost 60000 --expense 10000 --target 0.28

参数：
  --revenue   收入（元）
  --cost      成本（元）：钣金+元器件+辅材+调试等
  --expense   费用（元）：管理费、税金附加、投标费、差旅分摊等
  --target    目标毛利率（可选，默认 0.25）
"""

import argparse
import sys


DEFAULT_TARGET = 0.25  # 默认目标线 25%（基于经验）


def calc_margin(revenue: float, cost: float, expense: float, target: float) -> dict:
    """计算毛利率与风险等级。"""
    if revenue <= 0:
        sys.exit("[错误] 收入必须为正数")
    profit = revenue - cost - expense
    margin = profit / revenue

    if margin < 0.20:
        level, action = "🔴 高危", "重新核价、砍配置、与客户谈条件或放弃"
    elif margin < target:
        level, action = "🟠 警戒", "优化成本结构，注明可控措施"
    else:
        level, action = "🟡 正常", "正常推进"

    return {
        "revenue": revenue,
        "cost": cost,
        "expense": expense,
        "profit": profit,
        "margin": margin,
        "target": target,
        "level": level,
        "action": action,
    }


def main():
    parser = argparse.ArgumentParser(description="毛利核算：收入-成本-费用 → 毛利率与风险等级")
    parser.add_argument("--revenue", type=float, required=True, help="收入（元）")
    parser.add_argument("--cost", type=float, required=True, help="成本（元）")
    parser.add_argument("--expense", type=float, required=True, help="费用（元）")
    parser.add_argument("--target", type=float, default=DEFAULT_TARGET,
                        help=f"目标毛利率（默认 {DEFAULT_TARGET:.0%}）")
    args = parser.parse_args()

    result = calc_margin(args.revenue, args.cost, args.expense, args.target)

    print(f"[收入]   {result['revenue']:,.2f} 元")
    print(f"[成本]   {result['cost']:,.2f} 元")
    print(f"[费用]   {result['expense']:,.2f} 元")
    print(f"[毛利]   {result['profit']:,.2f} 元")
    print(f"[毛利率] {result['margin']:.2%}")
    print(f"[目标线] {result['target']:.0%}")
    print(f"[风险]   {result['level']}")
    print(f"[建议]   {result['action']}")

    if result["margin"] < result["target"]:
        print("\n[提示] 毛利率未达目标线，建议先内部调整再出报价单，不把低毛利报价直接发客户。")


if __name__ == "__main__":
    main()
