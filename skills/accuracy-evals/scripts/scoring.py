"""Offline validation and paired scoring. No provider calls or semantic grading."""
import hashlib
import json
import math
import re
from statistics import median


def compact(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(compact(value).encode()).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def unique(rows, key="id"):
    result = {}
    for row in rows:
        k = row[key]
        require(text(k) and k not in result, f"缺失或重复的 {key} 值 {k!r}")
        result[k] = row
    return result


def nonnegative(x):
    return type(x) in (int, float) and math.isfinite(x) and x >= 0


def total(rows, key):
    values = [r.get(key) for r in rows]
    if values and all(nonnegative(x) for x in values):
        return math.fsum(values)


def judge(grade):
    bits = grade["bits"]
    require(isinstance(bits, list) and len(bits) == 4 and
            all(type(x) is int and x in (0, 1) for x in bits), "四项只能填整数 0 或 1")
    require(all(type(grade[k]) is bool for k in ("complete", "critical")), "完整与阻断须用布尔值")
    require(text(grade["by"]) and text(grade["note"]), "评分需标注方式和证据")
    score = 0 if grade["critical"] else sum(bits)
    passed = grade["complete"] and score >= 3 and all(bits[:2])
    return {"score": score, "passed": passed, "status": "合格" if passed else "未合格"}


def check_plan(plan):
    require(text(plan["title"]) and text(plan["version"]), "补齐标题和规则版本")
    targets, weights = plan["targets"], plan["weights"]
    require(targets and all(re.fullmatch(r"[A-Za-z0-9_-]{1,24}", k) and text(v)
                            for k, v in targets.items()), "目标需要不同的短编号和完整说明")
    require(weights and all(text(k) and nonnegative(w) and w > 0 for k, w in weights.items())
            and math.isclose(math.fsum(weights.values()), 70), "各维度质量权重应为正，合计 70")
    cases = unique(plan["cases"])
    require(cases and set(weights) == {q["dim"] for q in cases.values()}, "题目须覆盖全部计分维度")
    materials = unique(plan.get("materials", []))
    for m in materials.values():
        require(text(m["kind"]) and text(m["content"]), "缺少素材类型或内容")
    for q in cases.values():
        require(all(text(q[k]) for k in ("title", "scenario", "truth", "blocker")), "补齐任务、场景、真值和阻断约定")
        require(isinstance(q["checks"], list) and len(q["checks"]) == 4
                and all(map(text, q["checks"])), "每题需四条检查项")
        require(isinstance(q["prompts"], list) and q["prompts"] and all(map(text, q["prompts"])), "缺少逐轮输入")
        require(set(q.get("materials", [])) <= materials.keys(), "引用了未登记的素材")
        require(type(q["cap"]) is int and q["cap"] > 0, "生成上限须为正整数")
    return cases


def evaluate(data):
    plan = data["plan"]
    cases = check_plan(plan)
    targets = list(plan["targets"])
    baseline = plan["baseline"]
    require(baseline in targets, "未指定有效基准")
    fingerprint = digest(plan)
    if data.get("plan_sha256"):
        require(data["plan_sha256"] == fingerprint, "规则或题集已变更，请另建版本")
    runs = unique(data.get("runs", []))
    reviews = unique(data.get("reviews", []), "run")
    require(reviews.keys() <= runs.keys(), "复核找不到原任务")
    unique(c for r in runs.values() for c in r["calls"])
    main = {k: {} for k in cases}
    for r in runs.values():
        i, m, stage = r["case"], r["target"], r["stage"]
        require(i in cases and m in targets and stage in ("P", "S", "R"), f"错误任务关联 {r['id']}")
        require(r["calls"] and (stage != "R" or text(r.get("change"))), "任务需逐次记录，变参复测须写改动")
        state = r.get("state", "ok" if r.get("grade") else "pending")
        require(state in ("ok", "error", "pending", "disputed"), "无法识别的任务状态")
        if state in ("error", "disputed"):
            require(text(r.get("reason")), "异常或争议必须记录原因")
        for c in r["calls"]:
            require(isinstance(c["request"], dict) and c["request"] and "answer" in c
                    and (isinstance(c["answer"], str) or c["answer"] is None), "需保留请求和可见原答")
            require("input" in c and text(c["finish"]), "缺失当轮输入或结束原因")
            for k in ("ms", "fee", "input_tokens", "cached", "output_tokens", "reasoning"):
                require(c.get(k) is None or nonnegative(c[k]), f"{k} 应为非负数或 null")
            if c.get("http") is not None and not 200 <= int(c["http"]) < 300:
                require(state == "error", "HTTP 异常必须单列，不能当作模型错误判分")
        if stage == "P":
            require(m not in main[i], f"主测位置重复 {i} / {m}")
            main[i][m] = r
        rev = reviews.get(r["id"])
        grade = r.get("grade")
        require(not (grade and state == "error"), "服务异常须留空分数")
        if grade:
            judge(grade)
        if rev:
            require(stage == "P" and text(rev["at"]) and type(rev["accepted"]) is bool,
                    "复核须关联主测并留存时间与采纳决定")
            judge(rev)
            if rev["accepted"]:
                require(state != "error", "不能用复核覆盖服务异常")
                grade, state = rev, "ok"
        status = {"error": "服务异常", "pending": "待评分", "disputed": "待裁决"}
        require(state != "ok" or grade, "缺少有效评分")
        if state == "ok" and grade["complete"]:
            require(len(r["calls"]) >= len(cases[i]["prompts"]), "轮次不足不能标为完整")
            last = r["calls"][-1]
            require(text(last["answer"]) or last.get("tools"), "空正文且无工具调用不能标为完整")
            require(last["finish"] not in ("length", "max_tokens", "max_output_tokens"),
                    "触顶截断不能标为完整，请先核对交付")
        r["result"] = judge(grade) if state == "ok" else dict(score=None, passed=None, status=status[state])
        r["effective"] = grade if state == "ok" else None
        r["ms"] = total(r["calls"], "ms")
        r["fee"] = total(r["calls"], "fee")
    for r in runs.values():
        require(r["target"] in main[r["case"]], "复测缺少对应主测")
    valid = {m: [i for i in cases if m in main[i] and main[i][m]["result"]["passed"] is not None]
             for m in targets}
    paired = [i for i in cases if all(i in valid[m] for m in targets)]
    passed = {m: [i for i in valid[m] if main[i][m]["result"]["passed"]] for m in targets}
    common = [i for i in paired if all(i in passed[m] for m in targets)]
    reasons, metrics = [], {}
    if len(targets) < 2:
        reasons.append("单目标验收")
    if len(paired) != len(cases):
        reasons.append("部分主测缺失或不可判")
    if len(common) < 10:
        reasons.append("共同合格不足 10 题")
    audit = data.get("audit", {})
    if audit.get("comparable") is not True or not text(audit.get("source")):
        reasons.append("计时、费用或可比性未核实")
    if not data.get("plan_sha256"):
        reasons.append("缺少冻结版本摘要")
    for key, delta in audit.get("ledger", {}).items():
        require(nonnegative(delta), "账单增量应为非负数")
        group = [r for r in runs.values() if r["stage"] + "/" + r["target"] == key]
        require(group, "账单键未对应到请求")
        charged = total(group, "fee")
        if charged is None or not math.isclose(charged, delta, abs_tol=1e-9, rel_tol=0):
            reasons.append(key + " 账单存在差额或记录不全")
    for m in targets:
        tasks = [t[m] for t in main.values() if m in t]
        fee = total(tasks, "fee") if len(tasks) == len(cases) else None
        unit = fee / len(passed[m]) if fee is not None and passed[m] else None
        times = [main[i][m]["ms"] for i in common]
        seconds = median(times) / 1000 if times and all(times) else None
        if not seconds or not unit:
            reasons.append(f"{m} 缺少有效时间、费用或合格分母")
        dims, scenes = {}, {}
        for dim, weight in plan["weights"].items():
            ids = [i for i in cases if cases[i]["dim"] == dim]
            subset = [i for i in ids if i in paired]
            raw = sum(main[i][m]["result"]["score"] for i in subset)
            dims[dim] = dict(count=len(subset), planned=len(ids), raw=raw,
                             weighted=weight * raw / (4 * len(ids)) if len(subset) == len(ids) else None)
        for scene in dict.fromkeys(q["scenario"] for q in cases.values()):
            ids = [i for i in cases if cases[i]["scenario"] == scene]
            comparable = [i for i in ids if i in paired]
            scenes[scene] = dict(planned=len(ids), paired=len(comparable),
                                 passed=sum(i in passed[m] for i in comparable),
                                 critical=[i for i in ids if i in valid[m] and main[i][m]["effective"]["critical"]])
        metrics[m] = dict(valid=len(valid[m]), passed=len(passed[m]), passed_ids=passed[m],
                          rate=len(passed[m]) / len(valid[m]) if valid[m] else None,
                          coverage=len(valid[m]) / len(cases), fee=fee, unit=unit, median=seconds,
                          quality=math.fsum(d["weighted"] for d in dims.values()) if len(paired) == len(cases) else None,
                          dimensions=dims, scenarios=scenes)
    if not reasons:
        for x in metrics.values():
            x["speed"] = 15 * min(v["median"] for v in metrics.values()) / x["median"]
            x["costscore"] = 15 * min(v["unit"] for v in metrics.values()) / x["unit"]
            x["total"] = x["quality"] + x["speed"] + x["costscore"]
    pairs = {}
    for m in targets:
        if m == baseline:
            continue
        ids = [i for i in valid[baseline] if i in valid[m]]
        pairs[m] = {key: [i for i in ids if (i in passed[baseline], i in passed[m]) == flags]
                    for key, flags in [("both", (True, True)), ("gain", (False, True)),
                                       ("loss", (True, False)), ("neither", (False, False))]}
    summary = dict(plan_sha256=fingerprint, planned=len(cases), paired=paired, common=common,
                   baseline=baseline, pairs=pairs, targets=metrics, withheld=reasons)
    return summary, runs, main, reviews
