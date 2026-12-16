# 谭泽的 Skill 工具箱

围绕中文写作、课程笔记、AI 产品决策、Agent 需求设计和模型评测整理的个人 Skill。希望把实际工作中的思考方法，变成能够重复使用、也能继续修改的流程。

## 有哪些 Skill

| Skill | 适合什么任务 | 入口 |
|---|---|---|
| `ze-essays` · 泽的随笔 | 生活随笔、私人回忆与情感表达；从真实细节写起，保留自然长句、口语和自嘲 | [查看说明](skills/ze-essays/SKILL.md) |
| `tan-ze-writing` · 谭泽写作 | 观点文章、产品体验、读后分享、视频旁白与局部改稿。顺着一个具体问题，把作者为什么这么想讲清楚 | [查看说明](skills/tan-ze-writing/SKILL.md) |
| `tan-ze-task-analysis` · 谭泽任务分析 | 用五个问题拆解任务。先和主管确认目的与交付，再理清资源、疑问和行动，支持进度同步、汇报演练与复盘 | [查看说明](skills/tan-ze-task-analysis/SKILL.md) |
| `project-initiation-report` · 立项报告 | 梳理竞品、需求优先级、MVP、投入和风险，制作 AI 产品立项报告；支持新项目与迭代规划 | [查看说明](skills/project-initiation-report/SKILL.md) |
| `note-assistant` · 笔记助手 | 整合课堂录音转写与手记，按知识主题梳理，保留原话高亮与图表；先审阅、确认后入库 | [查看说明](skills/note-assistant/SKILL.md) |
| `ai-competitor-teardown` · AI 竞品拆解 | 单款深拆或多款比较，先明确问题和取证方案，再把公开资料、实际体验与产品判断整理成报告 | [查看说明](skills/ai-competitor-teardown/SKILL.md) |
| `pm-document-assistant` · 产品经理文档助手 | 对照 52 项文档内容，按产品阶段及眼前的决策判断优先写什么、已有材料可以复用哪些 | [查看说明](skills/pm-document-assistant/SKILL.md) |
| `tan-ze-ard` · Agent 需求文档助手 | 从想法或 PRD 撰写、补全和评审 ARD，对齐流程、工具、系统提示词及验收用例 | [查看说明](skills/tan-ze-ard/SKILL.md) |
| `accuracy-evals` · 精度测试评测 | 为基准与候选设计同题测试，用飞书多维表格保留每轮输入和原答，复核回退、合格率与费用 | [查看说明](skills/accuracy-evals/SKILL.md) |

随笔任务可选 `ze-essays`；行业文章或跨文体改稿可选 `tan-ze-writing`。通常选择一项即可。立项 Skill 面向决策文档，不负责写 PRD。课程录音和手记整理、确认稿入库使用 `note-assistant`。

做 AI 产品时，如果还在选方向，可以先用竞品拆解比较方案，再用立项报告定范围。进入实施前，文档助手可以检查当前决策缺什么材料；需要专门定义 Agent 行为时，可以直接用 ARD 助手。需要确认新版本有没有退化时，用精度测试评测把每项结论追溯到原答和检查项。

第三方 Skill、系统工具和插件的来源见[外部工具索引](SOURCES.md)。其中列出原项目或提供方，方便查找和获取。

## 如何使用

下载本仓库，将 `skills/` 下需要的完整文件夹放入支持 Skill 的工具对应目录。在 Codex 中可放入个人 Skill 目录，再在聊天中调用：

```text
请用 $ze-essays 润色下面这段随笔，只使用我提供的事实和感受。

请用 $tan-ze-writing 修改这篇 AI 产品体验文章的开头，其他部分不改。

请用 $tan-ze-task-analysis 带我拆解任务。负责人让我看看新版搜索功能，周五开会讨论。一次问一个问题，先听我说目的和交付，再帮我拟一段确认方向的消息。

请用 $project-initiation-report 和我先梳理立项要求，再根据现有调研材料制作报告。

请用 $note-assistant 整理这些课堂材料，保留我的原话高亮，先交我审阅，确认后再入库。

请用 $ai-competitor-teardown 比较两款 AI 工具处理同一任务的流程。先和我确认分析目的，再给我一份实测取证方案。

请用 $pm-document-assistant 检查这版 PRD 和原型，列出研发评审前要补齐的材料和对应的验收标准。

请用 $tan-ze-ard 把这份 PRD 里的 Agent 功能写成可评审的 ARD，并标出尚未验证的工具。

请用 $accuracy-evals 比较基准和候选版本，先制定判分规则和评测集，按题保留原答，再复核回退并写报告。
```

精度测试评测附带 [虚构样例](skills/accuracy-evals/assets/example.json) 和 [离线复算说明](skills/accuracy-evals/references/records.md)。Python 3.9 以上版本可在本地生成十张表的字段和记录。飞书建表与真实模型调用需要相应授权。

工具箱不附带模型服务或 API 密钥。笔记助手不包含个人课程原文、私有飞书地址或固定的本机知识库路径；飞书写入需要环境提供已授权工具，Obsidian 入库需要本地文件访问能力。联网检索、Word、HTML 等任务需要运行环境提供相应工具；不同工具对 Skill 和元数据的支持可能不同。立项 Skill 沿用仅显式调用的设置。

## 公开版的范围

本仓库包含方法、模板、检查清单、离线辅助脚本、虚构示例与必要配置。私人随笔原文、对话改稿过程、具体作业案例及本机路径不在公开版中。

写作 Skill 保留个人表达取向，但公开版没有私人样本，不能据此保证复现某位作者。需要贴近自己的表达时，在当前任务提供愿意使用的素材或原稿即可，不必上传到公开仓库。

Skill 结构与引用已经检查；这些检查不代表所有模型和环境下的实际表现都已经验证。涉及市场、定价和产品状态的内容，应在使用时重新核实，保留事实、测算与假设的区别。

## 来源与许可

见 [来源说明](ACKNOWLEDGMENTS.md)。本仓库内容采用 [MIT License](LICENSE)。本许可不覆盖用户后续提供的私人材料或第三方内容。
