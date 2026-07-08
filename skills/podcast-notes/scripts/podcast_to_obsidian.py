#!/usr/bin/env python3
"""
播客转录 → Obsidian 笔记
用法：python3 podcast_to_obsidian.py <音频文件路径> [播客标题] [--show 节目名] [--episode 期数短标题] [--out 目录]
"""

import sys
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
from typing import Optional

DEFAULT_PODCAST_DIR = Path("/Users/vespergu/wiki/Podcast")
MLX_WHISPER = Path.home() / "Library/Python/3.9/bin/mlx_whisper"


def transcribe(audio_path: str) -> str:
    print(f"正在转录：{audio_path}")
    result = subprocess.run(
        [str(MLX_WHISPER), audio_path, "--model", "mlx-community/whisper-large-v3-turbo", "--output-format", "txt"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print("转录出错：", result.stderr)
        sys.exit(1)

    # mlx_whisper 输出文件与音频同目录，后缀 .txt
    txt_path = Path(audio_path).with_suffix(".txt")
    if txt_path.exists():
        return txt_path.read_text(encoding="utf-8")

    # fallback：从 stdout 取
    return result.stdout


def call_claude(transcript: str, title: str) -> tuple[str, str]:
    """调用 Claude CLI 生成两份笔记"""
    prompt_transcript = f"""请将以下播客转录文本整理成一份结构清晰的文字稿。
要求：
- 按主题/话题分段，添加小标题
- 修正口语化表达，使其更易读
- 保留关键引用和具体数据
- 使用 Markdown 格式

播客标题：{title}

原始转录：
{transcript}"""

    prompt_knowledge = f"""请根据以下播客转录，提炼一份知识梳理文档。
要求：
- 核心观点（3-7条）
- 重要概念解释
- 可行动的建议（如有）
- 值得深入探索的方向
- 使用 Markdown 格式，结构清晰

播客标题：{title}

原始转录：
{transcript}"""

    def run_claude(prompt):
        result = subprocess.run(
            ["claude", "-p", prompt],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            print("Claude 调用出错：", result.stderr)
            return ""
        return result.stdout

    print("正在生成文字稿...")
    transcript_note = run_claude(prompt_transcript)
    print("正在生成知识梳理...")
    knowledge_note = run_claude(prompt_knowledge)

    return transcript_note, knowledge_note


def sanitize_path_part(value: str) -> str:
    return value.replace("/", "-").replace(":", "-").strip()


def save_to_obsidian(
    title: str,
    transcript_note: str,
    knowledge_note: str,
    output_root: Path,
    show: Optional[str] = None,
    episode: Optional[str] = None,
):
    date_str = datetime.now().strftime("%Y-%m-%d")
    safe_title = sanitize_path_part(title)

    if show:
        episode_dir_name = sanitize_path_part(episode or safe_title)
        target_dir = output_root / sanitize_path_part(show) / episode_dir_name
        transcript_path = target_dir / "文字稿.md"
        knowledge_path = target_dir / "知识梳理.md"
    else:
        target_dir = output_root
        transcript_path = target_dir / f"{date_str} {safe_title} - 文字稿.md"
        knowledge_path = target_dir / f"{date_str} {safe_title} - 知识梳理.md"

    target_dir.mkdir(parents=True, exist_ok=True)

    frontmatter = f"---\ntitle: {title}\ndate: {date_str}\ntags: [podcast]\n---\n\n"

    transcript_path.write_text(frontmatter + transcript_note, encoding="utf-8")
    knowledge_path.write_text(frontmatter + knowledge_note, encoding="utf-8")

    print(f"\n已保存：")
    print(f"  {transcript_path}")
    print(f"  {knowledge_path}")


def main():
    parser = argparse.ArgumentParser(description="播客音频转录并生成 Obsidian 笔记")
    parser.add_argument("audio_path", help="音频文件路径")
    parser.add_argument("title", nargs="?", help="播客标题；省略时使用音频文件名")
    parser.add_argument("--show", help="节目名，例如：硅谷101")
    parser.add_argument("--episode", help="期数短标题，例如：E232 餐饮出海")
    parser.add_argument("--out", default=str(DEFAULT_PODCAST_DIR), help=f"输出根目录，默认：{DEFAULT_PODCAST_DIR}")
    args = parser.parse_args()

    audio_path = args.audio_path
    title = args.title if args.title else Path(audio_path).stem

    if not Path(audio_path).exists():
        print(f"文件不存在：{audio_path}")
        sys.exit(1)

    transcript = transcribe(audio_path)
    if not transcript.strip():
        print("转录结果为空，请检查音频文件")
        sys.exit(1)

    print(f"转录完成，共 {len(transcript)} 字符")
    transcript_note, knowledge_note = call_claude(transcript, title)
    save_to_obsidian(
        title,
        transcript_note,
        knowledge_note,
        Path(args.out),
        show=args.show,
        episode=args.episode,
    )
    print("\n全部完成！")


if __name__ == "__main__":
    main()
