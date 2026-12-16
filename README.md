# xianxia-fight-seedance (v2 融合版)

**新一代仙侠打斗、御剑飞行与法术特效 · Seedance 2.5 提示词工作流**：把仙侠打斗、御剑破云、天降救美、双色法术对轰、寒银铁线/绳镖软兵器、雷云地裂、人斗巨兽、放大招、破防受击写成可直接贴进 Seedance 2.5（默认 21:9 横屏真人电影写实）的中文提示词；支持设计招式节奏与拆条切点、写首帧单镜头、规划法术特效设定图，并按生成结果或粗剪镜头号多轮返修。

## 知识来源与裁决优先级（v2 升级）

v2 融合版整合修正了原版 `xianxia-fight-seedance`（v1.0，保留在 Git tag `v1.0`）的全部实测经验与冲突项，知识来源包括：

- **最新六支核心学习视频与 21:9 真机实测范本**：
  - 《钢铁之躯》三代飞行力学与空战精华（起飞前兆、音爆圆洞、云海侧跟、高空俯冲、空中受击刹停）
  - 《尚气与十环传奇》水岸双色实物法宝（十环）与绳镖/水墙混战跑酷
  - 2.33:1 古风紫龙斜轴虚焦变速拉推（巨物尺度压迫）
  - 两条 21:9 Seedance 2.5 真机实测满分样片：15s 御剑破云 + 27s 雷云剑降救美
- **原版实测与逐帧拆解沉淀**：三段仙侠参考片（A/B/C）逐帧拆解、D 片飞行参考拆解，以及《风起玲珑骨》高空云海实测场（13 批约 75 条、四轮返修）。

**冲突裁决优先级**：
> 本次六支学习视频与 21:9 真机实测范本 > v2 打戏核心底线 > 原版实测经验 > 旧参考片规律

完整 8 项硬冲突裁决（如瞳孔真实反光 vs 眼睛自发光、高潮侧面强光贴脸受光、衣袍按景别分层、飞行收尾允许远去成点、按戏型分层节奏等）与 6 项“未实测转正”清单见 [references/00-冲突裁决与实测转正对照表.md](references/00-冲突裁决与实测转正对照表.md)。

采用 [Agent Skills](https://agentskills.io) 开放格式：Claude Code、Codex、Antigravity 等支持该格式的 agent 可直接安装；不支持技能的平台也可当系统提示词使用。

## 能做什么

| 任务 | 交付 |
| --- | --- |
| 写打戏 / 御剑 / 法术提示词 | 五区块提示词（素材引用 / 生成目标 / 光影设计 / 时间轴 / 保持一致），可直接上画布 |
| 设计一场打戏 | 强弱曲线、24 个实战拍型组合、节奏分层、拆条接口表（动作接刃） |
| 纯御剑飞行 / 破云长镜 | 3.0–5.0s 长镜沉浸结构（起飞→音爆圆洞→金云侧跟→远去成点），配合 `--flight` 校验 |
| 首帧单镜头 | 从一张首帧图一镜到底救远景/奇观的写法，配合 `--single-shot` 校验 |
| 规划法术特效设定图 | 列出特效图目、实物/能量主次与规避色偏要求 |
| 按结果多轮返修 | 按粗剪镜头号或成片问题查根因表，只改受影响段落 |
| 脚本自动校验 | `scripts/check_prompt.py` 查格式、节奏分层、常见遗漏和实测踩坑项 |

本仓库只写提示词，不调用任何生成服务。

## 目录

| 文件 | 内容 |
| --- | --- |
| `SKILL.md` | v2 工作流程、12 条新版打戏核心底线、节奏分层标准、五区块输出格式 |
| `references/00-冲突裁决与实测转正对照表.md` | 8 项新旧硬冲突裁决与 6 项“未实测转正”完整清单 |
| `references/01-飞行空战与破云御剑.md` | 御剑飞行、起飞前兆、音爆圆洞、云海侧跟、高空俯冲、空中受击刹停 |
| `references/02-特效光效与软兵器丝线.md` | 双色实物法宝、寒银铁线/绳镖三步拍法、瞳孔真实反光、雷云电弧、冰火元素与特效图准备 |
| `references/03-动作打击与巨物尺度.md` | 攻防一体缠斗、水墙跑酷、巨物斜轴压迫、慢动悬念、强弱曲线、表情与脱敏带伤 |
| `references/04-运镜过刀与节奏拍型.md` | 24 个实战拍型（含新增四大王牌模板）、强运镜、虚焦拉推与动作接刃 |
| `references/05-Seedance写法实测与返修.md` | Seedance 2.5 符号规范、首帧单镜头、平台黑屏避坑与多轮返修速查表 |
| `scripts/check_prompt.py` | v2 提示词自动校验脚本（新增 `--flight` 飞行长镜模式） |

## 安装

仓库根目录就是技能目录。克隆到所用 agent 的技能目录，文件夹名保持 `xianxia-fight-seedance`。

| Agent | 技能目录 |
| --- | --- |
| Claude Code | `~/.claude/skills/`（只给当前项目用：项目内 `.claude/skills/`） |
| Codex | `$CODEX_HOME/skills/`，默认 `~/.codex/skills/` |
| Antigravity | `~/.gemini/config/skills/` |
| 其他支持 Agent Skills 的工具 | 各工具的 skills 目录，以其文档为准 |

Windows PowerShell（以 Claude Code 为例；Codex 把 `.claude` 换成 `.codex`）：

```powershell
git clone https://github.com/pencil102411-cell/xianxia-fight-seedance.git "$HOME\.claude\skills\xianxia-fight-seedance"
```

macOS / Linux：

```bash
git clone https://github.com/pencil102411-cell/xianxia-fight-seedance.git ~/.claude/skills/xianxia-fight-seedance
```

安装后新开一个会话生效。以后更新：进入该目录执行 `git pull`。

## 检查脚本

只需要 Python 3，没有其他依赖。

```bash
python scripts/check_prompt.py 提示词.txt
```

可选参数：
- `--flight`：御剑飞行 / 破云 / 巨兽长镜模式
- `--single-shot`：首帧单镜头一镜到底模式
- `--music`：允许配乐，不查音乐禁词
- `--not-canvas`：不上画布、或画布 MCP 支持参考音频时加，允许 `(音频N)`

输出分「必须改」和「建议看」两类。

## 说明

- 参考片的拆解只有文字与结构规律，仓库里没有原片视频。
- 配合「上古影视工作流」插件（[shanggu-film-pipeline-fqllg](https://github.com/pencil102411-cell/shanggu-film-pipeline-fqllg)）使用时，存文件、进度表和上画布由插件负责，本技能专注打戏与御剑提示词。
