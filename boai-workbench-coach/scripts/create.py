"""从分流配置生成独立项目。只创建新目录，禁止覆盖。"""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys
sys.dont_write_bytecode = True
from server import read_config

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dest", type=Path)
    p.add_argument("--level", type=int, choices=(1, 2, 3), default=1)
    p.add_argument("--config", type=Path)
    args = p.parse_args()
    dest = args.dest.resolve()
    if dest == ROOT or ROOT in dest.parents or dest.exists():
        p.error("请选择技能目录之外尚不存在的新路径")
    try:
        cfg = read_config(args.config or ASSETS / "project.json")
    except (ValueError, OSError) as err:
        p.error(str(err))
    data = json.dumps(cfg, ensure_ascii=False, indent=2)
    page = (ASSETS / "index.html").read_text(encoding="utf-8")
    page, count = re.subn(r'(<script type="application/json" id="spec">).*?(</script>)',
                         lambda m: m[1] + data.replace("<", r"\u003c") + m[2], page, flags=re.S)
    if count != 1 or 'data-level="1"' not in page:
        p.error("缺少页面配置块")
    dest.mkdir(parents=True)
    (dest / "index.html").write_text(page.replace('data-level="1"', f'data-level="{args.level}"', 1), encoding="utf-8")
    (dest / "project.json").write_text(data + "\n", encoding="utf-8")
    if args.level > 1:
        shutil.copyfile(ROOT / "scripts/server.py", dest / "server.py")
    if args.level == 3:
        if args.config:
            (dest / "cases.json").write_text("[]\n", encoding="utf-8")
            print("请先填写独立标准答案 cases.json，再运行 python check.py")
        else:
            shutil.copyfile(ASSETS / "cases.json", dest / "cases.json")
        shutil.copyfile(ROOT / "scripts/check.py", dest / "check.py")
    print(dest)
    print("打开 index.html" if args.level == 1 else "进入新目录执行 python server.py，按终端地址访问")


if __name__ == "__main__":
    main()
