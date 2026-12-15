# 本地记录格式与复算

使用 Python 3.9+，只依赖标准库。助手负责校验、计算、按表生成数据和逐题对照，不会调用模型、写入飞书或自动判断回答语义。示例见 [虚构的双目标记录](../assets/example.json)。只将示例用于了解格式，真实项目另建私有目录，保留原始证据。

## 先冻结，再逐批更新

从 Skill 根目录执行。文件名和目录可替换，输出目录必须尚不存在。

```bash
python3 -B scripts/build_eval.py assets/example.json --out ./demo-output
python3 -B scripts/build_eval.py /private/project/design.json --out /private/project/frozen
python3 -B scripts/build_eval.py /private/project/first.json --out /private/project/first
python3 -B scripts/build_eval.py /private/project/reviewed.json --out /private/project/reviewed \
  --reuse-map /private/project/first/private-map.json
```

1. `design.json` 只含 `plan`。先替换示例里的所有案例、目标和配置，移除演练的 `runs`。生成的 `frozen/plan.json` 含规则题集与规范化 SHA-256。保留只读版本。摘要表明内容一致，不能单独证明冻结时间。
2. 复制 `frozen/plan.json` 作为 `first.json`，在顶层加 `runs`。已测未判先不填 `grade`，此时状态为待评分。输出可供首批建表。每次增量保留前面的记录，避免用后一次结果冲掉前一次。
3. 后续快照复用同批匿名映射，汇总全部主测与复测，以及已收回的复核记录。匿名映射只由负责人保管。新一轮独立盲评另生成随机号。评分规则或题面有变动时另立版本，不能直接替换摘要。
4. 脚本以 70 / 15 / 15、前两项必过和至少十道共同合格为默认口径。专项指标或不同规则须另写对应计算并回归验证，不能直接套用默认总分。

## 输入约定

| 层级 | 字段与含义 |
|---|---|
| plan | `title`、`version`、`baseline`、`targets`（短编号到模型或版本说明）、`weights`（主维度到正数权重，合计 70）、`config`、`cases`、`materials`。在 config 写清系统提示、协议、运行条件与费用单位。 |
| cases 每题 | `id`、`title`、`scenario`、`dim`、`cap`、`prompts`（按轮次的用户原文列表）、`checks`（四项）、`truth`、`blocker`。另填 `batch`、`difficulty`、`materials`（素材编号列表）。工具回执与模型历史放在相应请求里。 |
| materials 每项 | `id`、`kind`、`content`。全文可以直接存文本。二进制保留私有文件、可重建引用与原件 `sha256`，记录附件递交方式。不要内嵌媒体或签名链接。 |
| runs 每份任务 | 全局唯一 `id`、`case`、`target`、`stage`（P、S、R）、按顺序的 `calls` 和 `grade`。R 须提供 `change`，记录唯一变动。`state` 可为 ok、pending、error 或 disputed，后两项需要 `reason`。单个 P 对应一个题号和目标，复测有独立 ID。 |
| calls 每次请求 | 唯一 `id`、`input`（本轮新增）、`request`（完整脱敏请求对象）、`answer`（可见原值，允许空字符串或 null）、`tools`（原生调用对象）、`finish`、`http`、`time`、`model`、`cap`、`ms`、`fee`。另存 `input_tokens`、`cached`、`output_tokens`、`reasoning` 和项目需要的用量明细。系统指令若不同于共享配置，另填 `system`。 |
| grade 初评 | `bits` 为四个 0 或 1，`complete` 和 `critical` 为布尔值，`by` 标识方式，`note` 给事实依据。先核对各轮是否完整、输出触顶和工具是否满足题意，再填写 complete。不可判记录不填分。 |
| reviews 复核 | 每条提供 `run`（主测 ID）、`at`（时间）、`accepted`（是否采纳）和与 grade 相同的五个字段。每版只放该任务一份当前裁决，多人原始记录另存。确认采纳后才替换生效分，初评保留。 |
| audit 对账 | `source` 写计时、费用和可比性证据，`comparable` 仅核实后填 true。可选 `ledger` 按阶段/目标如 `P/A` 记录同范围的账单增量。合计账单不能拆成虚构逐条费用。差额未解释时保持 false。 |
| recommendations | 可选，以目标编号为键写已核实的建议。脚本不代替场景决策。 |

实际使用时，字段和媒体均须先脱敏，工具的常见敏感项检查不能代替人工审查。无数据的耗时、单价、费用填 null。每个 `fee` 填本次请求的同币种费用，按该服务实际计费规则在上游换算。分钟、秒等单位先统一成毫秒。不同阶段的计费不可混用。

## 输出与对照

- `plan.json` 为计划与摘要，`summary.json` 为各目标精度、可判覆盖、各维度与场景、相对基准的同题变化及综合分暂缺原因。`pairs` 中 `both / gain / loss / neither` 分别表示双方合格、候选改善、候选回退、双方未合格。比率使用 0–1 小数。多目标相比时，综合速度使用所有目标共同合格题。
- `manifest.json` 给出十张表的主键、正确行数和批次数。`00–09/fields.json` 是原生字段定义，`records-*.json` 是批创建请求体。空表没有记录文件。按 [建表步骤](feishu.md) 写入。长文本超过本助手设定的 3,000 字符时自动分段归入 02，按段序无缝拼接后核对 SHA-256。
- `逐题对照.md` 可用于讲解。`private-map.json` 只供同一项目续跑，不对外分享。原始逐次证据以私有输入文件为准，单次请求摘要按脱敏请求规范化后计算。导入飞书前检查全部可见内容，尤其是目标名、文件名、材料和请求。
- 若历史文件缺少某个字段，保留原件，另做本地转换并注明缺口；不得伪造实际响应时间、费用、人工复核或事前冻结记录。复算后核对逐条与合计，确认可重现。
