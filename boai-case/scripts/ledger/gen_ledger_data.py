# -*- coding: utf-8 -*-
"""模拟贸易企业 · 台账自动化案例1 —— 教学数据生成（固定种子，可复现）"""
import json, random, os

random.seed(42)
OUT = os.path.dirname(os.path.abspath(__file__))

# ============ 业务主数据 ============
PROTEIN = {
    "key": "tang",
    "name": "经办甲",
    "dept": "物产公司 / 蛋白事业部 / 单证中心",
    "post": "业务助理",
    "ledger_name": "现货采购台账",
    "pain": "成交后要按成交信息算金额，再传给资金部/物管部。触发时间不固定（早9点到晚10点），单次5分钟但一天十几次。",
    "trap": "金额靠手算、群消息格式每人不一、包/吨混用。",
    "customers": ["厦门甲方饲料", "漳州乙方饲料", "泉州丙方饲料", "福州丁方饲料", "龙岩戊方农牧"],
    "products": ["豆粕43%", "菜粕", "鱼粉", "DDGS", "一级豆油"],
    "warehouses": ["厦门海沧库", "漳州港库", "泉州石湖港库"],
    "columns": [
        {"k": "date",  "label": "成交日",    "type": "text",   "w": 88},
        {"k": "cust",  "label": "客户",      "type": "text",   "w": 120},
        {"k": "prod",  "label": "品名",      "type": "text",   "w": 100},
        {"k": "qty",   "label": "数量(吨)",  "type": "number", "w": 86},
        {"k": "price", "label": "单价(元/吨)","type": "number", "w": 106},
        {"k": "amt",   "label": "金额(元)",  "type": "calc",   "w": 116, "formula": "qty*price", "money": True},
        {"k": "wh",    "label": "交割库",    "type": "text",   "w": 106},
        {"k": "pay",   "label": "付款方式",  "type": "text",   "w": 110},
        {"k": "note",  "label": "备注",      "type": "text",   "w": 120},
    ],
    "stats": [
        {"k": "qty",  "label": "累计吨数", "unit": "吨", "sum": True},
        {"k": "amt",  "label": "累计金额", "unit": "元", "sum": True, "money": True},
        {"k": "cust", "label": "客户数",   "unit": "家", "count": True},
    ],
}

OIL = {
    "key": "huang",
    "name": "经办乙",
    "dept": "粮源公司 / 油脂事业部 / 综合业务部",
    "post": "业务助理",
    "ledger_name": "合同执行台账",
    "pain": "成交信息要填台账，还要跟系统里的执行量对上，对不上要查半天。",
    "trap": "合同一单多次发货、超发不报错、系统量和台账量口径不一。",
    "customers": ["厦门甲方饲料", "漳州乙方饲料", "泉州丙方饲料", "福州丁方饲料", "龙岩戊方农牧"],
    "products": ["一级豆油", "24度棕榈油", "豆粕43%", "菜粕"],
    "warehouses": ["厦门海沧库", "漳州港库", "泉州石湖港库"],
    "columns": [
        {"k": "contract", "label": "合同号",       "type": "text",   "w": 116},
        {"k": "cust",     "label": "客户",         "type": "text",   "w": 116},
        {"k": "prod",     "label": "品名",         "type": "text",   "w": 96},
        {"k": "cqty",     "label": "合同量(吨)",   "type": "number", "w": 96},
        {"k": "done",     "label": "已执行(吨)",   "type": "number", "w": 96},
        {"k": "left",     "label": "剩余(吨)",     "type": "calc",   "w": 90, "formula": "cqty-done"},
        {"k": "price",    "label": "单价(元/吨)",  "type": "number", "w": 106},
        {"k": "amt",      "label": "合同金额(元)", "type": "calc",   "w": 118, "formula": "cqty*price", "money": True},
        {"k": "sysqty",   "label": "系统执行(吨)", "type": "number", "w": 106},
        {"k": "diff",     "label": "差异(吨)",     "type": "calc",   "w": 90, "formula": "done-sysqty"},
    ],
    "stats": [
        {"k": "cqty", "label": "合同总量", "unit": "吨", "sum": True},
        {"k": "done", "label": "已执行",   "unit": "吨", "sum": True},
        {"k": "left", "label": "待执行",   "unit": "吨", "sum": True},
    ],
}

FUT = {
    "key": "lin",
    "name": "经办丙",
    "dept": "物产公司 / 进口能量事业部 / 单证中心",
    "post": "业务助理",
    "ledger_name": "期货持仓台账",
    "pain": "群消息里的成交要手动转成待办；敞口盈亏要逐笔登记再算，算完才知道要不要追保。",
    "trap": "平仓行不能算敞口、买卖方向决定盈亏符号、追保线要盯。",
    "customers": ["棕榈油 P2601", "豆油 Y2601", "菜油 OI2601"],
    "products": ["棕榈油 P2601", "豆油 Y2601", "菜油 OI2601"],
    "warehouses": ["大商所", "郑商所"],
    "columns": [
        {"k": "date",    "label": "成交日",     "type": "text",   "w": 88},
        {"k": "contract","label": "合约",       "type": "text",   "w": 116},
        {"k": "side",    "label": "方向",       "type": "side",   "w": 72},
        {"k": "lots",    "label": "手数",       "type": "number", "w": 72},
        {"k": "tons",    "label": "吨数",       "type": "calc",   "w": 80, "formula": "lots*10"},
        {"k": "price",   "label": "成交价",     "type": "number", "w": 88},
        {"k": "settle",  "label": "最新价",     "type": "number", "w": 88},
        {"k": "pnl",     "label": "浮动盈亏(元)","type": "calc",   "w": 116, "formula": "side_pnl", "money": True},
        {"k": "todo",    "label": "待办",       "type": "text",   "w": 150},
    ],
    "stats": [
        {"k": "tons", "label": "持仓吨数", "unit": "吨", "sum": True},
        {"k": "pnl",  "label": "合计浮盈", "unit": "元", "sum": True, "money": True},
        {"k": "lots", "label": "手数",     "unit": "手", "sum": True},
    ],
}

# ============ 群消息原文（故意混乱，含埋点） ============
RAW_TANG = [
    "11/12 09:15 经办甲 厦门甲方 豆粕43% 200吨 3180 海沧库 款到发货",
    "11.12 10:30 老陈：漳州乙方要菜粕100吨，2700含税，漳州港自提",
    "11/12 14:05 泉州丙方 鱼粉 60吨 12500 石湖港 30天账期",
    "11/13 08:50 厦门甲方追加豆粕 150吨 @3160",
    "11/13 15:20 福州丁方 DDGS 80吨 海沧",
    "11/14 09:00 龙岩戊方 菜粕 120吨 2680，先付30%",
    "11/14 11:20 漳州乙方 豆粕 4000包 3200 漳州港",
    "11/14 16:40 厦门甲方 豆粕43% 200吨 3180 海沧库 款到发货",
    "11/15 09:10 泉州丙方 一级豆油 30吨 8200 石湖港 月结",
    "11/15 10:05 福州丁方 鱼粉 40吨 12800 厦门海沧 预付50%",
]

RAW_HUANG = [
    "合同 DY2411-008 厦门甲方 一级豆油 300吨 8350 已发120吨",
    "合同 DY2411-013 泉州丙方 24度棕榈油 200吨 7920 已发200吨 已完结",
    "11/13 漳州乙方 豆粕43% 500吨 合同DY2411-014 单价3160 已执行180吨",
    "福州丁方 一级豆油 150吨 8300 合同DY2411-015 已发0",
    "合同DY2411-016 龙岩戊方 24度棕榈油 120吨 7880 已发130吨",
    "11/14 厦门甲方 豆粕43% 追加200吨 合同DY2411-017 单价3180",
    "11/14 泉州丙方 菜粕 80吨 2650 合同DY2411-018 已发35吨",
    "11/15 漳州乙方 一级豆油 100吨 8380 合同DY2411-019 已发0",
]

RAW_LIN = [
    "11/12 棕榈油P2601 买 20手 7920",
    "11/12 豆油Y2601 卖 15手 8340",
    "11/13 P2601 买 10手 7880 追保线7700",
    "11/13 菜油OI2601 卖 8手 9250",
    "11/14 P2601 卖 12手 8050 平仓",
    "11/14 Y2601 卖 5手 8280",
    "11/15 OI2601 买 6手 9180",
    "11/15 P2601 买 8手 8010",
]

# ============ 历史台账（11/01-11/11 已录，20行/12行） ============
def gen_tang_hist():
    rnd = random.Random(42)
    rows, d = [], 1
    specs = [("豆粕43%", 3150, 70), ("菜粕", 2660, 60), ("鱼粉", 12400, 40), ("DDGS", 2320, 55)]
    for i in range(20):
        prod, base, step = rnd.choice(specs)
        qty = rnd.randrange(4, 20) * 10
        price = base + rnd.randrange(-step, step + 1)
        cust = rnd.choice(PROTEIN["customers"])
        wh = rnd.choice(PROTEIN["warehouses"])
        pay = rnd.choice(["款到发货", "30天账期", "月结", "预付50%"])
        d = 1 + i // 2
        rows.append({
            "date": f"11/{d:02d}", "cust": cust, "prod": prod,
            "qty": qty, "price": price, "wh": wh, "pay": pay, "note": ""
        })
    return rows

def gen_huang_hist():
    rnd = random.Random(7)
    rows = []
    for i in range(12):
        no = f"DY2411-{i+1:03d}"
        prod = rnd.choice(OIL["products"])
        base = {"一级豆油": 8350, "24度棕榈油": 7920, "豆粕43%": 3160, "菜粕": 2650}[prod]
        cq = rnd.randrange(2, 6) * 50
        done = rnd.randrange(0, cq // 50 + 1) * 50
        rows.append({
            "contract": no, "cust": rnd.choice(OIL["customers"]), "prod": prod,
            "cqty": cq, "done": done, "price": base + rnd.randrange(-60, 61),
            "sysqty": done,
        })
    return rows

def gen_lin_hist():
    rnd = random.Random(11)
    rows, contracts = [], ["棕榈油 P2601", "豆油 Y2601", "菜油 OI2601"]
    for i in range(12):
        c = rnd.choice(contracts)
        base = {"棕榈油 P2601": 7900, "豆油 Y2601": 8300, "菜油 OI2601": 9200}[c]
        side = rnd.choice(["买", "卖"])
        lots = rnd.randrange(2, 16)
        rows.append({
            "date": f"11/{1 + i // 1:02d}", "contract": c, "side": side, "lots": lots,
            "price": base + rnd.randrange(-120, 121),
            "settle": base + rnd.randrange(-80, 81),
            "todo": "", "closed": False,
        })
    return rows

ALIAS = {
    "tang": {
        "cust": {"厦门甲方饲料": ["厦门甲方"], "漳州乙方饲料": ["漳州乙方"],
                 "泉州丙方饲料": ["泉州丙方"], "福州丁方饲料": ["福州丁方"],
                 "龙岩戊方农牧": ["龙岩戊方"]},
        "prod": {"豆粕43%": ["豆粕"], "菜粕": [], "鱼粉": [], "DDGS": ["ddgs"], "一级豆油": ["豆油"]},
        "wh":   {"厦门海沧库": ["海沧"], "漳州港库": ["漳州港"], "泉州石湖港库": ["石湖港"]},
    },
    "huang": {
        "cust": {"厦门甲方饲料": ["厦门甲方"], "漳州乙方饲料": ["漳州乙方"],
                 "泉州丙方饲料": ["泉州丙方"], "福州丁方饲料": ["福州丁方"],
                 "龙岩戊方农牧": ["龙岩戊方"]},
        "prod": {"一级豆油": ["豆油"], "24度棕榈油": ["棕榈油"], "豆粕43%": ["豆粕"], "菜粕": []},
        "wh":   {"厦门海沧库": ["海沧"], "漳州港库": ["漳州港"], "泉州石湖港库": ["石湖港"]},
    },
    "lin": {
        "cust": {"棕榈油 P2601": ["P2601", "棕榈油"], "豆油 Y2601": ["Y2601", "豆油"],
                 "菜油 OI2601": ["OI2601", "菜油"]},
        "prod": {"棕榈油 P2601": ["P2601", "棕榈油"], "豆油 Y2601": ["Y2601", "豆油"],
                 "菜油 OI2601": ["OI2601", "菜油"]},
        "wh":   {"大商所": ["大商所"], "郑商所": ["郑商所"]},
    },
}

DATA = {
    "meta": {
        "org": "教学模拟",
        "case": "案例1 · 成交信息自动成台账",
        "topic": "多表联动台账自动化",
        "date": "2026-11-15",
        "round": "一期",
    },
    "profiles": [
        dict(PROTEIN, raw=RAW_TANG, hist=gen_tang_hist(), alias=ALIAS["tang"]),
        dict(OIL,     raw=RAW_HUANG, hist=gen_huang_hist(), alias=ALIAS["huang"]),
        dict(FUT,     raw=RAW_LIN,   hist=gen_lin_hist(), alias=ALIAS["lin"]),
    ],
}

path = os.path.join(OUT, "data.js")
with open(path, "w", encoding="utf-8") as f:
    f.write("window.CASE_DATA = ")
    json.dump(DATA, f, ensure_ascii=False, indent=1)
    f.write(";\n")
print("written", path, os.path.getsize(path), "bytes")
for p in DATA["profiles"]:
    print(f"  {p['name']}: 历史{len(p['hist'])}行 原文{len(p['raw'])}条 列{len(p['columns'])}")
