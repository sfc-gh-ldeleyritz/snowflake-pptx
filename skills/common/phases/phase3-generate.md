# Phase 3: Generate YAML Spec

**Goal**: Build the YAML presentation spec incrementally to enable checkpoints and avoid context exhaustion.

**CRITICAL**: Generate in batches. Write to disk frequently. Each write triggers a checkpoint.

---

## Before You Start

Read these reference docs now (not earlier):
- `{PLUGIN_ROOT}/skills/common/references/snowflake-template.md` - slide type definitions
- `{PLUGIN_ROOT}/skills/common/references/gotchas.md` - critical pitfalls

Also enumerate available assets. Run both globs:
```
glob pattern="assets/icons/*.png" path="{PLUGIN_ROOT}"
glob pattern="assets/partner-logos/*.png" path="{PLUGIN_ROOT}"
```
If the deck involves a specific customer, SI partner, or technology vendor, check whether a logo is available in `partner-logos/` before selecting a generic icon.

---

## Step 1: Generate Outline First

Before writing any content, create a slide outline with types and titles only:

```yaml
# OUTLINE (types + titles only)
slides:
  - type: title_headshot
    title: "[Topic Title]"
  - type: safe_harbor
  - type: agenda
  - type: section
    title: "[Section 1]"
  - type: three_column_icons
    title: "[Key Capabilities]"
  - type: four_column_numbers
    title: "[Impact Metrics]"
  # ... continue for all slides
  - type: thank_you
```

**Write the outline to a file** (e.g., `{topic}-outline.yaml`) before proceeding.

This triggers a `yaml_partial` checkpoint.

---

## Step 2: Generate in Batches

Generate content in batches of 3-5 slides:

### Batch 1: Opening (slides 1-3)
- `title_headshot` - with presenter info from config
- `safe_harbor` - no fields needed
- `agenda` - list of sections

**Write batch 1 to spec file. Checkpoint saved.**

### Batch 2: Section 1 content (slides 4-7)
- Section divider (`section` or `chapter_particle`)
- 2-3 content slides for this section

**Write batch 2. Checkpoint saved.**

### Batch 3+: Remaining sections
Continue in batches of 3-5 slides until complete.

### Final Batch: Closing
- `thank_you` slide

**Write final batch. Full YAML checkpoint saved.**

---

## Fixed Slide Structure (Mandatory)

Every deck MUST have this structure:

| Position | Slide Type | Notes |
|----------|------------|-------|
| 1 | `title_headshot` | Always first. Use `title_customer_logo` only if customer logo provided. |
| 2 | `safe_harbor` | Always second. No fields required. |
| 3 | `agenda` | Always third. Max 6 items. |
| ... | Variable content | Mix types for visual variety |
| Last | `thank_you` | Always last. |

---

## Visual Variety Rules

The validator enforces these rules:

| Rule | Requirement |
|------|-------------|
| Max content slides | 2 per deck (use column/quote/split instead) |
| Consecutive same type | Never 2+ in a row |
| Category coverage | Short: 3 categories, Medium: 4, Long: 5 |

**Five slide categories**:
1. **bullet**: `content`
2. **column**: `two_column_titled`, `three_column_titled`, `three_column_icons`, `four_column_numbers`, `four_column_icons`
3. **quote**: `quote`, `quote_photo`, `quote_simple`
4. **table**: `table_styled`, `table_striped`
5. **visual**: `split`

---

## Slide Type Selection

| Purpose | Recommended Type |
|---------|------------------|
| Stats/KPIs | `four_column_numbers` |
| Feature pillars | `three_column_icons` (preferred) |
| Comparisons | `two_column_titled` |
| Key quotes | `quote_simple` |
| Screenshots/demos | `split` |
| Section breaks | Alternate `section` and `chapter_particle` |

**Preference order for columns**: `three_column_icons` > `three_column_titled` > `two_column_titled`

---

## Speaker Notes Requirements

Every content slide MUST have speaker notes with:
- **Minimum 500 characters** (target 1500-2500)
- Talking points and delivery guidance
- Source URLs for claims
- Transition cues
- `References:` block at the end

```yaml
notes: |
  [Talking points here - 1500-2500 chars]
  
  References:
  - [Description]: https://example.com/source
  - [Description]: docs.snowflake.com
```

---

## Character Limits (Target 80%)

| Field | Limit | Target |
|-------|-------|--------|
| title (content) | 60 | 48 |
| title (split) | 30 | 24 |
| subtitle | 80 | 64 |
| col_content (3-col icons) | 100 | 80 |
| col_content (4-col) | 90 | 72 |
| col_title | 25 | 20 |
| bullets | 120 each | 100 each |
| quote_text | 200 | 160 |
| agenda items | 40 each, max 6 | 32 each |

**Write to Target, not Limit.** Going over wastes a validation round-trip.

---

## Content Quality Rules

1. **No em dashes (—) or en dashes (–)** - replace with `:` or `-`
2. **Divider slides use ALL CAPS** for title and subtitle
3. **Always provide subtitle** on content slides
4. **Column fields in order**: col1, col2, col3 (left to right)

---

## Write Tool Usage

When writing the YAML spec:
- `content` parameter MUST be a plain YAML string
- Do NOT pass JSON arrays or content blocks
- Pass raw YAML text directly

```python
# CORRECT
write(file_path="spec.yaml", content="slides:\n  - type: title_headshot\n    ...")

# WRONG - will fail
write(file_path="spec.yaml", content=[{"text": "slides:...", "type": "text"}])
```

---

## Step 3: Show for Review

After generating the complete YAML spec, **pause and show it to the user**:

> "Here's the YAML spec for your deck. Review and let me know if you want any changes before I build."

Proceed to build only after user approves (or says to skip review).

---

## Checkpoint Summary

| Checkpoint | Triggered After |
|------------|-----------------|
| `yaml_partial` | Outline written, or batch 1-2 written |
| `yaml_complete` | Full spec written (3+ slides) |

If interrupted during generation, recovery loads the partial YAML and continues from the next batch.

---

## Next Phase

After user approves the YAML spec, proceed to **Phase 4: Build & QA** by reading:
```
{PLUGIN_ROOT}/skills/common/phases/phase4-build-and-qa.md
```
