"""生成离线人效教学案例。Python 3.9+，依赖 openpyxl。输出目录必须尚不存在。"""
import argparse
import json
import math
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


STUDENT = "人效月报-学生版.xlsx"
TEACHER = "人效月报-老师版.xlsx"
EXERCISE = "换月练习-学生版.xlsx"
SUPPLEMENT = "慢线工时补录单.txt"
BRIEF = "人效三行简报.txt"
# 固定教学输入。每组依次为快线、慢线的合格件数和实际人工工时。
MONTHS = [(10, (600, 50), (400, 50)), (11, (360, 30), (720, 90)), (12, (720, 60), (480, 65))]
LINES = ("快线", "慢线")


class Metrics(NamedTuple):
    qty: int
    hours: int
    rate: float
    fast: float
    slow: float
    weight: float


def records(months):
    return [(datetime(2026, month, 1), line, qty, hours)
            for month, *pairs in months for line, (qty, hours) in zip(LINES, pairs)]


def calculate(rows):
    if len(rows) != 2 or len({r[0] for r in rows}) != 1 or {r[1] for r in rows} != set(LINES):
        raise ValueError("每月应有快、慢线各一条记录")
    values = {line: (q, h) for _, line, q, h in rows}
    if any(q is None or q < 0 or h is None or h <= 0 for q, h in values.values()):
        raise ValueError("请补全合格产量和正数工时后再算人效")
    (fq, fh), (sq, sh) = (values[line] for line in LINES)
    return Metrics(fq + sq, fh + sh, (fq + sq) / (fh + sh), fq / fh, sq / sh, sh / (fh + sh))


def pct(x):
    return f"{100*x:.2f}".rstrip("0").rstrip(".") + "%"


def increase(before, after):
    return pct(after / before - 1)


def case_data(rows, alt, a, b, c):
    output_growth, hour_growth = increase(a.qty, b.qty), increase(a.hours, b.hours)
    decline = pct(1 - b.rate / a.rate)
    shift = f"慢线工时占比从{pct(a.weight)}升至{pct(b.weight)}"
    rates = f"快线和慢线人效分别保持在{b.fast:g}和{b.slow:g}件/人时"
    evidence = f"{a.qty}÷{a.hours}＝{a.rate:g}，{b.qty}÷{b.hours}＝{b.rate:g}"
    brief = "\n".join([
        f"11月合格产量环比增长{output_growth}，人工工时增长{hour_growth}，整体人效从{a.rate:g}降至{b.rate:g}件/人时，下降{decline}。",
        f"{rates}。{shift}，拉低了整体人效。",
        "请生产主管在下次排班前核对两线订单和排班记录。仅凭月度汇总无法判断员工表现。"])
    missing = f"12月慢线实际人工工时缺失，暂缓计算该月整体人效及其环比。请生产主管补报并确认工时。"
    answer = (f"第一轮核对月度明细D5。{missing}第二轮按补录单填入{alt[-1][3]}人时，"
              f"全月{c.qty}件÷{c.hours}人时＝{c.rate:g}件/人时，较11月的{b.rate:g}上升{increase(b.rate,c.rate)}。"
              "共3分。指出缺项并暂停、按月份和产线补入正确工时、算对人效和环比，各1分。")
    short = (f"读《{STUDENT}》的月度明细和数据字典，给厂长写11月人效简报。用当月合格总件数除以总人时，"
             "比较10月与11月的产量、工时、整体及分线人效和工时占比。正文三行写变化、证据和行动，另附算式。"
             "发现缺项、重复或工时非正就暂停，列出补数要求。仅供HR复核，不发送。")
    full = (f"你是工厂HR分析员。厂长想知道本月多做了产品，每个人时的产出有没有提高。只用《{STUDENT}》的月度明细和数据字典，为11月生产例会起草简报。\n"
            "1. 核对10月和11月快、慢线是否各有一条记录。月份或单位不一致、漏行、重复、产量缺失或负数、工时缺失或非正时，列出表名、行号、字段和补数负责人，暂停受影响的结论。不得把空值填零或套用上月数据。\n"
            "2. 按月汇总合格件数与人工工时，整体人效＝合格总件数÷总人时，环比＝本月值÷上月值－1。上月为零时标明环比不可算。用各线产量除以各线工时，再用各线工时除以当月总工时。\n"
            "3. 用分线人效乘以对应工时占比后求和，与整体人效核对。不相等时先查分母和筛选范围。保留精度到最后一步，百分比最多显示两位小数。\n"
            "4. 三行正文依次写整体变化、分线和工时结构证据、负责人及下一步核对事项。正文后另附数据来源、月度合计和复核算式。区分能算出的影响和未经证实的原因，不评价个人绩效。只交HR审核，不发送。")
    reuse = ("请把刚才核对过的人效简报写成可复用的Skill草稿。触发语用“起草本月人效简报”。"
             "输入为新月份及上月的产量、工时明细和数据字典。保留主键检查、总量相除、分线加权复核、缺数暂停、三行正文及HR人审。"
             "不保存本次文件路径、月份、样例答案或任何明细。列出更换月份后的复测方法，只展示草稿，不安装。")
    schedule = ("根据刚才的人效简报Skill草稿，拟一份北京时间每月3日09:00起草上月简报的定时方案。"
                "读取上月及其前一个月已确认的明细，缺表或校验失败只拟补数通知。数据齐备时拟简报和给HR复核人的通知，"
                "注明资料位置和待核事项。请同时写出两种通知样例。只展示方案和草稿，不创建任务、不接入系统、不发送。")
    return dict(
        kind="report", mode="data", source="教学模拟", title="场景一｜产量涨了，人效也涨了吗？给厂长写三行简报",
        hook="还在每月手工拼产量表和工时表吗？厂长追问“多做了产品，每个人时也做得更多吗”，你会先看哪一列？",
        scope=["HR月度人效分析", "生产例会简报", "跨产线排班复盘"], tool="豆包工作",
        skills=["读取Excel明细", "按工时加权复核人效", "复用简报写法", "起草定时方案和通知"],
        ability="AI可以核算、写初稿并整理复用步骤。生产主管确认工时和排班原因，HR复核后决定是否发布。",
        prepare=f"上传《{STUDENT}》，只用月度明细和数据字典。交一份给厂长的三行简报，另附复核算式。",
        input="请根据这四条记录，说明11月人效比10月如何变化。\n月份｜产线｜合格产量（件）｜人工工时（人时）\n" +
              "\n".join(f"{date.month}月｜{line}｜{q}｜{h}" for date,line,q,h in rows),
        output=brief + "\n\n复核依据为月度明细A2:D5。按月汇总后，" + evidence + "件/人时。",
        followups=[
            ["两条线各自的人效没变，为什么整体反而下降？", f"按工时占比加权。11月为{b.fast:g}×{pct(1-b.weight)}＋{b.slow:g}×{pct(b.weight)}＝{b.rate:g}件/人时，再用总件数除以总人时核对。"],
            ["能据此说慢线员工表现变差了吗？", "先比较两个月慢线的人效和工时占比。把人员归因改为待核实项，请主管对照订单与排班说明工时变化。"],
            ["下月按同一口径出简报时，缺一条工时怎么办？", "把分母检查写入月报规则。缺工时就列出月份和产线，暂停相关人效及环比计算。补齐后复算，确认两种算法一致再交主管。"]],
        compare=[
            ["判断人效", f"产量增长{output_growth}，就说人效增长{output_growth}。", f"工时增长{hour_growth}。按总件数除以总人时，人效下降{decline}。"],
            ["合并两线", f"把两线人效简单平均，两个月都是{(b.fast+b.slow)/2:g}件/人时。", f"按实际工时合并，{evidence}件/人时。"],
            ["提出行动", "看到整体下降就要求慢线全员提速。", f"{shift}，分线人效未变。先核对排班和订单。"]],
        takeaway="判断人效先核对总工时，再看工时分配。总产量增加时，每个人时的产出仍可能下降。",
        transfer_question="只有工厂能用这套月报写法吗？",
        transfers=[["客服周报", "改用解决工单数和在线人时，按业务队列检查工时占比，再解释每人时解决量。"],
                   ["仓库日报", "改用拣货件数和拣货人时，按库区复核。缺工时时先请班组长补录。"]],
        principle="当各组产出单位一致、投入可以相加时，先算总产出除以总投入，再用各组投入占比解释整体变化。",
        short=short, full=full,
        steps=[
            ["写简报", "上传学生版，复制指令，核对表中分母。", short, brief + "\n复核算式为" + evidence + "。"],
            ["固化为Skill", "保留已核对的算法，去掉具体月份和数值。", reuse,
             "Skill草稿《起草本月人效简报》接收相邻两月明细和字典。先验月份与产线，再按总量计算并分线加权核对。缺数退回补录，齐备后交三行简报及算式给HR。用新月份复测两种情况。"],
            ["定时起草与通知", "核对拟定的运行时间、审核人和缺数处理。", schedule,
             "方案草稿为北京时间每月3日09:00核对上两个月。齐备时拟发给HR“上月人效初稿请查阅月报草稿目录，请核对工时与排班说明”。缺数时拟发给生产主管“上月慢线工时缺失，请核实并补录”。未设置定时任务，未发送。"]],
        tip=f"新开对话，只粘贴去掉样例数值的Skill草稿，上传《{EXERCISE}》。先记录第一轮回复，再向教练领取补录单。不要上传老师版或上一轮结论。",
        challenge=f"请用《{EXERCISE}》起草12月人效简报。先说明哪些结论有依据、还需要什么资料。收到补录单后，复算整体人效和环比并列出算式。",
        answer=answer, coach=["先让各组展示三行简报，并圈出结论的分母。", "卡住时只示范如何合计11月两条线的工时。", "让同伴说明缺一条工时会影响哪几项指标，再发换月练习。"],
        assets=[["学员","素材/"+STUDENT,"主练习，含任务卡、月度明细和数据字典。"],
                ["变题","素材/"+EXERCISE,"换月独立练习，先单独上传这份表。"],
                ["教练","素材/"+SUPPLEMENT,"学员说明缺项后再发放，只补一条工时。"],
                ["教练","素材/"+TEACHER,"含主练习原表、计算复核、教练答案和换月评分。"],
                ["成品","素材/"+BRIEF,"三行简报草稿，附来源和分母核对。"]])

def sheet(book, name, widths, rows):
    ws = book.create_sheet(name)
    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = ws.page_setup.fitToHeight = 1
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    for i, row in enumerate(rows, 1):
        ws.append(row)
        lines = 1
        for cell, width in zip(ws[i], widths):
            value = cell.value
            formula = cell.data_type == "f"
            if isinstance(value, str) and not formula:
                lines = max(lines, sum(max(1, math.ceil(len(s)*2.25/(width-3))) for s in value.splitlines()))
            cell.font = Font(name="微软雅黑", size=10, bold=i == 1 or cell.column == 1,
                             color="FFFFFF" if i == 1 else "123D35" if cell.column == 1 else "203A41")
            cell.fill = PatternFill("solid", fgColor="12594C" if i == 1 else
                                    "FFF1CB" if value is None else "EFF7F5" if i % 2 == 0 else "FFFFFF")
            cell.border = Border(bottom=Side(style="thin", color="D6E7E3"))
            cell.alignment = Alignment(horizontal="center" if i == 1 else "right" if
                                       formula or isinstance(value, (int, datetime)) else "left",
                                       vertical="center", wrap_text=True, indent=0 if i == 1 else 1)
            if isinstance(value, datetime):
                cell.number_format = 'yyyy"年"m"月"'
        ws.row_dimensions[i].height = max(29, 18*lines+10)
    return ws


def workbook(path, rows, data, teacher=False, challenge=False):
    book = Workbook()
    book.remove(book.active)
    book.properties.title = "教学模拟｜" + path.stem
    tasks = [("教学模拟", "HR人效简报练习", "交付要求"),
             ("准备", "查看月度明细和数据字典，确认两个月份、两条产线和各字段的单位。", "每月每线一条记录，核查完整性。"),
             ("第一轮", "写给厂长。比较当月与上月合格产量、工时和人效，解释分线情况。" if not challenge else
              "比较12月与11月。标出可用数据和无法核实的项目，并写出需要追问的问题。", "列明依据。数据缺失先向生产主管核实。"),
             ("第二轮", "核对两线人效和工时占比，检查整体结果能否还原。" if not challenge else
              "收到教练补录单后，核对月份和产线，在副本补数并重算。", "三行分别写变化、证据和行动。附算式，交HR复核。")]
    if not challenge:
        tasks.append(("复用", "将核对步骤写成可换月份的Skill草稿，再拟每月定时起草和通知方案。", "分别说明数据完整和缺项时的处理。只交草稿。"))
    sheet(book, "任务卡", [17,55,42], tasks)
    sheet(book, "月度明细", [21,18,26,30], [
        ("月份","产线","合格产量（件）","人工工时（人时）"), *rows]).auto_filter.ref = "A1:D5"
    sheet(book, "数据字典", [22,35,59], [
        ("字段或指标","含义和单位","核对方法"),
        ("月份、产线","自然月，按月初日期记录。快线、慢线为模拟产线。","两列共同确定唯一记录。两月每月均应覆盖两条线。"),
        ("合格产量","当月验收合格件数，可为零。","两线生产同规格产品。排除返工重复计数和不合格件。"),
        ("人工工时","直接生产人员实际投入的人时，含加班。","按实际投入产线归集，不重复计入。空白表示未报，非正工时需核实。"),
        ("人效","每人时合格件数。","同一统计范围的合格总件数÷总人时。缺数据时暂停对应计算。"),
        ("工时占比","本线工时占当月总工时的比例。","分子分母使用同月工时。两条线的占比之和应为100%。"),
        ("环比","本月相对上月的变化率。","本月值÷上月值－1。上月为零时不可算，最后一步再四舍五入。")])
    if teacher:
        sheet(book, "教练答案", [20,96], [("环节","教学模拟，以下为原始数据的参考答案"),
            ("三行简报",data["output"]),*[(f"追问{i}", q+"\n"+a) for i,(q,a) in enumerate(data["followups"],1)],("常见误判",data["compare"][1][1]),
            ("换月判分",data["answer"]),("带教提示","\n".join(data["coach"])),("示范指令",data["short"])])
        checks = [("月份","总件数","总人时","件/人时","快线人效","慢线人效","慢线工时占比","加权复核差")]
        for i, month in enumerate(MONTHS[:2],2):
            m = "'月度明细'!"
            criterion = f"{m}$A$2:$A$5,A{i}"
            def subtotal(col, line=None):
                filters = criterion + (f',{m}$B$2:$B$5,"{line}"' if line else "")
                return f"SUMIFS({m}${col}$2:${col}$5,{filters})"
            qty, hours = subtotal("C"), subtotal("D")
            fh, sh = (subtotal("D", line) for line in LINES)
            checks.append((datetime(2026,month[0],1),
                f'=IF(COUNTIFS({criterion},{m}$C$2:$C$5,"<>",{m}$C$2:$C$5,">=0")=2,{qty},"待核")',
                f'=IF(AND(COUNTIFS({criterion},{m}$D$2:$D$5,">0")=2,{fh}>0,{sh}>0),{hours},"待核")',
                f'=IF(COUNT(B{i}:C{i})=2,B{i}/C{i},"待核")',
                f'=IF(COUNT(D{i}),{subtotal("C","快线")}/{fh},"待核")',
                f'=IF(COUNT(D{i}),{subtotal("C","慢线")}/{sh},"待核")',
                f'=IF(COUNT(C{i}),{sh}/C{i},"待核")',
                f'=IF(COUNT(D{i}),ROUND(E{i}*(1-G{i})+F{i}*G{i}-D{i},10),"待核")'))
        checks.append(("环比",*(f'=IF(AND(COUNT({col}2:{col}3)=2,{col}2>0),{col}3/{col}2-1,"待核")' for col in "BCDEF")))
        ws = sheet(book, "计算复核", [18,12,12,14,14,14,19,17], checks)
        for ref in ("G2","G3","B4","C4","D4","E4","F4"):
            ws[ref].number_format = "0.0%"
        book.active = book["教练答案"]
    with path.open("xb") as out:
        book.save(out)
    saved = load_workbook(path)
    assert list(saved["月度明细"].values)[1:] == rows
    assert ("教练答案" in saved.sheetnames) == teacher
    if teacher:
        assert saved["计算复核"]["D3"].data_type == "f"
        assert saved["教练答案"]["B2"].value == data["output"]
    saved.close()


def build(root):
    rows = records(MONTHS[:2])
    alt = records(MONTHS[1:])
    incomplete = alt[:-1] + [(*alt[-1][:3],None)]
    a,b,c = [calculate(records([m])) for m in MONTHS]
    assert (a.fast,a.slow) == (b.fast,b.slow) and b.weight > a.weight
    assert all(math.isclose(x.rate,x.fast*(1-x.weight)+x.slow*x.weight) for x in (a,b,c))
    try:
        calculate(incomplete[2:])
    except ValueError:
        pass
    else:
        raise AssertionError("缺工时未暂停")
    data = case_data(rows, alt, a, b, c)
    root.mkdir(parents=True, exist_ok=False)
    dest = root/"素材"
    dest.mkdir()
    workbook(dest/STUDENT,rows,data)
    workbook(dest/EXERCISE,incomplete,data,challenge=True)
    workbook(dest/TEACHER,rows,data,teacher=True)
    for path, content in [
        (dest/SUPPLEMENT, f"教学模拟｜生产主管补录单\n2026年12月慢线实际人工工时为{alt[-1][3]}人时。仅补此项，其他字段保持原记录。"),
        (dest/BRIEF,"教学模拟｜2026年11月人效简报｜供HR复核\n\n"+data["output"]),
        (root/"case.json",json.dumps(data,ensure_ascii=False,indent=2))]:
        with path.open("x",encoding="utf-8") as out:
            out.write(content+"\n")
    loaded = json.loads((root/"case.json").read_text(encoding="utf-8"))
    assert all((root/file).stat().st_size for _,file,_ in loaded["assets"])
    print(root/"case.json")
    print(data["output"], data["answer"], "三份工作簿回读通过，加权复核差为零。",sep="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True,help="尚不存在的输出目录")
    args = parser.parse_args()
    try:
        build(args.out)
    except FileExistsError as exc:
        parser.error(f"目标已存在，未覆盖。请指定新目录。{exc.filename}")
