---
name: podcast-notes
description: Generate structured Chinese Obsidian podcast notes from audio, video, transcripts, rough summaries, or episode links. Use when Codex needs to transcribe a podcast, clean up a podcast transcript, create a two-file podcast note set, organize notes under a Podcast vault/wiki folder, or reproduce the user's existing format with `文字稿.md` and `知识梳理.md`.
---

# Podcast Notes

Create a reusable Obsidian-ready note set for each podcast episode. Match the user's existing style: one episode folder containing `文字稿.md` and `知识梳理.md`.

## Workflow

1. Identify inputs:
   - Audio/video file: prefer running `scripts/podcast_to_obsidian.py` when the user wants the standard end-to-end workflow.
   - Existing transcript: use it directly; clean obvious speech artifacts without inventing facts.
   - Episode link or title only: gather transcript or show notes when available; otherwise ask for source material.

2. Infer metadata:
   - Podcast/show name, episode number, episode title, guests, date, and topical tags.
   - Preserve concrete numbers, names, dates, places, organizations, and examples from the source.
   - If metadata is unknown, use conservative placeholders only when necessary.

3. Choose output location:
   - Default to `/Users/vespergu/wiki/Podcast/<节目名>/<期数 标题>/` when the user asks for the wiki podcast format.
   - Use `/Users/vespergu/Documents/Obsidian Vault/Podcast/<节目名>/<期数 标题>/` when the user asks for Obsidian Vault output.
   - If the user provides a target folder, follow it.

4. Produce exactly two Markdown files unless the user asks otherwise:
   - `文字稿.md`: topic-organized, readable transcript notes.
   - `知识梳理.md`: distilled knowledge document.

5. Validate the notes:
   - Confirm frontmatter exists and includes `title`, `date`, and `tags`.
   - Confirm headings are readable in Obsidian.
   - Confirm `知识梳理.md` does not merely repeat `文字稿.md`; it should synthesize.
   - Confirm no unsupported facts were added.

## Script Workflow

Use `scripts/podcast_to_obsidian.py` for local audio files when the user wants the established automated pipeline:

```bash
python3 scripts/podcast_to_obsidian.py "<audio-file>" "<完整标题>" --show "<节目名>" --episode "<期数 短标题>"
```

The script:

- Transcribes with local `mlx_whisper` at `~/Library/Python/3.9/bin/mlx_whisper`.
- Calls `claude -p` twice to generate `文字稿` and `知识梳理`.
- Defaults output to `/Users/vespergu/wiki/Podcast`.
- When `--show` is supplied, writes the canonical two-file folder:

```text
/Users/vespergu/wiki/Podcast/<节目名>/<期数 短标题>/文字稿.md
/Users/vespergu/wiki/Podcast/<节目名>/<期数 短标题>/知识梳理.md
```

Use `--out "<path>"` to override the output root. If `mlx_whisper` or `claude` fails, report the failing tool and continue manually from any generated transcript when possible.

## Output Contract

Read `references/output-format.md` before generating or editing final files. It defines the exact structure, tone, and quality bar derived from the user's existing podcast notes.

## Writing Rules

- Write in concise, high-density Chinese.
- Prefer topic headings over timestamp blocks unless the user explicitly wants timestamps.
- Keep names and figures precise; bold only high-signal numbers, mechanisms, and conclusions.
- Preserve the episode's argument structure, not the raw order when a cleaner thematic order improves comprehension.
- Use `---` separators sparingly, following the existing sample style.
- Do not add generic "金句" or "总结" sections unless supported by the source or requested.
- Do not create marketing copy; produce durable knowledge notes.

## File Naming

Use this structure by default:

```text
<PodcastRoot>/<节目名>/<期数 标题>/文字稿.md
<PodcastRoot>/<节目名>/<期数 标题>/知识梳理.md
```

Examples:

```text
/Users/vespergu/wiki/Podcast/硅谷101/E232 餐饮出海/文字稿.md
/Users/vespergu/wiki/Podcast/硅谷101/E232 餐饮出海/知识梳理.md
```

Sanitize only filesystem-hostile characters such as `/` and `:` in directory names.
