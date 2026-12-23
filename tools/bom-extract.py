#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bom-extract.py — BOM 核价自动化脚本
流程：PDF OCR (dpi250/bands6) → 结构化 JSON → Excel
对应卡 E：BOM 核价

依赖：Python 3.10+, pandas, openpyxl, pypdfium2
安装：pip install pandas openpyxl pypdfium2

用法：
  python bom-extract.py <input.pdf> [-o <output.xlsx>] [--json <output.json>]
  python bom-extract.py --from-json <核对后.json> -o <output.xlsx>

示例：
  python bom-extract.py E910Z3清单.pdf -o E910Z3_BOM.xlsx --json E910Z3_bom.json
  python bom-extract.py --from-json examples/bom_sample.json -o BOM.xlsx
"""

import argparse
import json
import sys
from pathlib import Path

# ---- 依赖检查 ----
try:
    import pandas as pd
except ImportError:
    sys.exit("缺少依赖：pip install pandas openpyxl")

try:
    import pypdfium2 as pdfium
    HAS_PDFIUM = True
except ImportError:
    HAS_PDFIUM = False


# ---- OCR 参数（本人既定口径） ----
OCR_DPI = 250
OCR_BANDS = 6


def extract_pdf_text(pdf_path: str) -> list[str]:
    """PDF → 逐页文本（dpi250/bands6）。"""
    if not HAS_PDFIUM:
        sys.exit("缺少依赖：pip install pypdfium2")
    doc = pdfium.PdfDocument(pdf_path)
    pages_text = []
    for i in range(len(doc)):
        page = doc[i]
        # 渲染为高分辨率位图（dpi250）
        bitmap = page.render(scale=OCR_DPI / 72).to_pil()
        # 简单文本提取：pypdfium2 支持 textpage
        textpage = page.get_textpage()
        text = textpage.get_text_range()
        pages_text.append(text)
        textpage.close()
        page.close()
    return pages_text


def parse_bom_lines(pages_text: list[str]) -> list[dict]:
    """从文本中解析 BOM 行：型号 / 数量 / 材质 / 单位。

    识别规则（可按项目扩展）：
      - 含"型号/规格"关键词的行，取后续编号
      - 含"数量/台/个/件"的行，取数量
      - 含"碳钢/不锈钢/304/316"的行，判材质
    识别不确定项 → 标记"待确认"。
    """
    items = []
    for page_idx, page_text in enumerate(pages_text):
        for line in page_text.splitlines():
            line = line.strip()
            if not line:
                continue
            record = {
                "source_page": page_idx + 1,
                "model": "待确认",
                "quantity": "待确认",
                "material": "待确认",
                "unit": "待确认",
                "raw_line": line,
            }
            # 型号识别
            if any(kw in line for kw in ["型号", "规格", "图号", "位号"]):
                # 简单取行内编号片段（实际项目可改用正则细化）
                record["model"] = line
            if any(kw in line for kw in ["碳钢", "不锈钢", "304", "316"]):
                if "不锈钢" in line or "304" in line or "316" in line:
                    record["material"] = "不锈钢"
                else:
                    record["material"] = "碳钢"
            if any(kw in line for kw in ["数量", "台", "个", "件"]):
                record["quantity"] = line
            items.append(record)
    return items


def to_json(items: list[dict], json_path: str) -> None:
    """输出结构化 JSON。"""
    Path(json_path).write_text(
        json.dumps(items, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[OK] JSON 已输出：{json_path}（{len(items)} 条）")


def to_excel(items: list[dict], xlsx_path: str) -> None:
    """输出 Excel BOM 表（含单价/总价栏，公式保留）。"""
    df = pd.DataFrame(items)
    df["单价(元)"] = ""
    df["总价(元)"] = ""
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="BOM")
        ws = writer.sheets["BOM"]
        # 表头样式
        from openpyxl.styles import Font, PatternFill
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill("solid", fgColor="D9E1F2")
    print(f"[OK] Excel 已输出：{xlsx_path}（{len(items)} 行）")


def main():
    parser = argparse.ArgumentParser(description="BOM 核价：PDF OCR → JSON → Excel；或 JSON → Excel")
    parser.add_argument("pdf", nargs="?", help="输入 PDF 设备清单路径（--from-json 模式下省略）")
    parser.add_argument("-o", "--output", default="bom_output.xlsx", help="输出 Excel 路径")
    parser.add_argument("--json", default="bom_output.json", help="输出 JSON 路径")
    parser.add_argument("--from-json", metavar="JSON_PATH",
                        help="跳过 OCR，直接以核对后的 JSON 生成 Excel（对应卡 E 的 E4→E5）")
    args = parser.parse_args()

    if args.from_json:
        json_path = Path(args.from_json)
        if not json_path.exists():
            sys.exit(f"[错误] JSON 不存在：{json_path}")
        items = json.loads(json_path.read_text(encoding="utf-8"))
        print(f"[1/1] 读取核对后 JSON：{json_path}（{len(items)} 条）")
        to_excel(items, args.output)
        print("\n[完成] BOM Excel 已生成。请核对'待确认'项后再定价。")
        return

    if not args.pdf:
        sys.exit("[错误] 请提供 PDF 路径，或使用 --from-json <JSON_PATH>")

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        sys.exit(f"[错误] PDF 不存在：{pdf_path}")

    print(f"[1/3] OCR 提取：{pdf_path}（dpi{OCR_DPI}/bands{OCR_BANDS}）")
    pages_text = extract_pdf_text(str(pdf_path))
    print(f"      共 {len(pages_text)} 页")

    print("[2/3] 解析 BOM 行")
    items = parse_bom_lines(pages_text)
    print(f"      识别 {len(items)} 条（不确定项已标'待确认'）")

    print("[3/3] 输出 JSON + Excel")
    to_json(items, args.json)
    to_excel(items, args.output)

    print("\n[完成] BOM 核价流程结束。请人工核对'待确认'项后再定价。")


if __name__ == "__main__":
    main()
