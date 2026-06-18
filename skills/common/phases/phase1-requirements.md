# Phase 1: Requirements Gathering

**Goal**: Extract topic, audience, and presenter info. Apply defaults aggressively.

**RULE: NEVER ask more than one question before starting work.**

---

## Step 1: Read Config File

Read `{PLUGIN_ROOT}/config.json` as your **first action**.

If the file does not exist or is missing `presenter_name` or `presenter_title`, stop and display:

> "No config file found (or missing required fields). Please create `config.json`:"
> ```json
> {
>   "presenter_name": "Jane Doe",
>   "presenter_title": "Sr. Solutions Engineer",
>   "presenter_headshot": "~/Pictures/headshot.jpg",
>   "company": "Snowflake",
>   "output_dir": "~/Documents/Decks",
>   "deck_length": "medium",
>   "safe_harbor": true
> }
> ```

Do not continue until the user confirms the file exists.

---

## Step 2: Extract Requirements

From the user's message and config, extract:

| Parameter | Default | Source |
|-----------|---------|--------|
| Topic | Extract from user message | **Required** - ask if truly unclear |
| Audience | C-suite / executives | Config: `audience` |
| Deck length | Medium (10-15 slides) | Config: `deck_length` |
| Safe harbor | Included after title | Config: `safe_harbor` |
| Source material | Web research | User may provide URLs |
| Presenter | From config | Ask only if missing |
| Output path | CWD, auto-named | Config: `output_dir` |

---

## Step 3: Decision Flow

1. **If topic is clear AND config has presenter info**: 
   - Skip questions entirely
   - State plan in one sentence
   - Proceed to Phase 2
   - Example: "Creating a medium Snowflake vs. Databricks deck for executives, presented by Alex Ross. Starting research now."

2. **If topic is ambiguous OR config missing key info**:
   - Ask ONE multi-part `AskUserQuestion` combining all unknowns
   - Then proceed to Phase 2

3. **Never ask about**:
   - Output type (PPTX is implied)
   - Source material (default to web research)

---

## Config Field Reference

| Field | Required | Description |
|-------|----------|-------------|
| `presenter_name` | Yes | Full name |
| `presenter_title` | Yes | Job title |
| `presenter_headshot` | No | Path to headshot (supports `~`) |
| `company` | No | Company name for cover slide |
| `output_dir` | No | Output directory (supports `~`) |
| `deck_length` | No | `"short"`, `"medium"`, or `"long"` |
| `safe_harbor` | No | `true`/`false` |

---

## Path Expansion

Fields with file paths (`presenter_headshot`, `output_dir`) may use `~`:

| Platform | Home directory |
|----------|---------------|
| Windows | `%USERPROFILE%` (e.g., `C:\Users\alexf`) |
| macOS/Linux | `$HOME` (e.g., `/Users/alexf`) |

**Rules**:
1. Only expand leading `~`
2. Use forward slashes in YAML spec values
3. Verify expanded paths exist before proceeding

---

## Deck Length Guidelines

| Length | Slides | Structure |
|--------|--------|-----------|
| Short | 6-9 | title -> safe_harbor -> agenda -> 3-5 content -> thank_you |
| Medium | 10-15 | title -> safe_harbor -> agenda -> 2-3 sections (2-3 slides each) -> thank_you |
| Long | 20-30 | title -> safe_harbor -> agenda -> 4-5 sections with chapter dividers -> thank_you |

---

## Checkpoint

After completing Phase 1, the checkpoint hook automatically saves:
- Completed phase: `requirements`
- Config values extracted
- Topic and audience determined

If the session is interrupted, recovery will skip Phase 1.

---

## Next Phase

Proceed to **Phase 2: Research** by reading:
```
{PLUGIN_ROOT}/skills/common/phases/phase2-research.md
```
