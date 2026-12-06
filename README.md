# Ai-Coach-Mico
AI-powered captioning and tagging coach for mature media — built with privacy, moderation, and expressive freedom at its core.

## Memory bank (mood + journal)
- `AssistantState.update_engagement_profile(mood, style, flow, instructions)` lets you tell the AI how to match your energy.
- `AssistantState.log_moment(note, mood?, tags?, share=True/False)` records moments into a journal, with `share=True` marking entries safe to surface in chat.
- `AssistantState.recall_journal(limit, shared_only=True/False)` retrieves recent journal context for responses.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

## Project layout

- `src/content_filter.py`: `check_safe(text)`. Blocks only the terms in its blacklist (override with `private_adult_mode.blacklist` in `nsfw_config.yaml`, or set it to `[]` to turn it off). An external moderation endpoint is optional, and placeholder `example` hosts are skipped.
- `src/persona_manager.py`: `PersonaManager("sensual")` loads `personas/<name>.yaml` and applies its consent and `disallowed_content` rules.
- `content_filter.py`, `src_content_filter.py`, `src_persona_manager.py`: thin shims so older imports keep working.
- `src/voice_media.py` + `frank_media_dry_test.py`: Frank media attachments, 5-minute clip validation and voice replies. Files the dry test writes under `data/media/` are git-ignored.
- `mico_fantasy5_picker.py`: Mico's just-for-fun Fantasy 5 ticket picker (`python mico_fantasy5_picker.py --format-playslip`), or `give_fantasy5_of_the_day(count, budget_level)` from code.

CI runs a compile check, the import smoke test and pytest on every push and PR.
