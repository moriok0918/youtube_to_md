#!/usr/bin/env python3
"""Consistency check for the youtube_to_md skill repository.

Verifies that README.md, SKILL.md and skill.yaml agree on the standard
format: separator length, no appendix / verification sections, multi-URL
handling, file-name sanitization, date and tag rules, proofreading-log
placement, and chat-attachment delivery (single .md or zip).
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEPARATOR = "━" * 43

errors = []


def read(name):
    path = ROOT / name
    if not path.is_file():
        errors.append(f"missing file: {name}")
        return ""
    return path.read_text(encoding="utf-8")


def require(text, needle, where):
    if needle not in text:
        errors.append(f"{where}: missing {needle!r}")


def forbid(text, needle, where):
    if needle in text:
        errors.append(f"{where}: must not contain {needle!r}")


readme = read("README.md")
skill = read("SKILL.md")
skill_yaml = read("skill.yaml")
dictionary = read("references/proofreading-dictionary.md")

# Separator: every run of ━ longer than one character must be exactly 43.
for name, text in (("README.md", readme), ("SKILL.md", skill)):
    runs = [len(m.group()) for m in re.finditer("━+", text)]
    long_runs = [n for n in runs if n > 1]
    if not long_runs or any(n != 43 for n in long_runs):
        errors.append(f"{name}: separator runs must all be 43, got {runs}")
    require(text, SEPARATOR, name)

# skill.yaml must describe the current format, not the removed appendix.
forbid(skill_yaml, "verification sections", "skill.yaml")
require(skill_yaml, 'name: "youtube_to_md"', "skill.yaml")
require(skill_yaml, "include_in_prompt: false", "skill.yaml")

# Multi-URL handling must be specified in both README and SKILL.
require(readme, "複数のURL", "README.md")
require(skill, "multiple URLs", "SKILL.md")
require(skill, "continue with the rest", "SKILL.md")

# File-name sanitization, date and tag rules.
require(skill, "Sanitize the title", "SKILL.md")
require(readme, "置き換え", "README.md")
require(skill, "date the commentary was created", "SKILL.md")
require(readme, "解説を作成した日付", "README.md")
require(skill, "central topic", "SKILL.md")

# Japanese commentary for Japanese and English videos.
require(skill, "always write the commentary markdown in Japanese", "SKILL.md")
require(skill, "Japanese or English", "SKILL.md")
require(readme, "日本語の解説Markdown", "README.md")
require(readme, "日本語・英語動画", "README.md")
require(skill_yaml, "Japanese narrative commentary", "skill.yaml")
forbid(skill, "English only when the user explicitly asks", "SKILL.md")
forbid(readme, "日本語動画のみ", "README.md")

# Timestamps are kept by default.
require(skill, "by default", "SKILL.md")

# Proofreading log placement and naming.
require(skill, "_proofreading-log.md", "SKILL.md")
require(readme, "_proofreading-log.md", "README.md")

# Delivery is commentary markdown only, attached in chat; no Google Drive.
require(skill, "Deliver the commentary markdown only", "SKILL.md")
require(skill, "youtube-md_YYYY-MM-DD.zip", "SKILL.md")
require(skill, "Do not save anything to Google Drive", "SKILL.md")
require(readme, "チャット添付", "README.md")
require(readme, "成果物は解説Markdownのみ", "README.md")
require(skill_yaml, "chat attachment", "skill.yaml")
forbid(skill, "Save to Google Drive", "SKILL.md")
forbid(readme, "Google Driveへ保存され", "README.md")

# Single default acquisition route (Wave API), fallbacks, log record.
wave_client = read("scripts/wave_transcript.py")
require(wave_client, "https://wave.co/api/tools/youtube-transcript", "scripts/wave_transcript.py")
require(skill, "scripts/wave_transcript.py", "SKILL.md")
require(readme, "scripts/wave_transcript.py", "README.md")
require(skill, "as the default route", "SKILL.md")
require(skill, "Fall back to the YouTube transcript panel only when", "SKILL.md")
require(skill, "Record the acquisition route in the proofreading log", "SKILL.md")
require(readme, "既定経路はWave", "README.md")
forbid(skill, "Fall back to the Wave transcript tool", "SKILL.md")

# Proper-noun replacement to a different entity needs audio confirmation.
require(skill, "different entity's name", "SKILL.md")
require(skill, "audio-confirmed", "SKILL.md")
require(readme, "別実体の名前", "README.md")

# The dictionary must keep its candidate-only warning.
require(dictionary, "candidate only", "references/proofreading-dictionary.md")

if errors:
    for error in errors:
        print(f"NG: {error}")
    sys.exit(1)

print("OK: youtube_to_md consistency check passed")
