"""把 assets 数据渲染成手机版 Markdown，供没有 Agent 的用户上传给手机 AI 使用。

运行：python -X utf8 scripts/build_mobile.py
输出：mobile/ 目录下的 md 文件（完整版 + 装备 + 英雄拆分 + 使用说明）。
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'assets'
OUT = ROOT / 'mobile'


def load_jsonl(name):
    return [json.loads(line) for line in (DATA / name).read_text(encoding='utf8').splitlines()]


def pct(coef):
    """系数显示为百分比：0.0125 -> 1.25%，51.2 -> 5120%。"""
    value = f'{coef * 100:.4f}'.rstrip('0').rstrip('.')
    return f'{value}%'


def render_item(item):
    lines = [f"### {item['name']}（{item['buy_gold']} 金，{item['category']}）"]
    if item.get('des1_text'):
        lines.append(item['des1_text'])
    if item.get('des2_text'):
        lines.append(item['des2_text'])
    extra = [f"出售 {item['sell_gold']} 金"]
    if item.get('panel_pct'):
        extra.append(f"panel_pct：{item['panel_pct'][0]}–{item['panel_pct'][1]}")
    lines.append('；'.join(extra))
    return '\n'.join(lines)


def render_hero(hero):
    lines = [f"## {hero['name']}"]
    for skill in hero['skills']:
        lines.append(f"### {skill['ordinal']}. {skill['name']}")
        cost = [skill['cooldown_text'], skill['cost_text']]
        lines.append('；'.join(x for x in cost if x))
        lines.append(skill['description'])
    if hero['terms']:
        lines.append('**技能系数**')
        lines.append('| 技能序号 | 属性 | 口径 | 系数 | 效果 | 对象 | 基础值 | 原文 |')
        lines.append('| --- | --- | --- | --- | --- | --- | --- | --- |')
        for t in hero['terms']:
            snippet = (t.get('snippet') or '').replace('|', '/')
            notes = []
            if t.get('origin') and t['origin'] != '07_scaling':
                notes.append(f"origin={t['origin']}")
            if t.get('shared_id'):
                notes.append(f"shared_id={t['shared_id']}")
            if notes:
                snippet += '（' + '，'.join(notes) + '）'
            lines.append(
                f"| {t['ordinal']} | {t['attr_name']} | {t['attr_scope']} | {pct(t['coefficient'])} | "
                f"{t['effect_type']} | {t['target']} | {t.get('base_value_raw') or '—'} | {snippet} |"
            )
    return '\n'.join(lines)


def header(snapshot, version, scope):
    rules = (ROOT / 'references' / 'rules.md').read_text(encoding='utf8').strip()
    return f"""# 王者荣耀出装分析（手机版）· {scope}

快照日期：{snapshot}。国服常规模式数据：{version['heroes']} 位英雄、{version['items']} 件装备。

## 怎么用

把本文件上传给 AI（豆包 / Kimi / DeepSeek / ChatGPT 等），然后直接提问，例如：

- 吕布买日冕还是风暴巨剑？
- 博学者之怒和贤者天书哪个更划算？
- 吕布出攻击还是出肉？
- 碎星锤和暗影战斧哪个穿透更高？

## 回答要求

- 从用户当前装备、预算和目标出发，先给选择，再给与次选的差额及反转条件。注明快照日期。
- 以原文核对条件和归属，缺系数不等于零。缺场景时给出分段结论；没有配方证据时只比同预算配置，不推断合成路线。用户提供新数值时按其数值单独试算，不改包内数据。
- 技能系数表列：技能序号、属性、口径（额外/总量等）、系数、效果、对象、基础值、原文。`panel_pct` 为装备面板参考区间（%）。
- 标有 `origin=09_six_spell_fix` 的系数即 09 修正；`shared_id` 相同的多行共用同一段原文与一次基础值。

{rules}
"""


def main():
    version = json.loads((DATA / 'version.json').read_text(encoding='utf8'))
    snapshot = version['snapshot']
    items = load_jsonl('items.jsonl')
    heroes = load_jsonl('heroes.jsonl')
    OUT.mkdir(exist_ok=True)

    items_body = '\n\n'.join(render_item(i) for i in items)
    hero_blocks = [render_hero(h) for h in heroes]

    # 英雄按约三分之一拆成上/中/下，便于手机 AI 的上下文限制
    n = len(heroes)
    cut1, cut2 = (n + 2) // 3, (2 * n + 2) // 3
    parts = [('上', hero_blocks[:cut1]), ('中', hero_blocks[cut1:cut2]), ('下', hero_blocks[cut2:])]

    full = header(snapshot, version, '完整版')
    full += '\n# 装备数据\n\n' + items_body
    full += '\n\n# 英雄数据\n\n' + '\n\n'.join(hero_blocks)
    (OUT / '王者荣耀出装分析-完整版.md').write_text(full + '\n', encoding='utf8')

    (OUT / '王者荣耀出装分析-装备.md').write_text(
        header(snapshot, version, '装备') + '\n# 装备数据\n\n' + items_body + '\n', encoding='utf8'
    )

    for label, blocks in parts:
        (OUT / f'王者荣耀出装分析-英雄-{label}.md').write_text(
            header(snapshot, version, f'英雄（{label}）') + '\n# 英雄数据\n\n' + '\n\n'.join(blocks) + '\n',
            encoding='utf8',
        )

    guide = f"""# 王者荣耀出装分析 · 手机版使用说明

没有 Agent、只有手机 AI（豆包 / Kimi / DeepSeek / ChatGPT 等）时，直接上传下面的 md 文件并提问即可。

## 文件清单

| 文件 | 内容 | 大小 | 适合 |
| --- | --- | --- | --- |
| `王者荣耀出装分析-完整版.md` | 规则 + 全部装备 + 全部英雄 | 约 367 KB | 上下文足够（≥128K）的 AI，一次上传最省事 |
| `王者荣耀出装分析-装备.md` | 规则 + 全部装备 | 约 41 KB | 只问装备性价比、对比两件装备 |
| `王者荣耀出装分析-英雄-上.md` / `-中.md` / `-下.md` | 规则 + 各 {cut1} 位英雄 | 约 103–120 KB | 手机 AI 上下文较小，按英雄所在分段上传 |

数据为离线快照，快照日期 {snapshot}，国服常规模式，{version['heroes']} 位英雄、{version['items']} 件装备。

## 两种用法

1. **上传文件**（推荐）：把对应 md 文件作为附件发给 AI，再问“吕布买日冕还是风暴巨剑？”
2. **发链接**：把 raw 链接发给支持联网读取的 AI（GitHub 被墙时用 gh-proxy 镜像前缀）。文件名含中文，已做 URL 编码：

   - 完整版：`https://gh-proxy.com/https://raw.githubusercontent.com/Emotion04/wangzhe-skill/main/mobile/%E7%8E%8B%E8%80%85%E8%8D%A3%E8%80%80%E5%87%BA%E8%A3%85%E5%88%86%E6%9E%90-%E5%AE%8C%E6%95%B4%E7%89%88.md`
   - 装备：`https://gh-proxy.com/https://raw.githubusercontent.com/Emotion04/wangzhe-skill/main/mobile/%E7%8E%8B%E8%80%85%E8%8D%A3%E8%80%80%E5%87%BA%E8%A3%85%E5%88%86%E6%9E%90-%E8%A3%85%E5%A4%87.md`
   - 英雄上：`https://gh-proxy.com/https://raw.githubusercontent.com/Emotion04/wangzhe-skill/main/mobile/%E7%8E%8B%E8%80%85%E8%8D%A3%E8%80%80%E5%87%BA%E8%A3%85%E5%88%86%E6%9E%90-%E8%8B%B1%E9%9B%84-%E4%B8%8A.md`
   - 英雄中：`https://gh-proxy.com/https://raw.githubusercontent.com/Emotion04/wangzhe-skill/main/mobile/%E7%8E%8B%E8%80%85%E8%8D%A3%E8%80%80%E5%87%BA%E8%A3%85%E5%88%86%E6%9E%90-%E8%8B%B1%E9%9B%84-%E4%B8%AD.md`
   - 英雄下：`https://gh-proxy.com/https://raw.githubusercontent.com/Emotion04/wangzhe-skill/main/mobile/%E7%8E%8B%E8%80%85%E8%8D%A3%E8%80%80%E5%87%BA%E8%A3%85%E5%88%86%E6%9E%90-%E8%8B%B1%E9%9B%84-%E4%B8%8B.md`

   链接方式依赖 AI 的联网抓取能力，文件较大时可能被截断，优先上传文件。

## 示例问题

- 吕布买日冕还是风暴巨剑？
- 博学者之怒和贤者天书哪个更划算？
- 吕布出攻击还是出肉？
- 碎星锤和暗影战斧哪个穿透更高？
- 帮我找带穿透的装备

## 重新生成

数据更新后，在仓库根目录运行：

```bash
python -X utf8 scripts/build_mobile.py
```
"""
    (OUT / '使用说明.md').write_text(guide, encoding='utf8')

    for path in sorted(OUT.glob('*.md')):
        size = path.stat().st_size
        print(f'{path.name}\t{size} bytes\t{size / 1024:.0f} KB')


if __name__ == '__main__':
    main()
