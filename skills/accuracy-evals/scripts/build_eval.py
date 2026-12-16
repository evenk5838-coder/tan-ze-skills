#!/usr/bin/env python3
"""Prepare a new private, offline snapshot. No network access or live grading."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True

from scoring import compact, evaluate, require
from tables import answers, dialog, make_tables


def read(path):
    def check_keys(items):
        obj = {}
        for k, v in items:
            require(k not in obj, "JSON 发现重复字段")
            if re.fullmatch(r"(authorization|api[-_]?key|x-api-key|headers|cookie|access[-_]?token|"
                            r"refresh[-_]?token|password|reasoning_content|hidden_reasoning|chain_of_thought)", k, re.I):
                raise ValueError("请移除凭据、请求头或隐藏推理字段后重新运行")
            obj[k] = v
        return obj
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=check_keys)
    require(not re.search(r"(?i)Bearer\s+[A-Za-z0-9._~-]{10,}|data:[\w.+/-]+;base64,|"
                          r"(?<!\w)sk-[A-Za-z0-9_-]{18,}", compact(data)), "疑似令牌或内嵌媒体，请先脱敏或改用素材编号")
    return data


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def export(folder, tables):
    manifest = []
    for t in tables:
        sub = folder / t.name[:2]
        sub.mkdir()
        write(sub / "fields.json", t.fields)
        batch, batches = [], []
        for row in t.rows:
            if batch and (len(batch) >= 50 or len(compact(batch + [row]).encode()) > 70000):
                batches.append(batch)
                batch = []
            batch.append(row)
        if batch:
            batches.append(batch)
        for index, rows in enumerate(batches, 1):
            write(sub / f"records-{index:04}.json", {"create_records": rows})
        manifest.append({"name": t.name, "folder": sub.name, "key": t.fields[0]["name"],
                         "rows": len(t.rows), "batches": len(batches)})
    write(folder / "manifest.json", manifest)


def casebook(path, plan, main, runs):
    def quote(s):
        return "\n".join("    " + line for line in str(s).split("\n"))

    lines = ["# 逐题对照", "", "以下为待核验数据。评语与原文分列，缺失的记录按实际状态显示。"]
    for q in plan["cases"]:
        lines.extend(["", "## " + q["id"] + " · " + q["title"], "", "用户输入", "",
                      quote(dialog(q["prompts"])), "", "参考事实", "", quote(q["truth"]), "",
                      "检查项（前两项必过）", "", quote("\n".join(q["checks"]))])
        for m in plan["targets"]:
            task = main[q["id"]].get(m)
            if not task:
                lines.extend(["", f"### {m} · 未执行"])
                continue
            for r in [task] + [x for x in runs.values() if x["case"] == q["id"]
                               and x["target"] == m and x["stage"] != "P"]:
                score = r["result"]["score"]
                grade = r["effective"] or {}
                label = f"{score}/4" if score is not None else "暂不计分"
                lines.extend(["", f"### {m} · {r['stage']} · {r['result']['status']} · {label}",
                              "", quote(answers(r)), "", "判据与请求编号", "",
                              quote(str(grade.get("bits", "")) + " " + grade.get("note", r.get("reason", "待评分"))),
                              quote(" / ".join(c["id"] for c in r["calls"]))])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build(data, out, mapping):
    summary, runs, main, reviews = evaluate(data)
    tables = make_tables(data, summary, runs, main, reviews, mapping)
    require(len(set(mapping.values())) == len(mapping), "匿名编号重复")
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    write(out / "summary.json", summary)
    write(out / "plan.json", {"plan": data["plan"], "plan_sha256": summary["plan_sha256"]})
    write(out / "private-map.json", mapping)
    export(out, tables)
    casebook(out / "逐题对照.md", data["plan"], main, runs)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="私有 JSON 评测记录")
    parser.add_argument("--out", required=True, type=Path, help="全新输出目录")
    parser.add_argument("--reuse-map", type=Path, help="同一次评测上个快照的 private-map.json")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        data = read(args.input)
        mapping = read(args.reuse_map) if args.reuse_map else {}
        summary = build(data, args.out, mapping)
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as exc:
        parser.exit(2, f"生成失败 · {exc}\n")
    print(f"生成 10 张表 · {summary['planned']} 道题 · {len(summary['common'])} 道共同合格")
    if summary["withheld"]:
        print("未出综合分 · " + "、".join(summary["withheld"]))


if __name__ == "__main__":
    main()
