# 脱敏样例（Examples）

> 本目录存放可直接运行的脱敏样例，供快速上手与回归验证。所有价格、品牌、参数均为演示用途，实际报价须以客户与厂家最新确认为准。

## 文件清单

| 文件 | 用途 | 对应工具 |
|---|---|---|
| `clauses_sample.csv` | 10 条 KYN28-12 招标技术条款，含国产/进口品牌合规、交期负偏离、UL 认证负偏离与"拟响应须核实"场景 | `tools/deviation-table.py` |
| `bom_sample.json` | 4 条配电箱 BOM（GGD 柜体、断路器、威纶通 HMI、康比利转速表），含"待确认"项 | `tools/bom-extract.py --from-json` |

## 快速试跑

```bash
# 1. 6 列偏离表生成 + 合规自检
python tools/deviation-table.py -i examples/clauses_sample.csv -o deviation_table.xlsx

# 2. BOM JSON → Excel（跳过 OCR，对应卡 E 的 E4→E5）
python tools/bom-extract.py --from-json examples/bom_sample.json -o bom.xlsx

# 3. 竖箱钣金计价（GGD 碳钢柜示例 0.8×2.2×0.6m，2.0mm）
python tools/sheet-box-pricing.py --width 0.8 --height 2.2 --depth 0.6 --thickness 2.0 --material steel
# 输出：111.78 kg × 5.0 元/kg = 558.92 元

# 4. 毛利核算（演示收入 185000 / 成本 122000 / 费用 18000）
python tools/margin-calc.py --revenue 185000 --cost 122000 --expense 18000
# 输出：毛利率 24.32%，🟠 警戒（低于 25% 目标线）
```

## 自检规则说明

`deviation-table.py` 除校验六列齐全、响应非空/非"满足"、偏离值合法外，还会拦截：

- **拟响应未标"须核实"**：投标响应含"拟响应/待确认/待厂家"时，说明或备注必须写"须核实"；
- **负偏离未登记书面接受**：负偏离的说明或备注必须写"书面接受/客户接受"。

`clauses_sample.csv` 已按上述规则调整为合规样例，可直接跑出 `[✓] 合规自检通过`。
