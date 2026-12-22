#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sheet-box-pricing.py — 竖箱钣金计价脚本
按 表面积 × 板厚 × 密度 算重量，碳钢 5.0 元/kg、不锈钢 13.0 元/kg。
对应卡 A：配电箱 / 高低压成套报价

依赖：Python 3.10+（纯计算，无第三方依赖）

用法：
  python sheet-box-pricing.py --width 0.6 --height 2.0 --depth 0.4 --thickness 1.5 --material steel
  python sheet-box-pricing.py --width 0.6 --height 2.0 --depth 0.4 --thickness 1.5 --material stainless

参数：
  --width      柜体宽度（m）
  --height     柜体高度（m）
  --depth      柜体深度（m）
  --thickness  钣金板厚（mm）
  --material   材质：steel（碳钢）/ stainless（不锈钢）

单价口径（本人既定，不可含糊）：
  碳钢 5.0 元/kg，不锈钢 13.0 元/kg
密度（参考，以实际材质为准）：
  碳钢 7850 kg/m³，不锈钢 7930 kg/m³
"""

import argparse
import sys


# ---- 硬口径（本人既定） ----
PRICE_PER_KG = {
    "steel": 5.0,        # 碳钢 元/kg
    "stainless": 13.0,   # 不锈钢 元/kg
}
DENSITY_KG_M3 = {
    "steel": 7850,       # 碳钢 kg/m³
    "stainless": 7930,   # 不锈钢 kg/m³
}


def calc_weight(width_m: float, height_m: float, depth_m: float,
                thickness_mm: float, material: str) -> float:
    """计算柜体钣金重量（kg）。

    简化模型：6 面展开面积 × 板厚 × 密度。
    实际项目可按竖箱报价公式.xls 的展开系数细化。
    """
    if material not in DENSITY_KG_M3:
        sys.exit(f"[错误] 不支持的材质：{material}（可选：steel/stainless）")
    thickness_m = thickness_mm / 1000.0
    density = DENSITY_KG_M3[material]

    # 6 面展开面积（长×宽 柜体简化为矩形六面）
    area_front = width_m * height_m       # 前
    area_back = width_m * height_m        # 后
    area_left = depth_m * height_m        # 左
    area_right = depth_m * height_m       # 右
    area_top = width_m * depth_m          # 顶
    area_bottom = width_m * depth_m       # 底

    total_area_m2 = area_front + area_back + area_left + area_right + area_top + area_bottom
    volume_m3 = total_area_m2 * thickness_m
    weight_kg = volume_m3 * density
    return weight_kg


def main():
    parser = argparse.ArgumentParser(description="竖箱钣金计价：碳钢 5.0 元/kg / 不锈钢 13.0 元/kg")
    parser.add_argument("--width", type=float, required=True, help="柜体宽度（m）")
    parser.add_argument("--height", type=float, required=True, help="柜体高度（m）")
    parser.add_argument("--depth", type=float, required=True, help="柜体深度（m）")
    parser.add_argument("--thickness", type=float, required=True, help="板厚（mm）")
    parser.add_argument("--material", choices=["steel", "stainless"], required=True,
                        help="材质：steel=碳钢 / stainless=不锈钢")
    args = parser.parse_args()

    weight_kg = calc_weight(args.width, args.height, args.depth, args.thickness, args.material)
    price_per_kg = PRICE_PER_KG[args.material]
    total_price = weight_kg * price_per_kg

    print(f"[材质] {args.material}（{'碳钢' if args.material == 'steel' else '不锈钢'}）")
    print(f"[尺寸] {args.width}m × {args.height}m × {args.depth}m，板厚 {args.thickness}mm")
    print(f"[重量] {weight_kg:.2f} kg")
    print(f"[单价] {price_per_kg} 元/kg")
    print(f"[钣金总价] {total_price:.2f} 元")
    print("\n[提示] 此为钣金成本，报价单还需加元器件、辅材、调试等其他成本项。")


if __name__ == "__main__":
    main()
