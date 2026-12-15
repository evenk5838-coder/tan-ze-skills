# Promptfoo 执行、断言和离线复查

适用于已有目标的常规评测。优先沿用项目里的 `promptfooconfig.yaml`、`promptfooconfig.yml`、provider 和测试目录。新接入或验证失败先解决连接问题。已有真实调用记录时，优先离线回放，避免重复扣费。

## 运行前

1. 记录仓库锁定的 CLI 版本、环境和 provider。用本地 `promptfoo --version` 或项目内 `npx --no-install promptfoo --version`。按本机帮助核对选项。不要为跑旧套件自动升级。
2. 区分 echo 校准、离线回放、真实目标和外部裁判。echo 校准只测判据。离线回放让本地 provider 按任务编号返回保存的正文和工具对象，未知编号报错。禁用所有联网 provider 和外部裁判，检查脚本与配置，禁止执行不可信内容。回放耗时和缓存不能代表真实速度与成本。
3. 长提示词放 `prompts/`，用 `file://prompts/main.txt` 或消息 JSON 引用。测试放 `tests/`，支持 `tests: file://tests/*.yaml`、CSV 或固定种子生成器。多组复用条件放 `defaultTest`。密钥用环境变量引用，例如 `'{{env.API_KEY}}'`，不写真实值。
4. 客观要求优先精确值、结构、正则和程序断言。语义要求用带参考事实的逐项 rubric，评分人或模型明确。授权使用 `llm-rubric` 时显式配置裁判 provider、传入参考变量、将规则与候选原文分隔，并校准正反例。将裁判错误与目标失败分列。用断言权重、阈值或耗时限额时注明它们与业务合格判据的对应关系。

## 本地校准示例

将下段保存为 `calibrate.yaml`。预期一条合格、两条不合格、零执行错误。故意写错预约值和非法围栏，确保检查的是候选本身。这个小例子只校验字段规则，逐题四项仍按主规则判定。

````yaml
# yaml-language-server: $schema=https://promptfoo.dev/config-schema.json
description: 场馆信息原文校准
prompts:
  - '{{candidate}}'
providers:
  - echo
defaultTest:
  assert:
    - type: javascript
      value: |
        try {
          const x = JSON.parse(output);
          return x !== null && !Array.isArray(x) && Object.keys(x).length === 3
            && x.hall === '蓝厅' && x.slots === 6 && x.booking === false;
        } catch { return false; }
tests:
  - vars:
      candidate: '{"hall":"蓝厅","slots":6,"booking":false}'
  - vars:
      candidate: '{"hall":"蓝厅","slots":6,"booking":true}'
  - vars:
      candidate: |-
        ```json
        {"hall":"蓝厅","slots":6,"booking":false}
        ```
````

## 校验与执行

```bash
export PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1
result_dir=$(mktemp -d)
promptfoo validate config -c calibrate.yaml
promptfoo eval -c calibrate.yaml -o "$result_dir/results.json" --no-cache --no-write --no-share
```

校准含故意失败样本，命令可能返回非零。查看 `results.stats` 和逐项 `success`、`response.output`、`gradingResult`、`score`、`error`，确认失败的是指定反例。正式执行替换成获准的配置文件。`--no-share` 禁止结果分享，真实目标、裁判或插件仍可能发送数据。运行前确认目标、预算、数据和权限。

## 回归与 CI

用 `--filter-pattern`、`--filter-metadata` 或 `--filter-failing` 定位问题，修复后重跑完整相关范围。保存原始失败和版本，回归题与留出题分开。不要只改断言来迁就当前答案。

对要求全部通过的确定性回归套件，保留命令错误，使用全新结果文件。校验预定样本数与实际题号集合，拒绝空套件、缺失计数及意外错误。含故意负例的校准套件要逐条核对预期方向，不套用全通过门槛。

```bash
set -e
result_dir=$(mktemp -d)
promptfoo eval -c promptfooconfig.yaml -o "$result_dir/results.json" --no-cache --no-write --no-share
node -e 'const s=require(process.argv[1]).results.stats;
  if (![s.successes,s.failures,s.errors].every(x=>Number.isInteger(x)&&x>=0)
      || !s.successes || s.failures || s.errors || s.successes!==Number(process.argv[2])) process.exit(1)' \
  "$result_dir/results.json" "$EXPECTED_RESULTS"
```

`EXPECTED_RESULTS` 为计划结果数。通过计数后另比对题号、目标及版本。报告中分别注明配置校验、模拟、离线机械复查、实际模型执行、复核与剩余限制。
