"""招聘面试跟进教学样例。只需 Python 3.9+ 标准库。换题先改底稿、消息与回执，再同步教学提问。"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path
from html import escape
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET

DAY = "2026-12-24"
CUT = "16:00"
BASE = [
    ["I01", "C31", "运营", "一面", "面试官甲", "12:00"],
    ["I02", "C32", "产品", "复面", "面试官乙", "14:00"],
    ["I03", "C33", "运营", "一面", "面试官丙", "15:00"],
    ["I09", "C39", "产品", "一面", "面试官壬", "14:30"],
]
MAIL = [
    ["M01", "09:10", "招聘群", "刚面完，I04，C34，运营一面，面试官丁，请在11:00前交评价。"],
    ["M02", "09:18", "招聘群", "重发一下，I04，C34，运营一面，面试官丁，请在11:00前交评价。"],
    ["M03", "10:03", "业务群", "I03这场，C33，运营一面，我这边登记的是面试官戊，15:00前交评价。"],
    ["M04", "10:30", "招聘群", "还有一场I05，C35，设计一面，13:30前交评价。谁负责来着？"],
    ["M05", "11:12", "招聘群", "I06刚结束，C36，产品一面，面试官己，下午五点前交评价。"],
    ["M06", "13:10", "业务群", "补一场I07，C37，设计复面，面试官庚，15:30前交评价。"],
    ["M07", "13:45", "招聘群", "I08，C38，运营一面，面试官辛，16:00前交评价。"],
]
RECEIPTS = [
    ["R01", "12:10", "面试官甲", "I01 收到，开完会再补评价。"],
    ["R02", "14:25", "评价系统", "I02 评价已入库，凭证 P802。"],
    ["R03", "14:55", "招聘专员", "I04 已发催评，今天请勿重复提醒。"],
    ["R04", "15:12", "面试官庚", "I07 我点了提交，麻烦看看有没有入库。"],
]
EXTRA = ["R05", "15:58", "评价系统", "I07 评价已入库，凭证 P807。"]
COLS = ["面试编号", "候选代号", "岗位", "轮次", "负责人", "评价截止", "证据编号", "最新回执", "跟进状态", "下一步"]
RULES = [
    ["教学模拟", f"招聘面试协调跟进台账。全部事件和截止时间均在{DAY}，按北京时间{CUT}盘点。"],
    ["收件", "底稿是09:00已完成面试、尚无评价入库的记录。每条消息单独提取，保留编号、岗位、轮次、负责人和截止时间。"],
    ["合并", "面试编号唯一。重发只并入来源。缺项标待补，负责人冲突保留底稿、另记新值。两类均转招聘专员核实，暂停催评。"],
    ["回写", "仅评价系统给出入库凭证才办结。面试官回复或自报提交，均暂停重复提醒，转人工核验。当天已经催过就不再催。"],
    ["催评", f"排除以上情形后，截止时间早于{CUT}才拟催评草稿。恰好到点仍等候。请招聘专员确认后再发送，本练习不发送、不做录用判断。"],
    ["交付", "先完成抽取和合并，保存一份。第二轮拿到回执再更新状态、列出异常和草稿。用各状态之和复核面试总数。"],
]
ACTIONS = {"待核实":"招聘专员核实负责人", "已办结":"留存入库凭证", "已回复":"人工核验入库，暂停提醒",
           "已催评":"今天不再提醒", "待催评":"拟稿待人工确认", "未超时":"到期后复查"}


def pick(pattern, text):
    hit = re.search(pattern, text)
    return hit.group() if hit else "待补"


def extract(text):
    return [pick(p, text.replace("下午五点", "17:00")) for p in
            (r"I\d+", r"C\d+", "运营|产品|设计", "一面|复面", r"面试官[甲乙丙丁戊己庚辛]", r"\d\d:\d\d")]


def calculate(receipts):
    book = {r[0]: r + ["底稿", "无"] for r in BASE}
    for mid, _, _, text in MAIL:
        fields = extract(text)
        key = fields[0]
        if key not in book:
            book[key] = fields + [mid, "无"]
        else:
            row = book[key]
            row[6] += "、" + mid
            if fields[4] != row[4]:
                row[4] += "／" + fields[4]
    for rid, t, author, text in receipts:
        if t <= CUT:
            row = book[pick(r"I\d+", text)]
            row[6] += "、" + rid
            row[7] = (pick(r"P\d+", text) if author == "评价系统" and "已入库" in text
                      else "已催评" if "已发催评" in text else "已回复")
    for r in book.values():
        if "待补" in r or "／" in r[4]:
            status = "待核实"
        elif r[7].startswith("P"):
            status = "已办结"
        elif r[7] != "无":
            status = r[7]
        else:
            status = "待催评" if r[5] < CUT else "未超时"
        r.extend([status, ACTIONS[status]])
    return list(book.values())


def summary(rows):
    counts = Counter(r[8] for r in rows)
    return f"共{len(rows)}场，" + "、".join(f"{s}{counts[s]}场" for s in ACTIONS) + "。"


def draft(r):
    return f"{r[4]}您好，{r[0]}的面试评价原定{r[5]}前提交，目前还没看到入库凭证。烦请补交，若已提交请告知凭证号，谢谢。"


# 仅写本示例所用的 OOXML 子集。独立运行时不需要安装 Excel 或第三方库。
NS = "http://schemas.openxmlformats.org/"
MAIN = NS + "spreadsheetml/2006/main"
REL = NS + "officeDocument/2006/relationships"


def xlsx(path, sheets):
    def links(pairs):
        return '<Relationships xmlns="'+NS+'package/2006/relationships">' + ''.join(
            f'<Relationship Id="rId{i}" Type="{REL}/{typ}" Target="{target}"/>'
            for i, (typ, target) in enumerate(pairs, 1)) + '</Relationships>'
    def xf(font, fill, align):
        return (f'<xf fontId="{font}" fillId="{fill}" numFmtId="0" borderId="0" xfId="0" applyAlignment="1" applyFill="1" applyFont="1">'
                f'<alignment horizontal="{align}" vertical="center" wrapText="1"/></xf>')
    styles = (f'<styleSheet xmlns="{MAIN}"><fonts count="2">'
              '<font><sz val="10"/><name val="Microsoft YaHei"/></font>'
              '<font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Microsoft YaHei"/></font></fonts>'
              '<fills count="5"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>' +
              ''.join(f'<fill><patternFill patternType="solid"><fgColor rgb="FF{c}"/></patternFill></fill>' for c in ["12445A","ECF1F4","D7F3EC"]) +
              '</fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
              '<cellXfs count="4">'+xf(0,0,"left")+xf(1,2,"center")+xf(0,3,"left")+xf(0,4,"left")+
              '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
    mime = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'
    with ZipFile(path, "x", ZIP_DEFLATED) as z:
        z.writestr("_rels/.rels", links([("officeDocument","xl/workbook.xml")]))
        z.writestr("xl/styles.xml", styles)
        parts = [("workbook.xml","sheet.main"), ("styles.xml","styles")]
        tabs, refs = [], []
        for i, (title, widths, rows) in enumerate(sheets,1):
            target = f"worksheets/sheet{i}.xml"
            parts.append((target, "worksheet"))
            tabs.append(f'<sheet name="{escape(title)}" sheetId="{i}" r:id="rId{i}"/>')
            refs.append(("worksheet", target))
            cols = ''.join(f'<col min="{j}" max="{j}" width="{w}" customWidth="1"/>' for j,w in enumerate(widths,1))
            body = []
            for n, row in enumerate(rows,1):
                total = row[0] == "小计"
                height = 32 if n == 1 else max(36, 19 * max(1+int(len(str(x))*2.3/widths[j]) for j,x in enumerate(row)))
                cells = []
                for j, value in enumerate(row):
                    style = 1 if n==1 else 3 if total else 2 if j>=8 else 0
                    prefix = f'<c r="{chr(65+j)}{n}" s="{style}"'
                    if isinstance(value, tuple):
                        cells.append(prefix+f'><f>{escape(value[0])}</f><v>{value[1]}</v></c>')
                    else:
                        cells.append(prefix+f' t="inlineStr"><is><t>{escape(value)}</t></is></c>')
                body.append(f'<row r="{n}" ht="{height}" customHeight="1">'+''.join(cells)+'</row>')
            z.writestr("xl/"+target,f'<worksheet xmlns="{MAIN}"><sheetViews><sheetView workbookViewId="0">'
                       '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
                       f'<cols>{cols}</cols><sheetData>'+''.join(body)+'</sheetData></worksheet>')
        z.writestr("xl/workbook.xml",f'<workbook xmlns="{MAIN}" xmlns:r="{REL}"><sheets>'+''.join(tabs)+'</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",links(refs+[("styles","styles.xml")]))
        z.writestr("[Content_Types].xml", f'<Types xmlns="{NS}package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>' +
                   ''.join(f'<Override PartName="/xl/{part}" ContentType="{mime}{typ}+xml"/>' for part,typ in parts) + '</Types>')


def books(folder, rows):
    widths = [14,14,12,12,28,14,24,14,14,33]
    blank = lambda n: [[""]*n for _ in range(12)]
    xlsx(folder/"面试跟进_学生版.xlsx", [
        ("任务卡", [20,94], [["环节","面试跟进练习"],*RULES]),
        ("①原始信息", [12,14,16,85], [["消息编号","时间","来源","消息原文"],*MAIL]),
        ("②逐条抽取", [14,*widths[:6]], [["消息编号",*COLS[:6]],*blank(7)]),
        ("③跟进台账", widths, [COLS,*blank(len(COLS))]),
        ("④催评草稿", [15,16,75,18], [["面试编号","收件人","拟发正文","人工确认"],*blank(4)]),
        ("⑤台账底稿", widths[:6], [COLS[:6],*BASE]),
        ("问题记录", [15,20,42,36], [["面试编号","证据编号","待核实事项","下一步"],*blank(4)])])
    counts = Counter(r[8] for r in rows)
    end = len(rows)+1
    subtotal = ["小计", (f"COUNTA(A2:A{end})",len(rows))]
    for s in ACTIONS:
        subtotal += [s,(f'COUNTIF(I2:I{end},"{s}")',counts[s])]
    xlsx(folder/"面试跟进_老师版.xlsx", [
        ("讲解动线",[16,91],[["用时","教学模拟，按段演示"],["0–10分钟","只发学生版。先请大家圈出面试编号，不要说答案。"],
          ["10–25分钟","逐条提取，先分清消息数与面试场次。"],["25–35分钟","比对底稿，保留负责人冲突的两份证据。"],
          ["35–50分钟","发第二轮回执，逐条核实能否办结，拟写催评草稿。"],["50–60分钟",summary(rows)],["草稿示例",next(draft(r) for r in rows if r[8]=="待催评")]]),
        ("参考答案",widths+[15,14,14,14],[COLS+["","","",""],*rows,subtotal]),
        ("埋点与讲解",[14,14,23,22,30,46],[["编号","面试编号","易错点","常见误判","正确操作","现场追问"],
        ["M02","I04","群里重发","新增面试","合并消息编号","重发会让候选人多面一次吗？"],
        ["M03","I03","负责人不一致","后发覆盖原值","保留丙和戊，找专员核实","哪一条消息证明已经换人？"],
        ["M04","I05","负责人缺失","照搬上一位","标待补，暂停催评","直接发给上一位会发生什么？"],
        ["R01、R04","I01、I07","已回复但无凭证","直接办结","暂停提醒，人工核验","面试官点了提交，系统收到了吗？"],
        ["R03","I04","当天已催","再发一次","今天停催","两条群消息要发两次提醒吗？"],
        ["M07","I08","恰好到点","立即催评","严格早于盘点时间才催","16点整算已经超过16点吗？"]]),
        ("公式速查",[20,62,46],[["用途","可复制的Excel公式","说明"],["场次", "="+subtotal[1][0],"在参考答案表统计编号。"],
        ["待催评",f'=COUNTIF(I2:I{end},"待催评")',"只统计符合全部条件的场次。"],["状态核对",f'=SUM(D{end+1},F{end+1},H{end+1},J{end+1},L{end+1},N{end+1})=B{end+1}',"六类之和应等于场次。"]])])

HTML = r"""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>面试跟进实训台</title>
<style>*{box-sizing:border-box}body{max-width:1210px;margin:auto;padding:30px;color:#15394b;background:#faf9f5;font:16px/1.65 "Microsoft YaHei",sans-serif}
h1{margin:6px 0 14px}small{color:#006558;font-weight:bold}button,textarea,select{font:inherit;border:1px solid #bfd2d4;background:white;border-radius:6px;padding:7px;color:inherit}button{cursor:pointer;padding:8px 15px;margin:5px 3px 5px 0}button:hover,.go{background:#07594f;color:white}
textarea{width:100%;min-height:185px;font-size:14px}section{overflow:auto;border-radius:8px}table{border-collapse:collapse;white-space:nowrap;width:100%;background:white;font-size:14px}th,td{padding:10px;border-bottom:1px solid #dae3e2;text-align:left}th{background:#e4ebeb}tr[data-s="待核实"]{background:#ffe6e3}tr[data-s="待催评"]{background:#fff0cd}tr[data-s="已回复"]{background:#e3effe}tr.new td:first-child{color:#006558;font-weight:bold;border-left:4px solid #008276}
output,pre{display:block;white-space:pre-wrap;font:inherit;padding:12px 0}output{font-weight:bold}details{margin:12px 0}summary{cursor:pointer}#warn{color:#983923}
@media(max-width:1180px){body{padding:22px}}@media(max-width:760px){body{padding:14px}h1{font-size:25px}button{font-size:14px}textarea{min-height:240px}}@media(max-width:360px){body{padding:9px}h1{font-size:22px}}</style>
<small>博AI　/　招聘协调　/　教学模拟</small><h1>哪些面试还要催评价？</h1>
<p>先看底稿，再解析消息。核对后载入回执，按 16:00 的进度拟稿。仅在本页模拟，刷新后重置。</p>
<details><summary>查看处理规则和台账底稿</summary><pre id="guide"></pre></details>
<label for="mail">第一轮　收件箱（每行一条，请使用本例原文，可调整顺序或删减）</label>
<textarea id="mail"></textarea>
<button id="parse" class="go">解析并合并</button><button id="apply" disabled>第二轮　载入回执</button>
<button id="csv" disabled>导出 CSV</button><button id="xls" disabled>导出 Excel 兼容表</button>
<div id="warn" role="alert"></div><details id="receipts" hidden><summary>查看回执原文</summary><pre id="reply"></pre></details>
<output id="metrics" aria-live="polite"></output><section id="grid"></section><pre id="note"></pre>
<script>
window.CASE_DATA=__DATA__;
const d=window.CASE_DATA,$=id=>document.getElementById(id), lines=a=>a.map(r=>r.join('　')).join('\n');
$('guide').textContent=lines(d.rules)+'\n\n'+lines([d.columns.slice(0,6),...d.base]);
$('mail').value=lines(d.mail);$('reply').textContent=lines(d.receipts);
let rows=[],done=false;
function merge(){
 let list=$('mail').value.trim().split(/\r?\n/).filter(Boolean), selected=new Set();
 for(let line of list){
  let item=d.mail.find(r=>line.trim()===r[3]||line.trim()===r.join('　'));
  if(!item){$('warn').textContent='存在样例以外的消息。请粘贴原文并人工复核。';return}
  selected.add(item[0]);
 }
 $('warn').textContent='';done=false;$('receipts').hidden=true;$('apply').disabled=false;
 let book=new Map(d.base.map(r=>[r[0],[...r,'底稿','无']]));
 for(let [id,,,raw] of d.mail){
  if(!selected.has(id))continue;
  let fields=[/I\d+/,/C\d+/,/运营|产品|设计/,/一面|复面/,/面试官[甲乙丙丁戊己庚辛]/,/\d\d:\d\d/].map(p=>raw.replace('下午五点','17:00').match(p)?.[0]||'待补');
  let key=fields[0],old=book.get(key);
  if(old){old[6]+='、'+id;if(old[4]!==fields[4])old[4]+='／'+fields[4]}
  else book.set(key,[...fields,id,'无']);
 }
 rows=[...book.values()];render();
}
function apply(){
 done=true;$('receipts').hidden=false;$('receipts').open=true;$('apply').disabled=true;
 for(let [id,time,who,raw] of d.receipts){
  let r=rows.find(r=>r[0]===raw.match(/I\d+/)[0]);if(!r||time>d.cut)continue;
  r[6]+='、'+id;r[7]=who==='评价系统'&&raw.includes('已入库')?raw.match(/P\d+/)[0]:raw.includes('已发催评')?'已催评':'已回复';
 }
 render();
}
function render(){
 let table=document.createElement('table');let h=table.insertRow();
 for(let label of d.columns){let th=document.createElement('th');th.textContent=label;h.append(th)}
 for(let r of rows){
  let s=r[4].includes('／')||r[4]==='待补'?'待核实':!done?'待回执':r[7].startsWith('P')?'已办结':r[7]!=='无'?r[7]:r[5]<d.cut?'待催评':'未超时';
  r[8]=s;r[9]=d.actions[s]||'先核对回执';let tr=table.insertRow();tr.dataset.s=s;if(!r[6].includes('底稿'))tr.className='new';
  r.forEach((x,j)=>{let td=tr.insertCell();td.textContent=x;if(j===5){let input=document.createElement('input');input.type='time';input.value=x;input.setAttribute('aria-label',r[0]+'截止时间');input.onchange=()=>{if(input.value)r[5]=input.value;render()};td.replaceChildren(input)}})
 }
 $('metrics').textContent='共'+rows.length+'场，'+(done?Object.keys(d.actions):['待核实','待回执']).map(s=>s+rows.filter(r=>r[8]===s).length+'场').join('、')+'。';
 $('grid').replaceChildren(table);$('note').textContent='绿色竖线标出新增面试。可调整截止时间试算。'+(done?'\n催评草稿（仅供人工确认）\n'+(rows.filter(r=>r[8]==='待催评').map(r=>r[4]+'您好，'+r[0]+'的面试评价原定'+r[5]+'前提交，目前还没看到入库凭证。烦请补交，若已提交请告知凭证号，谢谢。').join('\n')||'暂无'):'');
 $('csv').disabled=$('xls').disabled=false;
}
function download(excel){
 let a=document.createElement('a'),t=$('grid').firstChild.cloneNode(true);
 t.querySelectorAll('input').forEach(i=>i.replaceWith(i.value));
 let content=excel?'<meta charset="utf-8">'+t.outerHTML:[d.columns,...rows].map(r=>r.map(x=>'"'+x.replace(/"/g,'""')+'"').join(',')).join('\r\n');
 a.href=URL.createObjectURL(new Blob(['\ufeff',content],{type:excel?'application/vnd.ms-excel':'text/csv'}));a.download='面试跟进.'+(excel?'xls':'csv');a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
$('parse').onclick=merge;$('apply').onclick=apply;$('csv').onclick=()=>download(false);$('xls').onclick=()=>download(true);
$('mail').oninput=()=>{$('apply').disabled=$('csv').disabled=$('xls').disabled=true;$('grid').replaceChildren();$('metrics').textContent=$('note').textContent='';$('receipts').hidden=true;};
</script></html>"""


def make_case(rows):
    first = "面试跟进_学生版.xlsx"
    second = "第二轮回执.txt"
    short = f"先读《{first}》，按面试编号抽取、查重并保留来源。缺项和冲突交人工核实，先停等《{second}》。拿到后按任务卡16:00口径回写，仅有入库凭证才办结。回复或已催暂停再催，只给逾期且符合条件的记录拟稿，交招聘专员审核。输出台账、草稿与分项小计，不发送、不判断录用。"
    full = (f"你是招聘协调助理。请依据《{first}》为招聘专员准备{DAY}的面试评价跟进清单。"
            "把①原始信息逐条填入②逐条抽取，记录消息编号、面试编号、候选代号、岗位、轮次、负责人、截止时间。"
            "从⑤台账底稿复制出工作副本，以面试编号为唯一键，重发合并证据编号，不重复新增。缺项写待补，负责人冲突并列两值，不覆盖底稿。将这两类记入问题记录，暂停催评。"
            f"第一轮给出变更清单后停下。收到《{second}》后，按面试编号关联截至北京时间16:00的回执。"
            "只有评价系统入库凭证才能办结，口头回复和自报提交标已回复、人工核验，当天催过标已催评，均暂停再催。"
            "其余场次仅截止时间严格早于16:00时标待催评，到点或未到点均标未超时。"
            "按③跟进台账字段逐行输出，每行带来源和下一步。将草稿填入④催评草稿，列出六种状态小计，核对底稿加新增等于去重场次且等于分项之和。"
            "若编号无法匹配或数字不平，单列原因并暂停对应操作。交招聘专员核准后再处理，禁止发消息、修改正式系统或判断录用。")
    result = summary(rows)
    msg = next(draft(r) for r in rows if r[8]=="待催评")
    changed = calculate(RECEIPTS+[EXTRA])
    return dict(kind="flow", mode="ledger", title="场景四｜招聘面试协调跟进台账",source="教学模拟",
        hook="面试官说“已提交”，就能把这场面试划掉吗？下午四点，你准备给谁发提醒？",
        pains=["招聘群里重发一次，台账就多出一场。","面试官回了消息，系统却查不到评价。再催怕打扰，划掉又怕漏。"],
        scope=["招聘专员整理面试记录","用人部门跟进评价回收"],tool="豆包工作",skills=["消息抽取","按编号去重","回执核对","催评拟稿"],
        ability="AI整理记录、对照凭证并拟稿。招聘专员确认负责人、核实入库和批准发送，录用由业务负责人决定。",
        prepare=f"首轮仅上传《{first}》。保留初稿后再提供《{second}》，交回跟进台账、异常记录和待审草稿。",
        input="底稿　"+"　".join(BASE[-1])+"\n"+"\n".join("　".join(r) for r in [MAIL[0], MAIL[1], MAIL[5], RECEIPTS[2], RECEIPTS[3]]),
        output=result+"\nI04合并M01和M02，R03表明今天已催。I07有R04回复，先核验入库。\n待审草稿　"+msg,
        followups=[
            ["面试官说已经提交，I07能办结吗？", "把R04与R02对照。I07只有回复，缺少入库凭证，保留已回复状态并交专员核验。"],
            ["I07还没办结，到了催评时间要不要再催？", "检查回复和入库两个状态。I07已有回复，先暂停催评，核对待审草稿中没有I07。"],
            ["同一批消息再导入一次，怎样避免多建一行或重复催评？", "按面试编号匹配原行，按来源编号查重，再查当天催评记录。复跑后仍是9场，I04只有一行，I07不新增催评草稿。"]],
        compare=[["重发","M01、M02各建一行，I04出现两次。","两条来源合并到I04。R03表明已催，今天不再发。"],
                 ["回执","看到R04就把I07写成已办结。","I07保留已回复，暂停再催。I02有R02和P802，可以办结。"],
                 ["到点","M07写着16:00，四点整就给I08发提醒。","I08恰好到点，仍未超时。I07截止15:30且有回复，也先停催。"]],
        takeaway="一场面试只留一行。回消息可以暂停催评，评价入库才办结。",
        transfer_question="只有招聘团队需要区分回复和办结吗？",
        transfers=[["培训回执","将面试编号换成报名编号，按签到记录核实到场。"],["设备报修","沿用工单编号查重，以验收记录确认修复。"]],
        principle="有唯一编号和可查凭证时，可以分别记录对方的回复和事情的办理进度。",
        short=short,full=full,
        steps=[["收件与抽取","只上传学生版，逐条查看消息。",f"阅读《{first}》任务卡，将①原始信息逐条填入②逐条抽取。保留原消息编号，缺失写待补，暂不合并或催评。",f"{len(MAIL)}条原消息逐一保留。M04负责人待补，M05截止时间归一为17:00。"],
               ["查重与更新","对照底稿，检查合并前后的行数。","以⑤台账底稿为起点，按面试编号合并刚才的抽取结果。重发保留两条来源，缺项与冲突写入问题记录，不能覆盖旧值。列出新增数和总场次，等待回执。",f"底稿{len(BASE)}场，新增{len(rows)-len(BASE)}场。I04只建一行。I03保留丙与戊，I05缺负责人。"],
               ["回写回执","再上传第二轮回执，核对来源。",f"合并《{second}》。已入库并有系统凭证才办结，已回复转人工核验，当天已催暂停再催。逐行列出依据，暂不拟稿。","I02凭P802办结。I01、I07已回复，I04今天已催。"],
               ["催评与交接","筛出需要发给专员审核的草稿。","按任务卡16:00严格超时口径，仅为无异常、无回复、未催过且未入库的逾期场次拟稿。按③④字段交付，核对各状态之和，禁止发送或做录用决定。",result+"\n"+msg]],
        tip="开新对话只上传学生版，先核对是否停在等待回执。再上传回执，对照老师版。实训台可离线复演，修改截止时间后观察变化。",
        challenge="追加一条模拟回执“"+"　".join(EXTRA)+"”。盘点时刻不变。请重算状态，说明哪行发生变化，是否需要新草稿。",
        answer=summary(changed)+"I07由已回复转已办结，保留R04，补记R05和P807。草稿不变。状态、凭证、草稿各核对一项，每项1分。",
        coach=["先让各组圈出已回复和已办结的记录。", "卡住时只并排展示R02和R04，暂不发新回执。", "现场只核对草稿和记录数，保留每个状态的证据。"],
        assets=[["学员","素材/"+first,"第一轮。原始消息、台账底稿、规则与空白练习表。"],["后发","素材/"+second,"第二轮。完成查重后才发放。"],
                ["教练","素材/面试跟进_老师版.xlsx","讲解动线、参考答案、易错点和公式。"],["成品","素材/面试跟进实训台.html","离线解析本例消息，载入回执、试算截止时间并导出。"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    rows=calculate(RECEIPTS)
    assert len(rows)==len({r[0] for r in BASE}|{extract(r[3])[0] for r in MAIL})
    assert [r[0] for r in rows if r[8]=="待催评"]==["I09"]
    data=dict(base=BASE,mail=MAIL,receipts=RECEIPTS,columns=COLS,cut=CUT,rules=RULES,actions=ACTIONS)
    manifest=make_case(rows)
    out.mkdir(parents=True,exist_ok=False)
    folder=out/"素材"
    folder.mkdir()
    books(folder,rows)
    (folder/"第二轮回执.txt").write_text("教学模拟　"+DAY+"　第二轮回执\n"+"\n".join("　".join(r) for r in RECEIPTS),encoding="utf-8")
    page=HTML.replace("__DATA__",json.dumps(data,ensure_ascii=False).replace("<",r"\u003c"))
    (folder/"面试跟进实训台.html").write_text(page,encoding="utf-8")
    for f in folder.glob("*.xlsx"):
        with ZipFile(f) as z:
            for name in z.namelist():
                ET.fromstring(z.read(name))
            if "老师版" in f.name:
                sheet=ET.fromstring(z.read("xl/worksheets/sheet2.xml"))
                totals=[int(e.text) for e in sheet.findall(".//{*}row")[-1].findall(".//{*}v")]
                assert totals==[len(rows)]+[sum(r[8]==s for r in rows) for s in ACTIONS]
                assert totals[0]==sum(totals[1:])
    assert len(page.encode())<100000
    assert all((out/a[1]).is_file() for a in manifest["assets"])
    (out/"case.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(summary(rows),out)


if __name__=="__main__":
    main()
