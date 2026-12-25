"""Build and verify a complete, offline case handout from one case.json."""
import argparse
import html
import json
import re
import zipfile
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

LAYOUTS = {"report": 3, "dashboard": 2, "skill": 2, "flow": 3}
MODES = ("general", "data", "ledger")
ROLES = ("学员", "教练", "成品")
STUB = re.compile(r"待填(?:写)?|此处填|待补充内容|此处插入|占位符|TODO\b|TBD\b|示例文件名|"
                  r"请粘贴链接|【(?:角色|口径|填入.*?|任务|资料名|材料名|客户名|待.*?|具体.*?|成果|授权资料|读者|负责人)】|\{\{[^{}]+\}\}|^\.{3}$")
TEXT = ("kind mode title source hook tool ability prepare input output takeaway transfer_question "
        "principle short full tip challenge answer").split()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def ready(value, field):
    require(isinstance(value, str) and value.strip() and not STUB.search(value.strip()),
            f"{field} 缺失或仍有占位内容")


def local(root, rel):
    require("\\" not in rel and ":" not in rel and ".." not in Path(rel).parts
            and not Path(rel).is_absolute(), f"请使用包内相对路径 {rel}")
    f = (root / rel).resolve()
    require(f.is_relative_to(root.resolve()) and f.is_file() and f.stat().st_size, f"找不到非空素材 {rel}")
    return f


def validate(c, root):
    for key in TEXT:
        ready(c.get(key), key)
    require(c["kind"] in LAYOUTS and c["mode"] in MODES, "版式或案例类型未知")
    require("?" in c["hook"] or "？" in c["hook"],"请以具体问题开场")
    require(c["input"].strip() != c["output"].strip(), "请展示处理前的输入和实际结果")
    require(len(c["full"].strip()) > len(c["short"].strip()), "课后完整版须展开演示精简版")
    require(c["answer"].strip() != c["challenge"].strip(), "变题缺少对照答案")
    for key, count, width in [
            ("scope", 2, 0), ("skills", 1, 0), ("followups", 3, 2), ("compare", 3, 3),
            ("transfers", 2, 2), ("steps", LAYOUTS[c["kind"]], 4), ("coach", 3, 0),
            ("assets", 3, 3), ("pains", 2 if c["kind"] == "flow" else 0, 0)]:
        rows = c.get(key, [])
        require(isinstance(rows, list) and len(rows) >= count, f"{key} 需要至少 {count} 项")
        for i, row in enumerate(rows, 1):
            if width:
                require(isinstance(row, list) and len(row) == width, f"{key} 第{i}行应有{width}列")
            for item in row if width else [row]:
                ready(item, f"{key} 第{i}行")
    pairs = c["followups"]
    require(len(pairs) == 3, "完整案例固定连续追问3次，迁移和变题另列")
    for question, _ in pairs:
        require("？" in question or "?" in question, "每次追问须写成可以直接提问的问题")
    for column, label in zip(zip(*pairs), ("追问", "答复")):
        keys = {re.sub(r"[\W_]+", "", item.casefold()) for item in column}
        require("" not in keys and len(keys) == 3, f"三次{label}不能空白或重复")
    for label, before, after in c["compare"]:
        require(before.strip() != after.strip(), f"前后没有差异 {label}")
    require(len({r[0] for r in c['compare']}) == len(c['compare']), "对比维度重复")
    require(len({r[2] for r in c["steps"]}) == len(c["steps"]), "每一步需要独立指令")
    roles = {r[0] for r in c["assets"]}
    require(set(ROLES) <= roles <= set(ROLES) | {"后发", "变题"}, "资料须分别标明学员、教练、成品，可附后发或变题材料")
    paths = set()
    books = set()
    for role, rel, label in c["assets"]:
        f = local(root, rel)
        require(f not in paths, f"同一文件重复列入或混用角色 {rel}")
        paths.add(f)
        if f.suffix.lower() == ".xlsx":
            with zipfile.ZipFile(f) as z:
                require(z.testzip() is None, f"工作簿损坏 {rel}")
                sheets = [n.attrib["name"] for n in ET.fromstring(z.read("xl/workbook.xml")).iter()
                          if n.tag.endswith("}sheet")]
                require(sheets, f"没有工作表 {rel}")
                if role in ("学员", "变题", "后发"):
                    require(not re.search("参考答案|埋点|教师|教练|讲解动线|老师版", " ".join(sheets)),
                            "学员工作簿含答案页或教练页")
                books.add(role)
    if c["mode"] in ("data", "ledger"):
        require({"学员", "教练"} <= books, "数据和台账案例须提供独立的学员、教练 XLSX")
    if c["mode"] == "ledger" or c["kind"] == "dashboard":
        require(any(role == "成品" and path.lower().endswith(".html") for role, path, _ in c["assets"]),
                "请附可打开的 HTML 成品")
    require(not any(local(root,p).read_bytes() == local(root,q).read_bytes()
                    for r,p,_ in c["assets"] for t,q,_ in c["assets"]
                    if r == "学员" and t == "教练"), "学员和教练材料不可只改文件名")
    for rel in c.get("previews", []):
        require(local(root, rel).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"), "只引用本地预览图片")


def esc(x):
    return html.escape(str(x), quote=True).replace("\n", "<br>")


def mdcell(x):
    return html.escape(str(x), quote=False).replace("|", "&#124;").replace("\n", "<br>")


def href(rel):
    return quote(rel, safe="/-._")


def resources(c, role, web=False):
    links = []
    for who, rel, desc in c["assets"]:
        if who != role:
            continue
        label = f"{desc} · {Path(rel).name}"
        links.append(f'<a href="{href(rel)}">{esc(label)}</a>' if web else
                     f'[{mdcell(label)}](<{href(rel)}>)')
    return ("<br>" if web else "  \n").join(links)


def prompt(text):
    return '<div class="command"><button type="button">复制指令</button><pre>' + html.escape(text) + '</pre></div>'


def render(c):
    md, web = [], []
    def put(m, h):
        md.append(m)
        web.append(h)
    def title(text, rank=2):
        put("#" * rank + " " + text, f"<h{rank}>{esc(text)}</h{rank}>")
    def para(x):
        put(x, "<p>" + esc(x) + "</p>")
    def note(key, desc, symbol="💡"):
        put(f"> {symbol} **{key}**  \n> " + desc.replace("\n", "\n> "),
            f'<aside><b>{symbol} {esc(key)}</b><div>{esc(desc)}</div></aside>')
    def table(headers, rows, commands=(), style=""):
        lines = ["| " + " | ".join(map(mdcell, headers)) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
        body = '<div class="scroll"><table class="' + style + '"><thead><tr>' + ''.join(
            "<th>" + esc(h) + "</th>" for h in headers) + "</tr></thead><tbody>"
        for row in rows:
            lines.append("| " + " | ".join(map(mdcell, row)) + " |")
            body += "<tr>" + "".join("<td>" + (prompt(x) if j in commands else esc(x)) +
                                      "</td>" for j, x in enumerate(row)) + "</tr>"
        put("\n".join(lines), body + "</tbody></table></div>")
    def materials(role, heading):
        put("**" + heading + "**  \n" + resources(c, role),
            f'<div class="files"><b>{esc(heading)}</b><div>{resources(c,role,True)}</div></div>')
    def steps():
        rows = c["steps"]
        tag = c["tool"] + "能做什么"
        if kind == "flow":
            table(["环节", "实操演示", "参考指令（直接复制就能用）", "效果"], rows, (2,), "flow")
        elif kind == "report":
            table([tag, "参考指令（一键复制直接用）", "输出物"],
                  [[a+"\n"+b, p, d] for a,b,p,d in rows], (1,), "report")
        elif kind == "skill":
            table([tag, "参考指令（一键复制直接用）"],
                  [[a+"\n"+b+"\n预期结果 · "+d, p] for a,b,p,d in rows], (1,), "skill")
        else:
            table(["环节", "实操演示", "参考指令", "预期结果"], rows, (2,), "flow")
    kind = c["kind"]
    title(c["title"], 1)
    put("**"+c["source"]+"**", '<p class="source">'+esc(c["source"])+'</p>')
    put("> "+c["hook"], "<blockquote>"+esc(c["hook"])+"</blockquote>")
    note("适用场景", "、".join(c["scope"]), "⭐")
    title(("这个场景是什么" if kind=="flow" else c["tool"]+"能做什么"))
    put(" · ".join(c["skills"]), '<div class="tags">'+"".join("<span>"+esc(tag)+"</span>" for tag in c["skills"])+"</div>")
    para(c["ability"])
    if kind == "flow":
        title("痛点", 3)
        put("\n".join("- "+x for x in c["pains"]), "<ul>"+"".join("<li>"+esc(x)+"</li>" for x in c["pains"])+"</ul>")
    note("您只需要", c["prepare"], "✍️")
    materials("学员", "演示数据与原始材料")
    table(["输入提示词、数据", "预期输出与实物摘录"], [[c["short"]+"\n\n"+c["input"],c["output"]]], style="sample")
    for i, rel in enumerate(c.get("previews", []),1):
        put(f"![演示预览{i}]({href(rel)})",f'<img alt="演示预览{i}" src="{href(rel)}">')
    materials("成品","输出物")
    if resources(c, "后发"):
        materials("后发", "首稿后再发")
    if kind=="flow":
        title("步骤")
        steps()
        title("效果")
    questions = [(f"追问{i} · {q}", a) for i,(q,a) in enumerate(c["followups"],1)]
    for q,a in questions:
        note("你可能会问 · "+q, a, "💭")
    table(["Before 😭","After 😏"], [[t+" · "+a,t+" · "+b] for t,a,b in c["compare"]],style="contrast")
    put("**"+c["takeaway"]+"**",'<p class="sum">'+esc(c["takeaway"])+'</p>')
    note("举一反三 · "+c["transfer_question"],
         "\n".join("• "+x+"　"+y for x,y in c["transfers"])+"\n一句话　"+c["principle"])
    title("想要同款指令？")
    materials("学员","演示数据")
    if kind in ("report","skill"):
        steps()
    table(["版本","参考指令（一键复制直接用）"],
          [["演示精简版\n适合现场演示",c["short"]],["完整版\n适合课后实操",c["full"]]], (1,), "skill")
    if kind=="dashboard":
        title("看板复核",3)
        steps()
    note("小提示",c["tip"])
    template=Path(__file__).resolve().parents[1]/"templates"/"case_page.html"
    page=template.read_text(encoding="utf-8").replace("<!--TITLE-->",esc(c["title"])).replace("<!--CASE-->","\n".join(web))
    first=f"# {c['title']}\n\n{c['source']}\n\n{c['hook']}\n\n{c['prepare']}\n\n{resources(c,'学员')}\n\n先独立判断，再做首稿。标明依据、缺项和需要人确认的部分。"
    coach=(f"# {c['title']}｜教练卡\n\n{c['source']}\n\n"+resources(c,"教练")+
           "\n\n## 首轮验收\n\n"+c["output"]+"\n\n## 连续追问\n\n"+
           "\n\n".join(f"**{q}**\n\n{a}" for q,a in questions)+
           "\n\n## 现场引导\n\n"+"\n".join("- "+x for x in c["coach"])+
           "\n\n## 变题验收\n\n"+c["answer"]+
           "\n\n先发首轮任务及学员材料。学员试做并晒稿后展示讲义，最后单发变题。复测前确认输出物和教练材料已收起。")
    if resources(c,"后发") or resources(c,"变题"):
        coach += "\n\n## 按轮发放\n\n"+resources(c,"后发")+"\n\n"+resources(c,"变题")
    return {"案例讲义.md":"\n\n".join(md), "案例讲义.html":page, "首轮任务.md":first,
            "变题待发.md":"# 独立复测\n\n"+c["challenge"]+"\n\n"+resources(c,"变题"), "教练卡.md":coach}


def build(path, check=False, *, pk=False):
    c=json.loads(path.read_text(encoding="utf-8-sig"))
    root=path.parent
    validate(c,root)
    products=render(c)
    if pk:
        card = Path(__file__).resolve().parents[1]/"templates"/"分级PK.md"
        products[card.name] = card.read_text(encoding="utf-8")
    pending=[]
    for name,content in products.items():
        p=root/name
        if p.exists():
            require(not p.is_symlink() and p.read_text(encoding="utf-8")==content, f"已有内容不同，请在新目录生成并比对 {name}")
        else:
            require(not check,"缺少讲义文件 "+name)
            pending.append((p,content))
    for p,content in pending:
        with p.open("x",encoding="utf-8",newline="\n") as fh:
            fh.write(content)
    return len(products)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case",type=Path)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--pk",action="store_true",help="另附一份工作坊分级PK作业与评分卡")
    a=parser.parse_args()
    try:
        print("PASS",build(a.case,a.check,pk=a.pk),"files")
    except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError) as err:
        parser.error(str(err))
