# 王者荣耀出装分析 Skill（wzry-builds）

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![npx install](https://img.shields.io/badge/npx_skills_add-wangzhe--skill-blue?logo=npm)](https://www.npmjs.com/package/skills)

一个面向 AI Agent 的《王者荣耀》国服常规模式出装分析 Skill。内置全英雄技能数据与装备数据快照，让 Agent 根据**技能加成、装备属性、当前预算**回答：

- 这件装备和那件装备买哪个更划算？（如「吕布买日冕还是巨剑」）
- 某个英雄该出攻击还是出肉？技能吃额外攻击还是额外生命？
- 装备性价比如何？多少钱买什么最赚？购买临界点在哪？

> 数据为**离线快照**（2026-12-30 采集），不联网、不查实时胜率与战绩，仅覆盖国服常规模式。

## 安装

需要 Node.js >= 22.20（`npx skills` 命令由 [skills CLI](https://www.npmjs.com/package/skills) 提供）。

### 方式一：npx 安装（推荐）

```bash
# 安装到当前项目（写入 .claude/skills/ 等对应 Agent 目录）
npx skills add Emotion04/wangzhe-skill --skill wzry-builds

# 全局安装（写入 ~/.claude/skills/，所有项目可用）
npx skills add Emotion04/wangzhe-skill --skill wzry-builds -g

# 指定 Agent（claude-code / codex / cursor / opencode 等）
npx skills add Emotion04/wangzhe-skill --skill wzry-builds -a claude-code
```

安装时若提示选择 Agent，按你正在使用的工具选择即可。

### 方式二：国内镜像安装（GitHub 被墙时）

`npx skills` 支持直接传入任意 Git URL。把 GitHub 地址拼在 `gh-proxy` 镜像前缀后即可，其余参数不变：

```bash
# gh-proxy.com（推荐）
npx skills add "https://gh-proxy.com/https://github.com/Emotion04/wangzhe-skill" --skill wzry-builds

# 备用镜像 ghproxy.net
npx skills add "https://ghproxy.net/https://github.com/Emotion04/wangzhe-skill" --skill wzry-builds

# 全局安装同样适用
npx skills add "https://gh-proxy.com/https://github.com/Emotion04/wangzhe-skill" --skill wzry-builds -g
```

如果 **npm 本身也被墙**，给 npx 指定国内 registry：

```bash
npx --registry=https://registry.npmmirror.com skills add "https://gh-proxy.com/https://github.com/Emotion04/wangzhe-skill" --skill wzry-builds
```

> `gh-proxy.com`、`ghproxy.net` 均为第三方公益镜像，可用性可能变化；一个不通换另一个即可。

### 方式三：手动安装（无需 npx）

```bash
# 直接下载 zip（镜像）
curl -L "https://gh-proxy.com/https://github.com/Emotion04/wangzhe-skill/archive/refs/heads/main.zip" -o wangzhe-skill.zip
```

解压后把整个目录放到 Agent 的技能目录下，并确保目录名为 `wzry-builds`：

- Claude Code：`~/.claude/skills/wzry-builds/`（全局）或项目内 `.claude/skills/wzry-builds/`
- Codex / Cursor / OpenCode 等：对应 Agent 的 `skills/` 目录

目录内需包含 `SKILL.md`（`name` 为 `wzry-builds`）。

### 安装后验证

直接对 Agent 说：

```text
吕布买日冕还是风暴巨剑？
博学者之怒和贤者天书哪个更划算？
```

Agent 应自动触发 `wzry-builds` 技能并给出带快照日期的结论。也可以在对话中手动调用 `/wzry-builds`（Claude Code）。

### 方式四：手机版（没有 Agent，只有手机 AI）

不需要 Agent，把 `mobile/` 目录下的 Markdown 文件作为附件发给手机 AI（豆包 / Kimi / DeepSeek / ChatGPT 等），直接提问即可：

| 文件 | 内容 | 大小 | 适合 |
| --- | --- | --- | --- |
| `王者荣耀出装分析-完整版.md` | 规则 + 全部装备 + 全部英雄 | 约 367 KB | 上下文足够的 AI，一次上传最省事 |
| `王者荣耀出装分析-装备.md` | 规则 + 全部装备 | 约 41 KB | 只问装备对比、性价比 |
| `王者荣耀出装分析-英雄-上.md` / `-中.md` / `-下.md` | 规则 + 各 49 位英雄 | 约 103–120 KB | 手机 AI 上下文较小，按英雄所在分段上传 |
| `使用说明.md` | 文件清单与用法 | 约 2 KB | 给手机用户的说明 |

也可以把 raw 链接发给支持联网读取的 AI（GitHub 被墙时用 gh-proxy 镜像前缀）：

```text
https://gh-proxy.com/https://raw.githubusercontent.com/Emotion04/wangzhe-skill/main/mobile/王者荣耀出装分析-完整版.md
```

文件名含中文，部分客户端需要 URL 编码；直接上传文件更稳妥。数据更新后运行 `python -X utf8 scripts/build_mobile.py` 重新生成。

## 使用示例

| 你可以这样问 | Skill 会做什么 |
| --- | --- |
| 吕布买日冕还是巨剑？ | 对比同预算装备的面板收益与差额，给出反转条件 |
| 帽子多少法强超过天书？ | 读取技能系数与被动规则，计算购买临界点 |
| 吕布出攻击还是出肉？ | 按技能加成（额外攻击 / 额外生命）判断收益方向 |
| 碎星锤和暗影战斧哪个穿透更高？ | 按固定穿透 / 比例穿透公式计算交点 |
| 帮我找带穿透的装备 | 在装备与英雄中检索候选名称 |

## 数据与边界

- **快照日期**：2026-12-30（`assets/version.json` 中的 `snapshot`）。
- **数据规模**：141 位英雄、123 件装备、574 个技能、762 条结构化系数。
- **数据来源**：王者荣耀官网（`pvp.qq.com`）英雄与装备页面。
- **不适用**：国际服、其他游戏、实时胜率、账号战绩、版本最新改动（可让 Agent 按你提供的新数值单独试算，不会改包内数据）。
- **运行依赖**：查询脚本 `scripts/query.py` 仅需 Python 3.9+ 标准库；无法运行 Python 时 Agent 会直接检索 `assets/*.jsonl`。

## 仓库结构

```text
wangzhe-skill/
├── SKILL.md               # 技能入口（frontmatter + 核心指令）
├── scripts/
│   ├── query.py           # 查询脚本：item / hero / find 三种模式
│   └── build_mobile.py    # 生成手机版 Markdown
├── references/
│   └── rules.md           # 常规模式计算口径与规则
├── assets/
│   ├── heroes.jsonl       # 英雄技能与系数（每行一个实体）
│   ├── items.jsonl        # 装备属性与价格
│   └── version.json       # 快照元数据与文件校验和
├── mobile/                # 手机版 Markdown（上传给手机 AI 使用）
├── skills.sh.json         # skills.sh 分组配置
├── README.md
└── LICENSE
```

## 常见问题

**安装后 Agent 没触发技能？**
确认技能目录名是 `wzry-builds`，且 `SKILL.md` 的 frontmatter `name` 也是 `wzry-builds`；重启或重新打开 Agent 会话。

**镜像地址失效？**
换用另一个镜像（`gh-proxy.com` / `ghproxy.net`），或使用方式三手动下载。

**数据过时？**
这是离线快照。新版本改动请直接告诉 Agent 新数值，让它基于快照数据试算。

## 许可

MIT License · Copyright © 2026 Emotion04
