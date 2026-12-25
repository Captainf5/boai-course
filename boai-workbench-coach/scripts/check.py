"""按独立答案回放分流规则，默认不修改任何规则与用例。"""
import argparse
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from server import read_config, decide

BASE = Path(__file__).resolve().parent


def version(cfg):
    return tuple(map(int, cfg["version"].split(".")))


def inspect_cases(cases, configs):
    if not isinstance(cases, list) or not cases:
        raise ValueError("先填写 cases.json 中的独立预期结果")
    seen, options, groups, invalid = set(), set(), set(), False
    for x in cases:
        if not isinstance(x, dict) or not {"set", "name", "value", "expected"} <= x.keys():
            raise ValueError("每例需 set、name、value、expected")
        if not all(isinstance(x[k], str) and x[k].strip() for k in ("set", "name")):
            raise ValueError("集合名与用例名不能为空")
        key = (x["set"], x["name"])
        if key in seen:
            raise ValueError("同组不能重名")
        seen.add(key)
        exp = x["expected"]
        if exp is None:
            invalid |= x["value"] in (None, "")
        elif (isinstance(exp, list) and len(exp) == 2 and all(isinstance(v, str) and v.strip() for v in exp)
              and isinstance(x["value"], str) and x["value"].strip()):
            groups.add(x["set"])
        else:
            raise ValueError("预期填写[结果, 下一步]，拦截填 null")
        if isinstance(x["value"], str):
            options.add(x["value"])
    if len(groups) < 2 or not invalid:
        raise ValueError("至少两组有效样本并含一个空输入拦截用例")
    for cfg in configs:
        gap = set(cfg["rules"]) - options
        if gap:
            raise ValueError(f"请覆盖所有选项，缺少 {sorted(gap)}")


def evaluate(cfg, cases):
    failed = set()
    for x in cases:
        key = x["set"] + " / " + x["name"]
        actual = decide(cfg, x["value"])
        if actual != x["expected"]:
            failed.add(key)
            print("未过", key, "预期", x["expected"], "实际", actual)
    print(cfg["version"], "通过", len(cases) - len(failed), "/", len(cases))
    return failed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate", type=Path)
    args = p.parse_args()
    try:
        configs = [read_config(BASE / "project.json")]
        if args.candidate:
            configs.append(read_config(args.candidate))
            if version(configs[1]) <= version(configs[0]):
                raise ValueError("候选版本必须高于原版本")
        cases = json.loads((BASE / "cases.json").read_text(encoding="utf-8-sig"))
        inspect_cases(cases, configs)
        old = evaluate(configs[0], cases)
        if len(configs) == 1:
            return int(bool(old))
        new = evaluate(configs[1], cases)
        print("修复", sorted(old - new), "退步", sorted(new - old), "仍未通过", sorted(old & new))
        return int(bool(new))
    except (OSError, ValueError) as err:
        p.error(str(err))


if __name__ == "__main__":
    sys.exit(main())
