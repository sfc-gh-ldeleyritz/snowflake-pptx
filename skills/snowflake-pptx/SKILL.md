---
name: snowflake-pptx
version: "1.0"
description: |
  Create pixel-perfect Snowflake-branded PowerPoint presentations using the January 2026 template. Use when: user wants formal, corporate-branded slides. Triggers: snowflake pptx, snowflake slides, snowflake deck, snowflake pitch deck, customer presentation, Snowflake template deck.
allowed-tools:
  - bash
  - read
  - write
  - edit
  - glob
  - grep
  - web_search
  - web_fetch
user-invocable: true
---
# Snowflake PPTX Generator

Create pixel-perfect Snowflake-branded presentations using the January 2026 template (22 slide types).

---

## Path Resolution (CRITICAL)

**Step 1: Discover the plugin root.** Try these methods in order until one succeeds:

**Method A** (preferred): Check the `CORTEX_PLUGIN_ROOT` environment variable:
```cmd
REM Windows
echo %CORTEX_PLUGIN_ROOT%
```
```bash
# macOS/Linux
echo $CORTEX_PLUGIN_ROOT
```
If the variable is set (not empty / not the literal `%CORTEX_PLUGIN_ROOT%`), that is `PLUGIN_ROOT`.

**Method B** (fallback): Glob for config.json:
```
glob "**/snowflake-pptx/config.json"
```
The parent directory of the matched file is `PLUGIN_ROOT`.

**Method C** (Windows fallback when glob returns nothing):
```cmd
dir C:\Users\%USERNAME%\.snowflake\cortex\remote-cache /b /s | findstr /i "snowflake-pptx\\config.json"
```
The parent directory of the matched path is `PLUGIN_ROOT`.

> **NEVER guess paths.** If all three methods fail, the plugin is not installed.
> On Windows, `glob` patterns with absolute paths sometimes return no results.
> Always fall through to Method C before giving up.

**Step 2: All paths are relative to `PLUGIN_ROOT`:**

| Resource       | Path                          |
| -------------- | ----------------------------- |
| Config         | `config.json`               |
| Phase docs     | `skills/common/phases/`     |
| Reference docs | `skills/common/references/` |
| Build scripts  | `scripts/`                  |
| Icons (267)         | `assets/icons/`             |
| Partner logos (117) | `assets/partner-logos/`     |

---

## Workflow Overview

The workflow has 4 phases. **Load phase docs just-in-time** to conserve context:

| Phase           | Doc to Load                                        | Purpose                              |
| --------------- | -------------------------------------------------- | ------------------------------------ |
| 1. Requirements | `skills/common/phases/phase1-requirements.md`    | Gather topic, audience, config       |
| 2. Research     | `skills/common/phases/phase2-research.md`        | Web search, Glean, source collection |
| 3. Generate     | `skills/common/phases/phase3-generate.md`        | Build YAML spec incrementally        |
| 4. Build & QA   | `skills/common/phases/phase4-build-and-qa.md`    | Compile PPTX, visual QA, deliver     |

**Progressive loading rule**: Read each phase doc ONLY when entering that phase. Do NOT read all docs upfront.

---

## Phase 1: Requirements

Read `{PLUGIN_ROOT}/skills/common/phases/phase1-requirements.md` now.

**Quick summary** (details in phase doc):

1. Read `config.json` - extract presenter name/title
2. Extract topic from user message
3. Apply defaults (medium deck, C-suite audience, safe harbor included)
4. If topic clear + config complete: proceed immediately
5. If unclear: ask ONE multi-part question, then proceed

**CHECKPOINT**: After requirements gathered, checkpoint is auto-saved.

---

## Phase 2: Research

Read `{PLUGIN_ROOT}/skills/common/phases/phase2-research.md` when starting research.

**Quick summary**:

1. Check if Glean MCP available - if yes, run 2 internal searches
2. Launch ONE research agent (max 5 web searches)
3. Track sources for speaker notes
4. Do NOT over-research - cap at 10 minutes

**CHECKPOINT**: After research complete, checkpoint is auto-saved.

---

## Phase 3: Generate YAML

Read `{PLUGIN_ROOT}/skills/common/phases/phase3-generate.md` when starting generation.

Also read these references (only now, not earlier):

- `{PLUGIN_ROOT}/skills/common/references/snowflake-template.md` - slide type definitions
- `{PLUGIN_ROOT}/skills/common/references/gotchas.md` - critical pitfalls

**Quick summary**:

1. Generate outline first (types + titles only)
2. Glob `assets/icons/*.png` and `assets/partner-logos/*.png` to enumerate available assets
3. Generate slides incrementally in batches of 3-5
4. Each batch triggers a checkpoint
5. Show final YAML to user for review before building

**CHECKPOINT**: After each batch and after full YAML complete.

---

## Phase 4: Build & QA

Read `{PLUGIN_ROOT}/skills/common/phases/phase4-build-and-qa.md` when ready to build.

**Quick summary**:

1. Run em-dash fix on YAML
2. Run `validate-spec --strict`
3. Build with wrapper script
4. Export slides to images
5. Launch QA subagent
6. Fix issues and re-run QA until PASS
7. Deliver final PPTX

**CHECKPOINT**: After build complete.

---

## Recovery Mode

If the user says "resume", "continue my deck", or "finish the presentation":

1. The `resume-detector` hook automatically loads the most recent checkpoint
2. Recovery context is injected with: completed phases, YAML content, next step
3. **Skip completed phases** - do NOT re-run requirements or research if already done
4. **Do NOT re-read reference docs** that were loaded before the checkpoint
5. Continue from the next incomplete step

If no checkpoint exists, start fresh or ask for an existing YAML spec path.

---

## Regeneration Mode

When user asks to **rebuild**, **fix**, or **update** an existing deck with a `.yaml` spec:

1. Read the existing YAML spec
2. Run em-dash fix
3. Ask if content changes needed - if yes, edit YAML; if no, proceed
4. Skip Phase 1 and Phase 2 entirely
5. Continue from Phase 4 (validate-spec --strict)

---

## Key Rules (Always Apply)

1. **Never use em dashes (—) or en dashes (–)** - replace with `:` or `-`
2. **Divider slides use ALL CAPS** for title and subtitle
3. **Always provide subtitle** on content slides
4. **Max 2 `content` slides per deck** - use column/quote/split types instead
5. **Vary slide types** - never 2+ consecutive of same type
6. **Speaker notes minimum 500 chars** on content slides

---

## Content Limits (Quick Reference)

| Field                     | Limit             | Target (80%) |
| ------------------------- | ----------------- | ------------ |
| title (content)           | 60                | 48           |
| title (split)             | 30                | 24           |
| subtitle                  | 80                | 64           |
| col_content (3-col icons) | 100               | 80           |
| col_content (4-col)       | 90                | 72           |
| bullets                   | 6 items, 120 each | 100 each     |
| quote_text                | 200               | 160          |
| notes                     | 4000              | 3200         |

---

## Related Skills

- **Creative layouts**: Use `$snowflake-pptx-creative` for non-template presentations

---
