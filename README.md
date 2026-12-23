# Electrical Quotation SOP · 电气成套报价操作手册

> 把靠记忆维持的报价工作，固化成"照着做、能核对、能传下去"的操作卡。
> 方法：**挑一项 → 拆成步 → 写成卡**——把记忆题，改成核对题。

面向资深电气售前（一人公司、多项目并行）的成套报价 Skill，覆盖 35kV 及以下配电、高低压成套、KYN28/XGN/GGD/MNS 开关柜、中高压变频器选型与投标报价全链路。

## 能力覆盖

- **配电箱 / 高低压成套报价**：竖箱钣金计价（碳钢 5.0 元/kg、不锈钢 13.0 元/kg）
- **开关柜询价 / 投标**：国标 KYN28/XGN/GGD/MNS vs 美标 ANSI/UL 体系核对
- **中高压变频器选型报价 / 改造**：单元串联多电平、正弦波滤波器、719 改造类项目
- **投标响应 + 6 列偏离表**：品牌合规逐条核对、技术协议防坑审查
- **BOM 核价**：PDF OCR → 结构化 JSON → Excel 全流程
- **多项目比价 / 周报 / 毛利预测**：毛利率模型与风险标注

## 目录结构

```
quotation-sop/
├── SKILL.md                          # 主入口，触发与工作流总览
├── README.md                         # 本文件
├── LICENSE                           # MIT 开源协议
├── assets/
│   └── quote-card-template.md        # 六列操作卡空白模板 + 示例
├── references/
│   ├── method-3step.md               # 流程成册三步法原理与六列卡片规范
│   ├── quotation-cards.md            # 六类报价场景操作卡（含实战心得）
│   ├── pricing-and-compliance.md     # 计价口径、公式、品牌合规、偏离表要点
│   ├── brand-compliance.md           # 常见品牌库（国产/进口）+ 美标 ANSI/UL 认证清单
│   └── margin-model.md               # 毛利预测模型：公式、目标线、风险标注、案例
├── examples/
│   ├── README.md                     # 脱敏样例说明与快速试跑命令
│   ├── clauses_sample.csv            # 10 条 KYN28-12 条款（含负偏离/拟响应场景）
│   └── bom_sample.json               # 4 条配电箱 BOM（含待确认项）
└── tools/
    ├── bom-extract.py                # BOM 核价：PDF OCR → JSON → Excel
    ├── sheet-box-pricing.py          # 竖箱钣金计价：碳钢/不锈钢按重套价
    ├── deviation-table.py            # 6 列偏离表生成：条款 CSV → Excel
    └── margin-calc.py                # 毛利核算：收入/成本/费用 → 毛利率与风险
```

## 安装

### 方式一：本地 WorkBuddy Skill

复制整个 `quotation-sop` 目录到：

- **用户级**（跨项目可用）：`~/.workbuddy/skills/quotation-sop/`
- **项目级**：`<项目>/.workbuddy/skills/quotation-sop/`

### 方式二：从 GitHub 克隆

```bash
git clone https://github.com/<owner>/electrical-quotation-sop.git
cp -r electrical-quotation-sop/quotation-sop ~/.workbuddy/skills/
```

## 工具脚本依赖

- **Python 3.10+**
- `bom-extract.py`：需 `pandas`、`openpyxl`、`pypdfium2`
  ```bash
  pip install pandas openpyxl pypdfium2
  ```
- `sheet-box-pricing.py` / `margin-calc.py`：纯计算，无第三方依赖
- `deviation-table.py`：需 `pandas`、`openpyxl`

## 工具脚本用法

### 竖箱钣金计价

```bash
python tools/sheet-box-pricing.py --width 0.6 --height 2.0 --depth 0.4 --thickness 1.5 --material steel
# 碳钢 5.0 元/kg；不锈钢加 --material stainless（13.0 元/kg）
```

### 毛利核算

```bash
python tools/margin-calc.py --revenue 100000 --cost 60000 --expense 10000
# 毛利率 = (收入-成本-费用)/收入；默认目标线 25%
```

### 6 列偏离表生成

```bash
python tools/deviation-table.py -i clauses.csv -o deviation_table.xlsx
# clauses.csv 须含六列：序号,招标技术要求,投标响应,偏离,说明,备注
```

### BOM 核价

```bash
python tools/bom-extract.py E910Z3清单.pdf -o E910Z3_BOM.xlsx --json E910Z3_bom.json
# OCR 参数固定 dpi250/bands6，不确定项自动标"待确认"

# 跳过 OCR，直接把核对后的 JSON 转 Excel：
python tools/bom-extract.py --from-json examples/bom_sample.json -o bom.xlsx
```

更多可运行样例见 [`examples/README.md`](./examples/README.md)。

## 核心计价口径（硬口径，不可含糊）

| 项目 | 口径 |
|---|---|
| 配电箱碳钢钣金 | **5.0 元/kg** |
| 配电箱不锈钢钣金 | **13.0 元/kg** |
| 电压等级 | 35kV 及以下；常见 10kV、6kV（kV 口径） |
| 功率单位 | 变频器 kW / kVA 分清 |
| 含税口径 | 每个报价单明确含税/未税 |
| PDF OCR | dpi250 / bands6 |
| 毛利目标线 | 默认 ≥ 25%（基于经验，可按项目调整） |

## 使用原则

- **结论先行**：先给"报价可否发出 / 卡在哪几处"，再给卡片与明细。
- **把记忆题改成核对题**：照着卡片核对，不凭记忆重建。
- **不确定项标"待确认"**，不臆造数值；外部动作先确认，内部动作果断执行。
- **每次交付末尾给出下一步**：补哪项数据、确认哪个品牌、是否要出正式报价单/周报。

## License

MIT —— 见 [LICENSE](./LICENSE)。可自由使用、修改、分发，保留版权与免责声明。

## 免责声明

本手册与工具脚本基于个人从业经验整理，品牌库、计价口径为参考值，实际投标与报价须以招标文件、厂家正式报价、客户确认为准。使用本 skill 产生的商业决策，使用者自行承担。
