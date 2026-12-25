# -*- coding: utf-8 -*-
"""案例1 学生版 / 老师版 Excel 生成：数字全部由脚本从数据计算，不手写"""
import json, os, io
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

D = os.path.dirname(os.path.abspath(__file__))
raw = io.open(os.path.join(D, 'data.js'), encoding='utf-8').read()
DATA = json.loads(raw[raw.index('=')+1:].strip().rstrip(';'))

RED = "B01F24"; REDL = "FDECEB"; GREY = "FAF8F6"; INK = "1C1917"
thin = Side(style='thin', color="D8D3CC")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
H_FONT = Font(name='微软雅黑', size=10.5, bold=True, color="FFFFFF")
H_FILL = PatternFill('solid', fgColor=RED)
T_FONT = Font(name='微软雅黑', size=11, bold=True)
N_FONT = Font(name='微软雅黑', size=10)
S_FONT = Font(name='微软雅黑', size=9, color="6B6560")

def style_header(ws, row, ncol):
    for c in range(1, ncol+1):
        cell = ws.cell(row, c)
        cell.font = H_FONT; cell.fill = H_FILL; cell.border = BOX
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[row].height = 30

def title(ws, text, sub=''):
    ws['A1'] = text; ws['A1'].font = Font(name='微软雅黑', size=14, bold=True, color=RED)
    if sub:
        ws['A2'] = sub; ws['A2'].font = S_FONT

def write_ledger(ws, p, with_formula, start_row=4):
    cols = p['columns']
    for j, c in enumerate(cols, 1):
        ws.cell(start_row, j, c['label'])
        ws.column_dimensions[get_column_letter(j)].width = max(11, c['w']/7.5)
    style_header(ws, start_row, len(cols))
    ws.freeze_panes = ws.cell(start_row+1, 2)

    rows = p['hist']
    for i, r in enumerate(rows):
        rr = start_row + 1 + i
        for j, c in enumerate(cols, 1):
            k = c['k']
            if c['type'] == 'calc':
                if with_formula:
                    ws.cell(rr, j, calc_formula(p['key'], c['formula'], rr))
                else:
                    ws.cell(rr, j, None)
            else:
                ws.cell(rr, j, r.get(k, ''))
            cell = ws.cell(rr, j)
            cell.font = N_FONT; cell.border = BOX
            if c['type'] in ('number', 'calc'):
                cell.alignment = Alignment(horizontal='right')
                if c.get('money'):
                    cell.number_format = '#,##0'
                    if c['type'] == 'calc':
                        cell.fill = PatternFill('solid', fgColor=GREY)
            else:
                cell.alignment = Alignment(horizontal='left', vertical='center')
    # 留 12 行空行
    last = start_row + len(rows)
    for i in range(1, 13):
        rr = last + i
        for j, c in enumerate(cols, 1):
            cell = ws.cell(rr, j)
            cell.border = BOX; cell.font = N_FONT
            if c['type'] == 'calc' and with_formula:
                cell.value = calc_formula(p['key'], c['formula'], rr)
                cell.number_format = '#,##0' if c.get('money') else 'General'
                cell.fill = PatternFill('solid', fgColor=GREY)
    return start_row + len(rows) + 12

def calc_formula(key, f, r):
    if f == 'qty*price':        return f'=IF(D{r}="","",D{r}*E{r})'
    if f == 'cqty-done':        return f'=IF(D{r}="","",D{r}-E{r})'
    if f == 'cqty*price':       return f'=IF(D{r}="","",D{r}*G{r})'
    if f == 'done-sysqty':      return f'=IF(E{r}="","",E{r}-I{r})'
    if f == 'lots*10':          return f'=IF(D{r}="","",D{r}*10)'
    if f == 'side_pnl':         return f'=IF(OR(F{r}="",G{r}=""),"",IF(C{r}="买",1,-1)*(G{r}-F{r})*E{r})'
    return ''

# ================= 学生版 =================
def build_student():
    wb = Workbook()
    ws = wb.active; ws.title = '任务卡'
    title(ws, '案例1 · 成交信息自动成台账（学员版）', '教学模拟 · 一期 · 多表联动台账自动化')
    ws.column_dimensions['A'].width = 14
    ws.column_dimensions['B'].width = 96

    lines = [
        ('', ''),
        ('你的角色', '你是模拟贸易企业业务助理。每天在微信群里收到一堆格式不一的成交消息，要整理成台账，还要算钱、对账、算盈亏。'),
        ('', ''),
        ('三本账', '本工作簿里有三本台账，分别是三个同事的真实场景，三本账的字段和算法都不一样——请三人一组，各认领一本。'),
        ('  A 本', '经办甲｜现货采购台账：算金额、按客户汇总。'),
        ('  B 本', '经办乙｜合同执行台账：算剩余、跟系统对差异、抓超发。'),
        ('  C 本', '经办丙｜期货持仓台账：算吨数、算浮动盈亏、平仓行不能算。'),
        ('', ''),
        ('任务1', '打开「①原始信息」，把你自己那本账对应的群消息，抄到台账最后一行开始的位置，一行一条。'),
        ('任务2', '把灰色底的计算列补齐。算不出来先别问，先试，错的比空着的值钱。'),
        ('任务3', '找出这三类问题，写在「问题记录」页：① 哪条缺字段 ② 哪条和前面重复 ③ 哪条单位不对。'),
        ('', ''),
        ('硬要求', '计算列不许手打数字，必须写公式。手打的一律不算完成——因为明天群消息还会来，手打的下次还得重打。'),
        ('', ''),
        ('提示', '算金额：=D5*E5　　按客户汇总：=SUMIFS(F:F,B:B,"厦门甲方饲料")　　包换吨：1包=50公斤'),
        ('', ''),
        ('时间', '40 分钟。做完不要交，等老师统一投屏对答案。'),
    ]
    r = 3
    for a, b in lines:
        if a:
            ws.cell(r, 1, a).font = Font(name='微软雅黑', size=10, bold=True, color=RED)
            ws.cell(r, 1).alignment = Alignment(vertical='top')
        if b:
            ws.cell(r, 2, b).font = Font(name='微软雅黑', size=10)
            ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical='top')
            ws.row_dimensions[r].height = 34 if len(b) < 60 else 48
        r += 1

    ws2 = wb.create_sheet('①原始信息')
    title(ws2, '原始群消息（原样，不要改）', '每行一条，格式故意混乱：日期写法不一、缺单价、包和吨混用、"追加"含义不明')
    ws2.column_dimensions['A'].width = 6
    ws2.column_dimensions['B'].width = 14
    ws2.column_dimensions['C'].width = 76
    for j, h in enumerate(['#', '属于谁', '原文'], 1):
        ws2.cell(4, j, h)
    style_header(ws2, 4, 3)
    r = 5
    for p in DATA['profiles']:
        for line in p['raw']:
            ws2.cell(r, 1, r-4).font = N_FONT
            ws2.cell(r, 2, p['name']).font = N_FONT
            ws2.cell(r, 3, line).font = Font(name='Consolas', size=10)
            for j in range(1, 4):
                ws2.cell(r, j).border = BOX
            r += 1
    ws2.freeze_panes = 'A5'

    for idx, (p, sheet) in enumerate(zip(DATA['profiles'], ['②台账-经办甲', '③台账-经办乙', '④台账-经办丙'])):
        ws = wb.create_sheet(sheet)
        title(ws, p['ledger_name'] + '（' + p['name'] + '）', p['dept'] + '｜' + p['post'] + '｜计算列留空，自己补')
        write_ledger(ws, p, with_formula=False)

    ws5 = wb.create_sheet('⑤主数据')
    title(ws5, '主数据（客户 / 品名 / 仓库）', '写公式时要用，别把客户名写错一个字，否则汇总对不上')
    r = 4
    for p in DATA['profiles'][:1]:
        for lst_name, lst in [('客户', p['customers']), ('品名', p['products']), ('交割库', p['warehouses'])]:
            ws5.cell(r, 1, lst_name).font = T_FONT
            r += 1
            for v in lst:
                ws5.cell(r, 1, v).font = N_FONT
                r += 1
    ws5.column_dimensions['A'].width = 20

    ws6 = wb.create_sheet('问题记录')
    title(ws6, '你发现的问题', '三类：缺字段 / 重复 / 单位不对。写清是哪一条、哪一行')
    for j, h in enumerate(['类型', '第几条（或第几行）', '具体什么样', '你怎么处理的'], 1):
        ws6.cell(4, j, h)
    style_header(ws6, 4, 4)
    for w, col in zip([16, 18, 42, 32], 'ABCD'):
        ws6.column_dimensions[col].width = w

    out = os.path.join(D, '教学模拟案例1-台账自动化-学生版.xlsx')
    wb.save(out); return out

# ================= 老师版 =================
def build_teacher():
    wb = Workbook()
    ws = wb.active; ws.title = '讲解动线'
    title(ws, '案例1 · 成交信息自动成台账（老师版）', '教学模拟 · 一期 · 含参考答案与埋点说明')
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 100
    lines = [
        ('00-05', '开场：投屏「①原始信息」第一屏，只问一句——"这些消息，你们平时怎么看？" 让他们自己说出"乱"。别说答案。'),
        ('05-10', '算账：三条消息随手心算，问全场答案。一定有人算错金额、有人把"4000包"当4000吨。这一刻不纠正，先记下来。'),
        ('10-40', '实操：三人一组，各领一本账。老师巡场，只回答"公式怎么写"，不回答"数字是多少"。'),
        ('40-50', '对答案：投屏「参考答案」，逐本对。三个反转依次打出去（见「埋点与讲解」）。'),
        ('50-60', '收口：把计算列全部改成公式，演示"改一个数量，金额自己变"。落到一句话——台账不是记下来的，是长出来的。'),
    ]
    r = 4
    for a, b in lines:
        ws.cell(r, 1, a).font = Font(name='微软雅黑', size=10, bold=True, color=RED)
        ws.cell(r, 2, b).font = Font(name='微软雅黑', size=10)
        ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical='top')
        ws.row_dimensions[r].height = 42
        r += 1

    ws2 = wb.create_sheet('参考答案')
    title(ws2, '参考答案（计算列已填，公式可直接点开看）', '所有数字由脚本从台账数据计算，非手填')
    r = 4
    for p in DATA['profiles']:
        ws2.cell(r, 1, p['ledger_name'] + '｜' + p['name']).font = Font(name='微软雅黑', size=11, bold=True, color=RED)
        r += 1
        hdr = r
        cols = p['columns']
        for j, c in enumerate(cols, 1):
            ws2.cell(hdr, j, c['label'])
            ws2.column_dimensions[get_column_letter(j)].width = max(10, c['w']/7.5)
        style_header(ws2, hdr, len(cols))
        r += 1
        for row in p['hist']:
            vals = []
            for c in cols:
                if c['type'] == 'calc':
                    v = compute(p['key'], c['formula'], row)
                    vals.append(v)
                else:
                    vals.append(row.get(c['k'], ''))
            for j, (c, v) in enumerate(zip(cols, vals), 1):
                cell = ws2.cell(r, j, v)
                cell.font = N_FONT; cell.border = BOX
                if c['type'] in ('number', 'calc'):
                    cell.alignment = Alignment(horizontal='right')
                    if c.get('money'): cell.number_format = '#,##0'
            r += 1
        # 小计行
        ws2.cell(r, 1, '小计').font = Font(name='微软雅黑', size=10, bold=True)
        for j, c in enumerate(cols, 1):
            if c.get('k') in ('qty', 'amt', 'cqty', 'done', 'left', 'tons', 'pnl', 'lots'):
                total = sum((compute(p['key'], cc['formula'], row) if cc['type'] == 'calc' else (row.get(cc['k']) or 0))
                            for row in p['hist'] for cc in [c] if cc['k'] == c['k'])
                cell = ws2.cell(r, j, total)
                cell.font = Font(name='微软雅黑', size=10, bold=True, color=RED)
                cell.number_format = '#,##0' if c.get('money') else 'General'
                cell.alignment = Alignment(horizontal='right')
                cell.fill = PatternFill('solid', fgColor=REDL)
                cell.border = BOX
        r += 3

    ws3 = wb.create_sheet('埋点与讲解')
    title(ws3, '埋点清单与讲解话术', '每个坑都是设计出来的，讲的时候一个个打出去')
    for j, h in enumerate(['编号', '属于谁', '埋的是什么', '学员会怎么做错', '正确做法', '讲的时候怎么说'], 1):
        ws3.cell(4, j, h)
    style_header(ws3, 4, 6)
    traps = [
        ('坑1', '经办甲', '第5条「福州丁方 DDGS 80吨 海沧」没有单价',
         '随手填一个估的价，或者直接跳过这条',
         '标红"缺单价"，回去问业务，不许猜',
         '问全场："这条你们填多少钱？" 一定有人填了。追问："这个数哪来的？" 让他自己说出"估的"。台账里最贵的错不是算错，是编的。'),
        ('坑2', '经办甲', '第7条「4000包 3200」单位是包，不是吨',
         '直接当 4000 吨记账，金额放大 50 倍',
         '4000×0.05=200 吨，并在备注写"由包换算"',
         '先别说话，让他们自己算金额。算出来 1280 万，全场会笑。然后说：这 1280 万如果发出去了，是什么后果。'),
        ('坑3', '经办甲', '第1条与第8条完全重复（同日同客户同量同价）',
         '两条都录，台账多算 200 吨、63.6 万',
         '按"客户+品名+数量+单价"四字段判重，留一条',
         '这个坑最值钱：它不是"粗心"，是"没有判重规则"。让他们说出判重该用哪几个字段。'),
        ('坑4', '经办甲', '第4条「追加豆粕 150吨」',
         '要么合并到原行改数量，要么忘了录',
         '新增一行，备注"追加单"，保留原始成交痕迹',
         '讲原则：台账是流水，不是余额。合并了就查不到历史。'),
        ('坑5', '经办乙', '第5条（DY2411-016）合同量120吨，已发130吨',
         '照抄，剩余算出 -10 不吭声',
         '剩余为负即"超发"，必须报，不能让它静静躺着',
         '问："剩余 -10 吨，是算错了还是真超发了？" 大多数人第一反应是"我算错了"，去改数字。这就是台账变成假账的开始。'),
        ('坑6', '经办乙', '第1条合同号 DY2411-008 与历史第8行重复',
         '以为是新合同，多录一条',
         '合同号是一单一次，重复=改版或错录，必须回查',
         '讲：合同号是台账的身份证。身份证重号，后面所有对账全是错的。'),
        ('坑7', '经办丙', '第5条「卖 12手 平仓」',
         '照样算浮动盈亏，把已平的仓又算一遍',
         '平仓行不计持仓，盈亏转已实现',
         '问："平了仓还挂在持仓里，会怎么样？" 引出"敞口虚高"。'),
        ('坑8', '经办丙', '买卖方向决定盈亏符号',
         '一律用（最新价-成交价），卖单全算反',
         '买单 +1，卖单 -1',
         '这个错最隐蔽：数字算得出来，结果全是反的。让他们看到"合计浮盈"从正变负那一刻。'),
    ]
    r = 5
    for t in traps:
        for j, v in enumerate(t, 1):
            cell = ws3.cell(r, j, v)
            cell.font = N_FONT; cell.border = BOX
            cell.alignment = Alignment(wrap_text=True, vertical='top')
        ws3.row_dimensions[r].height = 62
        r += 1
    for w, col in zip([7, 11, 30, 26, 30, 52], 'ABCDEF'):
        ws3.column_dimensions[col].width = w

    ws4 = wb.create_sheet('公式速查')
    title(ws4, 'Excel 公式速查', '学员卡在公式时，直接给这三行，别多讲')
    formulas = [
        ('算金额', '=D5*E5', '数量 × 单价，别手打数字'),
        ('按客户汇总', '=SUMIFS(F:F,B:B,"厦门甲方饲料")', '条件求和：F列金额，B列客户'),
        ('按品名汇总', '=SUMIFS(F:F,C:C,"豆粕43%")', '换条件列就行'),
        ('包换吨', '=4000*0.05', '1包=50公斤=0.05吨'),
        ('算剩余', '=D5-E5', '合同量 − 已执行'),
        ('判超发', '=IF(E5>D5,"超发","")', '已执行大于合同量就报'),
        ('算差异', '=E5-I5', '已执行 − 系统执行，不为0就要查'),
        ('跨表匹配', '=XLOOKUP(A5,合同表!A:A,合同表!D:D)', '旧版Excel用 VLOOKUP(A5,合同表!A:D,4,0)'),
        ('算吨数', '=D5*10', '期货1手=10吨'),
        ('算浮盈', '=IF(C5="买",1,-1)*(G5-F5)*E5', '方向系数决定正负'),
        ('清点重复', '=COUNTIFS(B:B,B5,C:C,C5,D:D,D5,E:E,E5)>1', '四个字段一起判重'),
        ('条件格式标红', '开始→条件格式→新建规则→使用公式：=$F5<0', '剩余为负自动变红'),
    ]
    for j, h in enumerate(['要做什么', '公式', '说明'], 1):
        ws4.cell(4, j, h)
    style_header(ws4, 4, 3)
    r = 5
    for a, b, c in formulas:
        ws4.cell(r, 1, a).font = N_FONT
        ws4.cell(r, 2, b).font = Font(name='Consolas', size=10)
        ws4.cell(r, 3, c).font = S_FONT
        for j in range(1, 4):
            ws4.cell(r, j).border = BOX
            ws4.cell(r, j).alignment = Alignment(vertical='center', wrap_text=True)
        r += 1
    for w, col in zip([16, 46, 40], 'ABC'):
        ws4.column_dimensions[col].width = w

    out = os.path.join(D, '教学模拟案例1-台账自动化-老师版.xlsx')
    wb.save(out); return out

def compute(key, f, r):
    g = lambda k: float(r.get(k) or 0)
    if f == 'qty*price':   return round(g('qty')*g('price'), 2)
    if f == 'cqty-done':   return round(g('cqty')-g('done'), 2)
    if f == 'cqty*price':  return round(g('cqty')*g('price'), 2)
    if f == 'done-sysqty': return round(g('done')-g('sysqty'), 2)
    if f == 'lots*10':     return round(g('lots')*10, 2)
    if f == 'side_pnl':
        if str(r.get('todo','')).startswith('已平仓'): return 0
        d = g('settle') - g('price')
        return round((-d if r.get('side')=='卖' else d) * g('lots') * 10, 2)
    return 0

if __name__ == '__main__':
    print(build_student())
    print(build_teacher())
