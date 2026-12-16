"""The ten native Base tables. The first field in every row is its stable key."""
import hashlib
import secrets
from scoring import compact, digest, judge, require, total


def show(x):
    if x is None:
        return ""
    return x if isinstance(x, str) else compact(x)


def dialog(items):
    if len(items) == 1:
        return show(items[0])
    return "\n\n".join(f"第 {n} 轮\n{show(v)}" for n, v in enumerate(items, 1))


def reply(call):
    parts = [show(call.get("answer"))]
    if call.get("tools"):
        parts.append("工具调用\n" + show(call["tools"]))
    return "\n".join(filter(None, parts)) or "〔空正文，原值见逐次对话〕"


def answers(run):
    return dialog([reply(c) for c in run["calls"]]) if run else None


def seconds(r):
    return r["ms"] / 1000 if r.get("ms") is not None else None


class Table:
    def __init__(self, name, columns):
        self.name = name
        self.fields = [{"name": k.lstrip("#"), "type": "number" if k.startswith("#") else "text"}
                       for k in columns.split()]
        self.rows, self.ids = [], set()
        require(len({f["name"] for f in self.fields}) == len(self.fields), "重复字段 " + name)

    def add(self, *values):
        require(len(values) == len(self.fields), "字段与列数不符 " + self.name)
        require(values[0] and values[0] not in self.ids, "缺少或重复行键 " + self.name)
        self.ids.add(values[0])
        self.rows.append({f["name"]: (v if f["type"] == "number" else show(v))
                          for f, v in zip(self.fields, values) if v is not None and v != ""})


def make_tables(data, summary, runs, main, reviews, mapping):
    plan, metrics = data["plan"], summary["targets"]
    cases = {q["id"]: q for q in plan["cases"]}
    targets = list(plan["targets"])
    info = Table("00 使用说明", "阅读入口 用途与结论 取用方式")
    questions = Table("01 评测集与原答", "题号 任务 用户输入 " +
                      " ".join(f"{m}原答 {m}判定 #{m}原分" for m in targets) +
                      " 结论依据 主维度 场景 难度 #输出上限 素材 批次")
    materials = Table("02 参考素材", "分段编号 素材编号 类型 原文或文件 #段序 #总段数 SHA256")
    rules = Table("03 评分细则", "题号 任务 ①必过 ②必过 ③检查 ④检查 参考事实 阻断约定 维度 #维度权重")
    scores = Table("04 执行与初评", "任务编号 题号 目标 用户输入 原始回答 初评四项 #初评分 评分依据 评分方式 "
                   "生效四项 #生效分 判定 生效依据 完整 阻断 #总秒数 #费用 请求编号 归因 匿名编号 "
                   "#①必过 #②必过 #③得分 #④得分 场景 主维度 结束原因")
    blind = Table("05 独立复核", "匿名编号 题号 用户输入 原始回复 ①必过 ②必过 ③检查 ④检查 参考事实 阻断约定 "
                  "复核四项 #复核分 复核意见 复核方式 完整 阻断 时间 已采纳")
    results = Table("06 结果摘要与建议", "项目 目标 口径 #合格 #可判 #计划 #合格率 #原分 #质量分 "
                    "#中位秒数 #单位成本 #速度分 #成本分 #综合分 证据与限制 建议")
    history = Table("07 逐次对话", "请求编号 本轮输入 原始回复或工具调用 任务编号 题号 目标 阶段 #轮次 请求时间 "
                    "结束原因 HTTP #完整秒数 #费用 #输入Token #缓存读 #输出Token #其中推理 模型ID #输出上限 "
                    "完整请求 请求SHA256 正文原值JSON 工具调用原值JSON 系统提示词")
    repeat = Table("08 复测对照", "任务编号 题号 目标 复测方式 参数变化 主测编号 原判定 复测判定 原答 复测原答 "
                   "#原分 #复测分 复测依据 #原秒数 #复测秒数 #复测费用 请求编号")
    fees = Table("09 费用核对", "阶段与目标 #请求数 #记录费用 #输入Token #缓存读 #输出Token #其中推理 "
                 "#账单增量 #差额 对账依据")
    tables = [info, questions, materials, rules, scores, blind, results, history, repeat, fees]

    info.add("本轮", plan["title"], plan["version"])
    info.add("基准与目标", plan["baseline"], plan["targets"])
    info.add("冻结内容", summary["plan_sha256"], plan.get("config"))
    info.add("读表顺序", "先看 06，再用 01 对比原答，07 查每次请求", "长内容在 02 按段序还原")
    info.add("判分", "①②必过，总分至少 3，完整且无阻断", "04 初评留档，05 复核，08 复测单列")
    info.add("样本", f"{len(cases)} 题，{len(runs)} 份结果", f"共同合格 {len(summary['common'])} 题")
    info.add("综合分", "暂不计分" if summary["withheld"] else "质量 70，速度 15，合格结果成本 15",
             "、".join(summary["withheld"]) or data["audit"]["source"])
    info.add("复核方式", "05 为隐名工作表，同一空间的访问者可能看到其他表",
             "严格盲评应使用受限副本。人工改判后须重算，本表为快照。")

    def add_material(key, kind, content, sha=None):
        sha = sha or hashlib.sha256(content.encode()).hexdigest()
        chunks = [content[p:p+3000] for p in range(0, len(content), 3000)]
        for n, chunk in enumerate(chunks, 1):
            materials.add(f"{key}/{n}", key, kind, chunk, n, len(chunks), sha)

    for a in plan.get("materials", []):
        add_material(a["id"], a["kind"], a["content"], a.get("sha256"))

    for i, q in cases.items():
        fields, notes = [], []
        for m in targets:
            run = main[i].get(m)
            if not run:
                fields.extend([None, "未执行", None])
                continue
            result = run["result"]
            fields.extend([answers(run), result["status"], result["score"]])
            notes.append(m + " · " + (run["effective"] or {}).get("note", run.get("reason", result["status"])))
        questions.add(i, q["title"], dialog(q["prompts"]), *fields, "\n".join(notes), q["dim"],
                      q["scenario"], q.get("difficulty"), q["cap"], q.get("materials"), q.get("batch"))
        rules.add(i, q["title"], *q["checks"], q["truth"], q["blocker"], q["dim"], plan["weights"][q["dim"]])

    billed = {}
    for rid, r in runs.items():
        i, m, stage = r["case"], r["target"], r["stage"]
        q, result = cases[i], r["result"]
        grade, eff = r.get("grade") or {}, r.get("effective") or {}
        raw = answers(r)
        ids = [c["id"] for c in r["calls"]]
        for n, c in enumerate(r["calls"], 1):
            request = c["request"]
            history.add(c["id"], c["input"], reply(c), rid, i, m, stage, n, c.get("time"), c["finish"],
                        c.get("http"), seconds(c), c.get("fee"), c.get("input_tokens"), c.get("cached"),
                        c.get("output_tokens"), c.get("reasoning"), c.get("model", request.get("model")),
                        c.get("cap", request.get("max_tokens")), request, digest(request),
                        compact(c["answer"]), compact(c.get("tools")), c.get("system", plan.get("config", {}).get("system")))
            billed.setdefault((stage, m), []).append(c)
        if stage == "P":
            anon = mapping.setdefault(rid, secrets.token_hex(8))
            scores.add(rid, i, m, dialog(q["prompts"]), raw, grade.get("bits"), judge(grade)["score"] if grade else None,
                       grade.get("note"), grade.get("by"), eff.get("bits"), result["score"], result["status"],
                       eff.get("note"), eff.get("complete"), eff.get("critical"), seconds(r), r["fee"], ids,
                       r.get("reason"), anon, *eff.get("bits", [None]*4), q["scenario"], q["dim"], r["calls"][-1]["finish"])
            rev = reviews.get(rid, {})
            blind.add(anon, i, dialog(q["prompts"]), raw, *q["checks"], q["truth"], q["blocker"],
                      rev.get("bits"), judge(rev)["score"] if rev else None, rev.get("note"), rev.get("by"),
                      rev.get("complete"), rev.get("critical"), rev.get("at"), rev.get("accepted"))
        else:
            base = main[i][m]
            repeat.add(rid, i, m, "同参" if stage == "S" else "变参", r.get("change"), base["id"],
                       base["result"]["status"], result["status"], answers(base), raw, base["result"]["score"],
                       result["score"], eff.get("note", r.get("reason")), seconds(base), seconds(r), r["fee"], ids)
    blind.rows.sort(key=lambda row: row["匿名编号"])

    for m, x in metrics.items():
        results.add(f"总体/{m}", m, "可判题与计划覆盖", x["passed"], x["valid"], len(cases), x["rate"],
                    None, x["quality"], x["median"], x["unit"], x.get("speed"), x.get("costscore"), x.get("total"),
                    "、".join(summary["withheld"]) or f"共同合格 {len(summary['common'])} 题",
                    data.get("recommendations", {}).get(m))
        if m in summary["pairs"]:
            results.add(f"对照/{m}", m, "相对基准的同题变化", *([None] * 11), summary["pairs"][m], None)
        for dim, d in x["dimensions"].items():
            results.add(f"维度/{m}/{dim}", m, dim, None, d["count"], d["planned"], None, d["raw"], d["weighted"],
                        *([None] * 5), "全体目标可判交集", None)
        for scene, s in x["scenarios"].items():
            rate = s["passed"] / s["paired"] if s["paired"] else None
            results.add(f"场景/{m}/{scene}", m, scene, s["passed"], s["paired"], s["planned"], rate,
                        *([None] * 7), "阻断题号 " + show(s["critical"]), None)
    audit = data.get("audit", {})
    for (stage, m), calls in billed.items():
        key = stage + "/" + m
        amount = total(calls, "fee")
        delta = audit.get("ledger", {}).get(key)
        diff = round(amount - delta, 12) if amount is not None and delta is not None else None
        fees.add(key, len(calls), amount, total(calls, "input_tokens"), total(calls, "cached"),
                 total(calls, "output_tokens"), total(calls, "reasoning"), delta, diff, audit.get("source"))

    # Keep the native cells readable while preserving oversized originals in ordered chunks.
    extra = set()
    for table in tables:
        if table is materials:
            continue
        for row in table.rows:
            for field, value in row.items():
                if isinstance(value, str) and len(value) > 3000:
                    key = "long-" + hashlib.sha256(value.encode()).hexdigest()[:24]
                    if key not in extra:
                        add_material(key, "超长原文", value)
                        extra.add(key)
                    row[field] = value[:220] + "\n〔节选，全文见 02 · " + key + "〕"
    return tables
