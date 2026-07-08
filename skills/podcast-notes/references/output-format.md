# Podcast Notes Output Format

Use this format when creating Chinese Obsidian podcast notes.

## Episode Folder

Create one folder per episode:

```text
<节目名>/<期数 简短标题>/
  文字稿.md
  知识梳理.md
```

Keep the folder title short enough to scan in Obsidian. Prefer `E232 餐饮出海` over the full episode subtitle.

## `文字稿.md`

Purpose: turn a long transcript into a readable, topic-organized episode record.

Required structure:

```markdown
---
title: <节目名> <期数> <完整标题>
date: YYYY-MM-DD
tags: [podcast, <节目名>, <主题1>, <主题2>]
---

# <期数> <标题>

**嘉宾：** <嘉宾与身份>  # omit if unknown

---

## 一、<主题标题>

- <high-density bullet preserving facts, examples, and numbers>
- <another bullet>

## 二、<主题标题>

...
```

Style rules:

- Use Chinese numbered section headings: `一、二、三`.
- Use `###` subheadings when one large theme contains multiple cases.
- Prefer bullets for information-heavy sections; use short paragraphs only for narrative transitions.
- Preserve concrete data with bold emphasis, e.g. `**2740 万美元**`, `**5~15 年**`.
- Keep causal mechanisms explicit: "为什么有效", "怎么做到", "限制是什么".
- Include notable guests near the top when known.
- Do not keep filler such as greetings, ads, repeated host acknowledgements, false starts, or "嗯/然后/就是".

Quality bar:

- A reader who has not heard the episode should understand the full argument and important evidence.
- The note should be more structured than a transcript but more faithful than an essay.
- Avoid turning the episode into generic business advice; retain episode-specific examples.

## `知识梳理.md`

Purpose: synthesize durable ideas from the episode.

Required structure:

```markdown
---
title: 知识梳理 | <节目名> <期数> <短标题>
date: YYYY-MM-DD
tags: [podcast, 知识梳理, <主题1>, <主题2>]
---

# 知识梳理：<一句话概括主题>

---

## 核心观点

### 1. <观点标题>
<one concise paragraph explaining the argument with episode evidence.>

> **启示**：<transferable insight>

## 重要概念

### <概念名>
<definition and why it matters.>

## 值得深入探索的方向

- **<方向>**：<why it is worth exploring>

## 可行动的建议

1. **<建议>**：<specific action>
```

Style rules:

- Use 3-7 core viewpoints.
- Each viewpoint must include a mechanism, not just a claim.
- Use `> **启示**：` to separate transferable insight from episode facts.
- "重要概念" should define reusable concepts, mental models, or industry mechanisms.
- "值得深入探索的方向" should be researchable questions or cases.
- "可行动的建议" should be concrete and testable.

Quality bar:

- `知识梳理.md` must not duplicate the same section list as `文字稿.md`.
- It should answer: "What should I remember six months later?"
- It should surface transferable models while staying grounded in the episode.

## Metadata Heuristics

- Date: use episode publish date if known; otherwise use today's date.
- Tags: include `podcast`, show name, and 3-6 topic tags.
- Title: include episode number when available.
- Unknown guest: omit the guest line instead of inventing.

## Common Transformations

- Raw chronological transcript -> thematic sections.
- Speaker chatter -> omitted unless it changes meaning.
- Repeated examples -> one representative bullet.
- Long anecdote -> concise causal summary plus key detail.
- Vague source claim -> mark as "节目中提到" if needed; do not overstate certainty.
