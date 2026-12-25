"""教学模拟 · 离线生成 MES 培训案例。依赖 openpyxl。
python build_dashboard_sample.py --out 新目录
"""
import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


TEAMS = ("装配一班", "装配二班", "调试班")
PASS, CHECK, TRAIN = "已合格", "先补证", "应补训"
LABELS = (PASS, CHECK, TRAIN)
LIMIT = 80
STUDENT = "MES培训台账_学员.xlsx"
TEACHER = "MES培训台账_教练.xlsx"
BOARD = "MES培训看板.html"


def simulate():
    rng = random.Random(42)
    people, exams = [], []
    for i in range(1, 49):
        code = f"M{i:03}"
        team = TEAMS[0 if i <= 18 else 1 if i <= 34 else 2]
        people.append((code, team, "MES工单报工", "2026-11"))
        if i in (10, 37, 47):
            continue
        score = rng.randint(81, 99)
        if i in (20, 36, 43, 48):
            score = rng.randint(62, 79)
        elif i == 17:
            score = LIMIT
        elif i == 22:
            score = 100
        status = "已签认"
        if i in (28, 45):
            score, status = (72 if i == 28 else None), "待签认"
        exams.append((f"R{500+i}", code, f"2026-11-{10+i%7:02}", score, status))
    exams.extend(exams[i] for i in (1, 18, 26))
    exams.sort(key=lambda r: r[2])
    return people, exams


def reconcile(people, exams):
    by_id, lines = {}, defaultdict(list)
    for n, row in enumerate(exams, 2):
        key = row[0]
        if key in by_id and by_id[key] != row:
            raise ValueError(f"{key}同号冲突，交培训主管核查")
        by_id[key] = row
        lines[row[1]].append(n)
    lookup = {r[1]: r for r in by_id.values()}
    assert len(lookup) == len(by_id)
    assert len(set(p[0] for p in people)) == len(people)
    assert set(lookup) <= {p[0] for p in people}
    result = []
    for n, (code, team, *_rest) in enumerate(people, 2):
        key, _, date, score, status = lookup.get(code, ("无", code, "", None, "无记录"))
        verified = status == "已签认" and score is not None
        verdict = (PASS if score >= LIMIT else TRAIN) if verified else CHECK
        proof = f"名册{n}行 / " + ("考核记录" + "、".join(map(str, lines[code])) + "行" if lines[code] else "考核记录无匹配")
        result.append((code, team, key, date, score, status, verdict, proof))
    return result


def summary(rows):
    c = Counter(r[6] for r in rows)
    assert sum(c[s] for s in LABELS) == len(rows)
    # 百分比按千分位整数四舍五入，避免不同软件在 81.25% 处舍入不一。
    tenths = (2000 * c[PASS] + len(rows)) // (2 * len(rows))
    return [len(rows), *(c[s] for s in LABELS), f"{tenths / 10:.1f}%"]


def sheet(book, title, names, widths, rows, height=25):
    ws = book.create_sheet(title)
    ws.append(names)
    for record in rows:
        ws.append(record)
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.showGridLines = False
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    for n, row in enumerate(ws, 1):
        ws.row_dimensions[n].height = 32 if n == 1 else height
        for cell in row:
            cell.font = Font(name="微软雅黑", size=11, bold=n == 1, color="FFFFFF" if n == 1 else "153D36")
            cell.fill = PatternFill("solid", fgColor="145846" if n == 1 else "F0F7F4" if n % 2 else "FFFFFF")
            cell.border = Border(bottom=Side(style="thin", color="DAE7E1"))
            cell.alignment = Alignment(vertical="center", wrap_text=True, indent=1)


def books(folder, people, exams, rows, case):
    wb = Workbook()
    wb.remove(wb.active)
    sheet(wb, "实操任务卡", ["教学模拟", "11月MES工单报工培训 · 截至11月30日"], [19, 85], [
        ("任务一", "培训主管要安排下周的补训。先写下你打算报多少人，并圈出一条依据。"),
        ("任务二", "按班组核对名册与考核记录，做一页能筛选、能回查原始行的本地看板。"),
        ("任务三", "请同伴换一个班组验算。保留初稿，说清修订了哪项判断。"),
        ("边界", "只读教学数据。名单由主管复核，不发送通知，不写回系统。")], 42)
    sheet(wb, "名册", ["工号", "班组", "必修课", "应训月"], [16, 20, 25, 20], people)
    sheet(wb, "考核记录", ["记录号", "工号", "考核日期", "实操分", "审核状态"], [16, 16, 22, 15, 18], exams)
    sheet(wb, "判定规则", ["字段", "教学模拟 · 本期执行口径"], [19, 85], [
        ("范围", "当月该课程每人应考一次。名册中每个工号只计一人，考核表只含本期记录。"),
        ("记录号", "同号完全一致的重发计一次，保留全部原始行号。同号冲突或同人多次考试，停判交主管。"),
        ("签认与成绩", f"百分制。已签认且分数达到{LIMIT}分为合格，已签认且低于{LIMIT}分需补训。"),
        ("待补证", "无考核记录、缺分或未签认先向班组补证。缺分不得填零。"),
        ("合格率", "已确认合格人数÷筛选班组应训人数。仅筛明细时保持分母不变。")], 44)
    wb.save(folder / STUDENT)
    sheet(wb, "指标速查", ["班组", "应训", *LABELS, "合格率"], [20, 13, 14, 14, 14, 16],
          [[t, *summary([r for r in rows if t == "全体" or r[1] == t])] for t in ("全体", *TEAMS)])
    sheet(wb, "逐人复核", ["工号", "班组", "记录号", "日期", "分数", "签认", "处理", "来源"], [14, 17, 15, 17, 11, 14, 14, 44], rows)
    sheet(wb, "埋点与答案", ["观察点", "常见初稿", "核验后"], [18, 42, 64], case["compare"], 68)
    sheet(wb, "教学动线", ["环节", "操作与验收"], [18, 94],
          [(s[0], s[1]+"。"+s[3]) for s in case["steps"]] +
          [("课堂指令", case["short"]), ("变题", case["challenge"]), ("答案", case["answer"])], 95)
    wb.save(folder / TEACHER)
    wb.close()
    for name, count in ((STUDENT, 4), (TEACHER, 8)):
        saved = load_workbook(folder / name, read_only=True)
        assert len(saved.sheetnames) == count
        assert list(saved["名册"].values)[1:] == people
        assert list(saved["考核记录"].values)[1:] == exams
        saved.close()

def build_case(people, exams, rows):
    n, ok, check, train, rate = summary(rows)
    distinct = len(set(exams))
    dup = len(exams) - distinct
    raw_failed = sum(r[4] == "已签认" and r[3] < LIMIT for r in exams)
    change = ("R537", "M037", "2026-11-29", 76, "已签认")
    revised = reconcile(people, exams + [change])
    _, _, new_check, new_train, new_rate = summary(revised)
    team = [r for r in rows if r[1] == TEAMS[-1]]
    tn, tok, tc, tt, tr = summary(team)
    ids = lambda label: "、".join(r[0] for r in rows if r[6] == label)
    selected = [r for r in rows if r[0] in ("M010","M020","M028")]
    short = (f"只读《{STUDENT}》，按工号从名册匹配考核，同号同内容去重，冲突停判。已签认满{LIMIT}分合格，"
             "低于线补训，缺记录、缺分或待签认先补证。做单文件离线HTML看板，按班组算合格人数占应训人数比例，"
             "按状态筛明细并标原行，交主管复核，不外发、不回写。")
    return dict(
        kind="dashboard", mode="data", title="场景二｜MES培训看板，谁要补证，谁要补训？", source="教学模拟",
        hook="还在按成绩表逐行点人数吗？主管明天要排补训，找不到成绩的人也要排进去吗？",
        scope=["制造业新系统上线培训", "班组实操复核", "必修课补训排期"],
        tool="可读Excel并生成HTML的AI助手", skills=["跨表匹配与去重","分组复算与明细筛选","区分证据缺口和补训需求"],
        ability="AI核对工号、生成分组看板和两份待办。班组核实缺失的凭证，培训主管确认补训安排。",
        prepare=f"提供《{STUDENT}》中的名册、考核记录和判定规则。先手写一份名单，再交一页本地可筛选的HTML看板。",
        input=(f"11月MES工单报工，名册{n}人，考核导出{len(exams)}行。主管问下周该给谁留补训名额？\n"
               + "\n".join(f"{r[0]}｜{r[2]}｜{r[4] if r[4] is not None else '空'}｜{r[5]}｜{r[7]}" for r in selected)),
        output=(f"应训{n}人，已合格{ok}人，合格率{rate}。\n先补证{check}人，{ids(CHECK)}。\n"
                f"应补训{train}人，{ids(TRAIN)}。\n依据为名册工号和考核签认记录，逐人行号见看板。名单待主管复核。"),
        followups=[
            ["两表行数相同，能说明人人都有考核记录吗？", f"按记录号去掉{dup}行重发，再按工号回查名册，列出{n-distinct}名没有匹配记录的学员。"],
            ["有分数的M028为什么也要先补证？", "打开M028的考核记录核对签认状态。签认前先找班组补证，确认补训名单里没有这名学员。"],
            ["只看调试班的补训名单，班组合格率应该跟着变吗？", f"切换补训筛选，只缩小明细范围。按调试班全体应训人数复算，确认合格率仍为{tok}÷{tn}＝{tr}。"]],
        compare=[
            ["记录覆盖",f"考核表{len(exams)}行，推定全员都有成绩。",f"按记录号去重后{distinct}条，名册有{n-distinct}人无匹配。"],
            ["重复报送",f"按低分且已签认的行数排{raw_failed}个名额。",f"R520重发，M020只计一次，实际应补训{train}人。"],
            ["补训名单",f"把未确认合格的{n-ok}人全部排进补训。",f"分列{check}人补证、{train}人补训。M028虽低于合格线，仍待签认。"]],
        takeaway="先用名册找齐人，再用签认记录决定下一步。缺凭证的人先补证。",
        transfer_question="这张看板只能核对培训吗？",
        transfers=[["设备点检","工号换成设备编号。缺点检单先查证，已确认异常才列入维修候选。"],
                   ["门店巡检","名册换成应巡门店，缺照片先补材料，已核准的问题才进入整改清单。"]],
        principle="有完整应查清单和明确认定规则时，先核覆盖范围，再把证据缺失与确认异常分开处理。",
        short=short,
        full=(f"你是培训专员，主管要据此排下周补训。只读《{STUDENT}》的名册、考核记录、判定规则，范围是11月MES工单报工。\n"
              "以名册工号为底表核对唯一性，按记录号检查重发。完全相同仅计一次并保留原行号。遇同号冲突、同人多考或名册外工号，"
              "列出证据向主管提问，暂停相关判断和最终汇总。\n"
              f"左连接考核。缺记录、缺分、待签认归先补证，不填零。已签认且达到{LIMIT}分归已合格，已签认低于{LIMIT}分归应补训。"
              "三类人数相加必须等于应训人数，合格率按已合格人数除以应训人数，百分比四舍五入保留一位小数。\n"
              "生成手机和电脑能离线打开的单文件HTML。按班组联动人数和合格率，按处理状态只筛明细，展示工号、班组、分数、签认、"
              "处理建议、记录号和来源行。缺记录标无匹配。换班复算，检查重发不会增加人数。仅供培训主管复核，不发通知、不回写系统。"),
        steps=[
            ["核对覆盖","数原始行，再按记录号查重",f"只读《{STUDENT}》的名册与考核记录。同号同内容计一次，冲突停判。列出重发行数和无记录工号。",
             f"重发{dup}行，无记录工号为"+"、".join(r[0] for r in rows if r[5]=="无记录")+"。"],
            ["复核名单","对照已签认和待签认两条低分记录",f"用《{STUDENT}》按判定规则和工号匹配，去重后分列合格、补证、补训。逐人标来源，缺证不判低分，交主管复核。",
             f"合格{ok}人、补证{check}人、补训{train}人，三项合计{n}人。"],
            ["筛选验算","选择调试班，再筛应补训",short,f"调试班应训{tn}人、合格{tok}人、补证{tc}人、补训{tt}人。筛补训后仅显示{tt}行，合格率保持{tr}。"]],
        tip="开新对话，仅上传学员表副本并粘贴完整指令。先验总数，再换班和状态。不要上传教练表或参考看板。",
        challenge=f"在副本的考核记录末行补入{'、'.join(map(str,change))}。请同伴独立更新看板，解释两张待办名单和合格率如何变化。",
        answer=f"新增记录{change[0]}已签认，M037从补证转补训。全体补证{new_check}人，补训{new_train}人，合格率仍为{new_rate}。工号及凭证、两组人数、合格率及分母各核一项，三项全对通过。",
        coach=["请两组展示去重前后的记录数。", "卡住时只示范回查M020的两行，人数由学员判断。", "切换筛选前后，分别核对名单和指标分母。"],
        assets=[["学员","素材/"+STUDENT,"任务、名册、考核记录与口径"],["教练","素材/"+TEACHER,"同源数据、逐人核验及教学动线"],["成品","素材/"+BOARD,"班组和状态可筛选的离线看板"]])

PAGE = """<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MES培训看板 · 教学模拟</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f5f1;font:15px/1.55 "Microsoft YaHei",sans-serif;color:#163831}
main{max-width:1110px;margin:auto;padding:34px 28px}header,article{border-radius:18px;padding:25px}
header{background:#123d36;color:white}small{color:#c3e9db;letter-spacing:.09em}h1{font-size:30px;margin:6px 0 17px}
.flex,.controls{display:flex;gap:15px;align-items:center;justify-content:space-between;flex-wrap:wrap}
select,button{border:1px solid #a3bcb2;border-radius:8px;padding:9px 12px;font:inherit;background:white;color:#163831;cursor:pointer}
select{margin-left:6px}button:hover{background:#e4f5ef}article{background:white;margin-top:17px}h2{font-size:19px;margin:0}
#cards{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:8px}
#cards div{padding:4px 15px;border-left:3px solid #4a7169}b{display:block;font-size:31px;line-height:1.3;font-variant-numeric:tabular-nums}
#bar{height:12px;display:flex;overflow:hidden;border-radius:6px;gap:2px;margin:21px 0 13px}
p{margin:8px 0 0;color:#48635e}#rows{margin-top:15px}.line{display:grid;grid-template-columns:1fr 1fr 1fr 1.2fr 1fr 1fr 2.7fr;align-items:center;border-top:1px solid #deebe5;padding:12px;gap:8px}
.line:first-child{background:#edf5f1;border:0;font-weight:bold}.line span:last-child{font-size:13px;color:#4e665e}
em{font-style:normal;font-weight:bold}footer{font-size:13px;color:#46645a;padding:16px 5px}
@media(max-width:1180px){main{padding:20px}article{padding:20px}.line{padding:10px 3px}}
@media(max-width:760px){main{padding:12px}header,article{padding:16px}h1{font-size:23px}#cards{grid-template-columns:1fr 1fr;gap:15px}
.line:first-child{display:none}.line{grid-template-columns:1fr 1fr 1fr;gap:5px}.line span:last-child{grid-column:1/-1}
.line span:nth-child(4):before{content:"分数 "}.controls{gap:8px}b{font-size:26px}.line span:first-child{font-weight:bold}}
@media(max-width:360px){body{font-size:14px}h1{font-size:20px}article,header{padding:13px}select,button{padding:7px}}
</style>
<main><header><small>教学模拟　/　2026年11月30日</small><div class="flex"><h1>MES工单报工 · 培训看板</h1>
<label>班组<select id="team"><option value="">全部班组</option></select></label></div>先向班组核实缺失凭证，补训安排由主管确认。</header>
<article aria-live="polite"><div id="cards"></div><div id="bar"></div><p id="note"></p></article>
<article><div class="flex"><h2 id="total"></h2><div class="controls"><label>处理<select id="status"><option value="">全部状态</option></select></label>
<button id="reset">重置</button></div></div><p>状态仅筛选下方明细。行号对应学员表，重发记录保留全部出处。</p>
<div id="rows"></div></article><footer>口径　按名册工号计人。已签认且达到__LIMIT__分为合格，低于该分数应补训。无记录、缺分或待签认先补证。仅供复核。</footer></main>
<script>
const data=__ROWS__, labels=__LABELS__, colors=['#11725c','#976200','#b33d33'];
const get=id=>document.getElementById(id),team=get('team'),state=get('status');
for(const value of new Set(data.map(r=>r[1])))team.add(new Option(value,value));
for(const value of labels)state.add(new Option(value,value));
function render(){
 const all=data.filter(r=>!team.value||r[1]===team.value),shown=all.filter(r=>!state.value||r[6]===state.value);
 const counts=labels.map(s=>all.filter(r=>r[6]===s).length);
 const rate=(Math.round(1000*counts[0]/all.length)/10).toFixed(1)+'%';
 get('cards').innerHTML='<div>应训人数<b>'+all.length+'</b></div>'+labels.map((s,i)=>'<div style="border-color:'+colors[i]+'">'+s+'<b style="color:'+colors[i]+'">'+counts[i]+'</b></div>').join('');
 get('bar').innerHTML=counts.map((c,i)=>c?'<span style="flex:'+c+';background:'+colors[i]+'"></span>':'').join('');
 get('note').textContent=(team.value||'全体')+'合格率 '+rate+'　已合格 '+counts[0]+' 人 ÷ 应训 '+all.length+' 人';
 get('total').textContent=(state.value||'考核明细')+' · '+shown.length+'人';
 const head='<div class="line"><span>工号</span><span>班组</span><span>记录号</span><span>实操分</span><span>审核</span><span>处理</span><span>来源</span></div>';
 get('rows').innerHTML=head+(shown.map(r=>'<div class="line">'+[r[0],r[1],r[2],r[4]??'—',r[5]].map(v=>'<span>'+v+'</span>').join('')+'<em style="color:'+colors[labels.indexOf(r[6])]+'">'+r[6]+'</em><span>'+r[7]+'</span></div>').join('')||'<p>本班组没有该状态的记录。</p>');
}
team.onchange=state.onchange=render;
get('reset').onclick=()=>{team.value=state.value='';render()};
render();
</script></html>"""


def main():
    parser = argparse.ArgumentParser(description="生成教学模拟数据与离线MES看板")
    parser.add_argument("--out", required=True, type=Path, help="全新目录，已存在则停止")
    out = parser.parse_args().out
    if out.exists():
        parser.error("目录已存在。请另选新目录，原文件保留。")
    people, exams = simulate()
    rows = reconcile(people, exams)
    case = build_case(people, exams, rows)
    out.mkdir(parents=True)
    folder = out / "素材"
    folder.mkdir()
    books(folder, people, exams, rows, case)
    page = PAGE.replace("__ROWS__", json.dumps(rows, ensure_ascii=False)).replace(
        "__LABELS__", json.dumps(LABELS, ensure_ascii=False)).replace("__LIMIT__", str(LIMIT))
    (folder / BOARD).write_text(page, encoding="utf-8")
    (out / "case.json").write_text(json.dumps(case, ensure_ascii=False, indent=2), encoding="utf-8")
    print(case["output"])
    print("原始行、去重后", len(exams), len(set(exams)), "人数勾稽差", len(rows)-sum(summary(rows)[1:4]))
    print(case["answer"])


if __name__ == "__main__":
    main()
