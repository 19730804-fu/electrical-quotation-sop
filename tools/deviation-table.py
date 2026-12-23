#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
deviation-table.py — 6 列偏离表生成脚本
按招标文件条款逐条填入，输出标准化 Excel。
对应卡 B/D：开关柜询价/投标、投标响应文件

六列：序号 / 招标技术要求 / 投标响应 / 偏离（无/正/负） / 说明 / 备注

依赖：Python 3.10+, pandas, openpyxl
安装：pip install pandas openpyxl

用法：
  python deviation-table.py -i <条款.csv> -o <偏离表.xlsx>

条款 CSV 格式（UTF-8，逗号分隔）：
  序号,招标技术要求,投标响应,偏离,说明,备注
  1,额定电压10kV,KYN28-12,无,满足GB/T 3906,
  2,防护等级IP4X,IP4X,无,,
  3,指定品牌ABB,正泰,负,客户书面接受,替代申请

示例：
  python deviation-table.py -i clauses.csv -o deviation_table.xlsx
"""

import argparse
import sys
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    sys.exit("缺少依赖：pip install pandas openpyxl")


COLUMNS = ["序号", "招标技术要求", "投标响应", "偏离", "说明", "备注"]


def load_clauses(csv_path: str) -> pd.DataFrame:
    """读取条款 CSV，校验六列齐全。"""
    df = pd.read_csv(csv_path, encoding="utf-8-sig", dtype=str).fillna("")
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        sys.exit(f"[错误] 条款 CSV 缺列：{missing}，需含：{COLUMNS}")
    # 只取六列，多余列忽略
    df = df[COLUMNS]
    return df


def validate(df: pd.DataFrame) -> list[str]:
    """合规自检，返回问题清单。"""
    issues = []
    for idx, row in df.iterrows():
        line_no = idx + 2  # 含表头
        if not row["招标技术要求"].strip():
            issues.append(f"第{line_no}行：招标技术要求为空")
        if row["投标响应"].strip() in ("", "满足"):
            issues.append(f"第{line_no}行：投标响应为空或仅写'满足'（须写具体参数/型号）")
        deviation = row["偏离"].strip()
        if deviation not in ("无", "正偏离", "负偏离", ""):
            issues.append(f"第{line_no}行：偏离值非法（{deviation}），须为 无/正偏离/负偏离")
        if deviation == "负偏离" and not row["说明"].strip():
            issues.append(f"第{line_no}行：负偏离未写原因与影响")
        # 拟响应/待厂家佐证须标"须核实"（卡 D2 实战心得）
        response = row["投标响应"]
        if any(kw in response for kw in ["拟响应", "待确认", "待厂家"]):
            note = row["说明"] + row["备注"]
            if "须核实" not in note:
                issues.append(f"第{line_no}行：投标响应含拟定/待确认表述，须在说明或备注标'须核实'")
        # 负偏离须留客户书面接受痕迹
        if deviation == "负偏离":
            note = row["说明"] + row["备注"]
            if "书面接受" not in note and "客户接受" not in note:
                issues.append(f"第{line_no}行：负偏离未登记客户书面接受要求，发出前须取得书面确认")
    return issues


def to_excel(df: pd.DataFrame, xlsx_path: str) -> None:
    """输出 6 列偏离表 Excel，带表头样式与列宽。"""
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="偏离表")
        ws = writer.sheets["偏离表"]
        from openpyxl.styles import Font, PatternFill, Alignment
        from openpyxl.utils import get_column_letter
        # 表头样式
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor="D9E1F2")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        # 列宽
        widths = [6, 40, 30, 10, 30, 20]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        # 自动换行
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
    print(f"[OK] 偏离表已输出：{xlsx_path}（{len(df)} 条）")


def main():
    parser = argparse.ArgumentParser(description="6 列偏离表生成：条款 CSV → Excel")
    parser.add_argument("-i", "--input", required=True, help="条款 CSV 路径")
    parser.add_argument("-o", "--output", default="deviation_table.xlsx", help="输出 Excel 路径")
    args = parser.parse_args()

    csv_path = Path(args.input)
    if not csv_path.exists():
        sys.exit(f"[错误] 条款 CSV 不存在：{csv_path}")

    print(f"[1/2] 读取条款：{csv_path}")
    df = load_clauses(str(csv_path))
    print(f"      共 {len(df)} 条")

    print("[2/2] 合规自检")
    issues = validate(df)
    if issues:
        print(f"[⚠] 发现 {len(issues)} 个问题，请修正条款后重跑：")
        for iss in issues:
            print(f"     - {iss}")
        print("\n[提示] 修正后重新生成，负偏离须客户书面接受，投标响应须写具体参数。")
    else:
        print("[✓] 合规自检通过")

    to_excel(df, args.output)
    print("\n[完成] 偏离表生成结束。发出前全文通读一遍，确认星号条款/验收指标/罚则已登记。")


if __name__ == "__main__":
    main()
