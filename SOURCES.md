# Skill 来源索引

本页收录工具箱中的 73 个外部或系统调用入口，按 2026 年 11 月 27 日的目录核对。可按用途浏览，也可搜索完整调用名。可安装的原创 Skill 见[仓库首页](README.md)。本页登记来源，第三方代码和插件文件由各自的提供方分发。

## 单独安装的 Skill

| 用途 | 调用名 | 来源 |
|---|---|---|
| H3 多模态视频提示词 | `$h3-prompt-writing` | [MiniMax H3 官方 Skills 目录](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills) |
| 3D 动画、合作游戏开场、品牌宣传片 | `$3d-animation-short-generator`、`$co-op-game-intro-generator`、`$brand-promo-video-generator` | [MiniMax H3 官方 Skills 目录](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills) |
| 手绘与实拍、极简产品广告、音乐视频字幕 | `$handdrawn-live-video-generator`、`$minimalist-product-ad-generator`、`$music-video-subtitle-generator` | [MiniMax H3 官方 Skills 目录](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills) |
| 拼贴讲解、纸艺定格 | `$paper-collage-explainer-generator`、`$papercraft-stop-motion-explainer` | [MiniMax H3 官方 Skills 目录](https://github.com/MiniMax-AI/MiniMax-H3/tree/main/skills) |
| AI 产品开发与上线 | `$ai-product-starter-kit` | 上游项目现名 [hubooooooo/idea-to-launch-kit](https://github.com/hubooooooo/idea-to-launch-kit) |
| Agent 产品架构与搭建 | `$agent-builder` | 上游项目现名 [hubooooooo/agent-workshop](https://github.com/hubooooooo/agent-workshop) |
| 用代码制作视频 | `$remotion-best-practices` | [remotion-dev/skills](https://github.com/remotion-dev/skills) |
| 从网页或前端项目制作产品视频 | `$video-shotcraft` | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) |
| 中文写作与改稿 | `$human-writing` | [KKKKhazix/human-writing · v1.1.0](https://github.com/KKKKhazix/human-writing/tree/v1.1.0/human-writing) |
| 交互设计、原型与演示 | `$huashu-design` | [alchaincyf/huashu-design](https://github.com/alchaincyf/huashu-design) |
| 软件与文件技术分析 | `$reverse-engineer-anything` | [morluto/rea](https://github.com/morluto/rea) |
| Paul Graham 视角 | `$paul-graham-perspective` | [alchaincyf/paul-graham-skill](https://github.com/alchaincyf/paul-graham-skill) |
| 中文 PPT 模板 | `$gorden-ppt-skill` | [GordenSun/GordenPPTSkill](https://github.com/GordenSun/GordenPPTSkill) |
| Tabbit 浏览器操作 | `$tabbit` | 随 Tabbit 客户端提供。[官方产品页](https://www.tabbit.com/) |
| 公司研究 | `$hjh-company-research` | 来自独立分发的 Skill 包，公开上游地址待核实。 |

H3 提示词入口可单独用于编写提示词。其余八个 MiniMax 创作流程的完整执行依赖 MiniMax Hub 提供的工具。

## Codex 系统入口

| 用途 | 调用名 | 来源 |
|---|---|---|
| 图像生成、OpenAI 文档、Skill 创建与安装 | `$imagegen`、`$openai-docs`、`$skill-creator`、`$skill-installer` | [OpenAI 系统 Skills 公开目录](https://github.com/openai/skills/tree/main/skills/.system) |
| 状态栏配置 | `$create-statusline` | Codex 系统随附。公开源码位置待核实。[官方 Skill 文档](https://learn.chatgpt.com/docs/build-skills) |

## 插件提供的入口

调用名保留插件前缀。Remotion 的独立安装版和插件版各自有入口。标为产品文档的链接用于了解功能和获取渠道；插件是否可用，取决于使用环境及授权。

| 提供方／用途 | 调用名 | 来源 |
|---|---|---|
| ChatCut · 使用帮助、故障和交互表单 | `$chatcut-desktop:chatcut-plugin-basics`、`$chatcut-desktop:product-help`、`$chatcut-desktop:known-errors`、`$chatcut-desktop:widget-forms` | [ChatCut-Inc/agent-plugin](https://github.com/ChatCut-Inc/agent-plugin) |
| ChatCut · 素材、多机位、口播、转写 | `$chatcut-desktop:asset-import`、`$chatcut-desktop:multicam-sync`、`$chatcut-desktop:talking-head-guide`、`$chatcut-desktop:transcription` | [ChatCut-Inc/agent-plugin](https://github.com/ChatCut-Inc/agent-plugin) |
| ChatCut · 动效、着色器、数字人、视频生成 | `$chatcut-desktop:create-motion-graphics`、`$chatcut-desktop:shader-gen`、`$chatcut-desktop:digital-human`、`$chatcut-desktop:video-gen` | [ChatCut-Inc/agent-plugin](https://github.com/ChatCut-Inc/agent-plugin) |
| ChatCut · 声音、音乐、视频翻译 | `$chatcut-desktop:voice`、`$chatcut-desktop:music`、`$chatcut-desktop:video-translation` | [ChatCut-Inc/agent-plugin](https://github.com/ChatCut-Inc/agent-plugin) |
| ChatCut · 验收与导出 | `$chatcut-desktop:verification`、`$chatcut-desktop:export` | [ChatCut-Inc/agent-plugin](https://github.com/ChatCut-Inc/agent-plugin) |
| Remotion · 总入口、文档、新建与预览 | `$remotion:remotion-best-practices`、`$remotion:remotion-docs`、`$remotion:remotion-create`、`$remotion:remotion-studio` | [remotion-dev/skills](https://github.com/remotion-dev/skills) |
| Remotion · 动画、交互、字幕、地图 | `$remotion:remotion-markup`、`$remotion:remotion-interactivity`、`$remotion:remotion-captions`、`$remotion:remotion-maps` | [remotion-dev/skills](https://github.com/remotion-dev/skills) |
| Remotion · 多媒体、导出、应用与升级 | `$remotion:remotion-multimedia`、`$remotion:remotion-render`、`$remotion:remotion-saas`、`$remotion:remotion-upgrade` | [remotion-dev/skills](https://github.com/remotion-dev/skills) |
| OpenAI 的 Google Drive 插件 · 文件、文档、表格、幻灯片、评论 | `$google-drive:google-drive`、`$google-drive:google-docs`、`$google-drive:google-sheets`、`$google-drive:google-slides`、`$google-drive:google-drive-comments` | [OpenAI 插件公开目录](https://github.com/openai/plugins/tree/main/plugins/google-drive) |
| OpenAI · 写作风格 | `$write-like-me:write-like-me` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · 可视化 | `$visualize:visualize` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · 插件管理 | `$plugin-management:plugin-management` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · 表格与 Excel | `$spreadsheets:Spreadsheets`、`$spreadsheets:excel-live-control` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · Word 等文档 | `$documents:documents` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · PDF | `$pdf:pdf` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · 演示文稿 | `$presentations:Presentations` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · 可复用模板 | `$template-creator:template-creator` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · 桌面宠物 | `$work-pets:pets`、`$work-pets:create-pet`、`$work-pets:update-pet` | [OpenAI 插件文档](https://learn.chatgpt.com/docs/plugins) |
| OpenAI · 网站制作与改版 | `$sites:sites`、`$sites:sites-remix` | [ChatGPT Sites 产品文档](https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites) |
