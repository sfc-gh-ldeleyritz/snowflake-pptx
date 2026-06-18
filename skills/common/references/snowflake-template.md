# Snowflake Template Presentation Guide

Build pixel-perfect Snowflake-branded PowerPoint presentations using the January 2026 template.

---

## Architecture

```
YAML Spec → SnowflakePptx (.NET CLI) → PPTX Output
                       ↑
               Template PPTX (23 slides)
               + Asset Catalog (SVG/JPG)
```

Every slide is cloned from the official template: backgrounds, gradients, grouped shapes, and brand elements are perfectly preserved.

---

## Two-Stage Workflow

### Stage 1: Generate YAML Spec

Extract content from source material and generate a YAML presentation spec for user review.

```yaml
slides:
  - type: title_customer_logo
    customer_logo: "acme_logo.png"
    title_line1: "ACME CORP"
    title_line2: "DATA TRANSFORMATION"
    subtitle: "Breaking Down Data Silos"
    notes: "Welcome John, Sarah. Today we'll walk through..."

  - type: safe_harbor

  - type: agenda
    items:
      - "Current Challenges"
      - "Snowflake Solution"
      - "Expected Outcomes"
      - "Next Steps"
    notes: "Quick overview - 4 sections, ~20 minutes total."

  - type: content
    title: "Current State: Data Silos"
    bullets:
      - "5 legacy systems with disconnected data"
      - "10M+ daily transactions need real-time processing"
      - "Manual reporting taking days instead of minutes"
    notes: "Source: Feb 15 meeting with John (CTO)."

  - type: four_column_numbers
    title: "Business Impact"
    col1_number: "5"
    col1_content: "Siloed legacy systems"
    col2_number: "10M+"
    col2_content: "Daily transactions"
    col3_number: "$2M"
    col3_content: "Current annual cost"
    col4_number: "40%"
    col4_content: "Target cost reduction"
    notes: "The $2M figure and 40% target came from John."

  - type: three_column_icons
    title: "Snowflake Solution"
    col1_icon: "data-engineering.png"
    col1_title: "Unified Data"
    col1_content: "Single source of truth across all systems"
    col2_icon: "analytics.png"
    col2_title: "Real-Time Analytics"
    col2_content: "Instant insights on 10M+ transactions"
    col3_icon: "secure-data.png"
    col3_title: "Enterprise Security"
    col3_content: "SOC2 & HIPAA compliant"

  - type: thank_you
```

### Stage 2: Build PPTX

After user reviews and approves the YAML spec, validate first then build:

### Before Finalizing Each Slide

For every `col_content` field, count the characters. If your text is:
- **Under the minimum** → expand with specific detail (add qualifiers, metrics, or context)
- **Over the maximum** → trim to the essentials
- **Within range** → proceed

```bash
# Validate spec (catches overflow issues before building)
dotnet scripts/dotnet/SnowflakePptx/bin/Release/net9.0/SnowflakePptx.dll \
  validate-spec spec.yaml

# Build (bash/zsh) -- or use wrapper script: scripts/build.sh spec.yaml output.pptx
SNOWFLAKE_TEMPLATE_PATH="assets/templates/SNOWFLAKE TEMPLATE JANUARY 2026.pptx" \
  dotnet scripts/dotnet/SnowflakePptx/bin/Release/net9.0/SnowflakePptx.dll \
  build --spec spec.yaml --out output.pptx
```

**Windows cmd.exe** (set env var on its own line — do NOT use `&&` chaining):

```cmd
REM Validate spec
dotnet scripts\dotnet\SnowflakePptx\bin\Release\net9.0\SnowflakePptx.dll validate-spec spec.yaml

REM Build -- or use wrapper: scripts\build.cmd spec.yaml output.pptx
set SNOWFLAKE_TEMPLATE_PATH=assets\templates\SNOWFLAKE TEMPLATE JANUARY 2026.pptx
dotnet scripts\dotnet\SnowflakePptx\bin\Release\net9.0\SnowflakePptx.dll build --spec spec.yaml --out output.pptx
```

Validate the output:

```bash
dotnet scripts/dotnet/SnowflakePptx/bin/Release/net9.0/SnowflakePptx.dll \
  validate output.pptx
```

---

## Slide Types Reference

### Title Slides

| Type | Description | Key Fields |
|------|-------------|------------|
| `title` | Standard title (dual-color) | `title_line1`, `title_line2`, `subtitle`, `date` |
| `title_headshot` | Title with presenter headshot | `title_line1`, `title_line2`, `subtitle`, `date`, `name`, `speaker_title`, `company`, `photo` |
| `title_wave` | Title with wave background | `title`, `subtitle`, `attribution` |
| `title_customer_logo` | Title with customer logo | `title_line1`, `title_line2`, `subtitle`, `customer_logo` |

### Section Dividers

All divider slide types (`section`, `section_dots`, `chapter_particle`) **auto-uppercase titles and subtitles** at render time. Write them in ALL CAPS in the spec for clarity, or the builder will uppercase them automatically.

| Type | Description | Key Fields |
|------|-------------|------------|
| `section` | Plain section divider | `title`, `subtitle` |
| `chapter_particle` | Chapter break with particle/wave pattern | `title`, `subtitle` |

> **Design intent**: Divider slides are visual pauses. Titles max 40 chars (~5 words, ALL CAPS). Subtitles max 60 chars (~8 words) — short phrases, not sentences.

### Content Slides

| Type | Description | Key Fields |
|------|-------------|------------|
| `content` | Standard bullet content | `title`, `bullets` (list) |

> **Max 2 per deck.** Use column, quote, split, and table types for visual variety. The validator enforces this limit.

### Multi-Column

**Prefer 3- and 4-column layouts** over 2-column for visual variety. Use `three_column_icons` when you want icons alongside text (SVG icons are auto-injected from the asset catalog preserving aspect ratio). Use `three_column_titled` for text-only columns without icons.

| Type | Description | Key Fields |
|------|-------------|------------|
| `two_column_titled` | Two columns with headers | `title`, `col1_title`, `col1_content`, `col2_title`, `col2_content` |
| `three_column_titled` | Three columns with headers | `title`, `col1_title`, `col1_content`, `col2_title`, `col2_content`, `col3_title`, `col3_content` |
| `three_column_icons` | Columns with icons (preferred for visual impact) | `title`, `col1_icon`, `col1_title`, `col1_content`, `col2_icon`, `col2_title`, `col2_content`, `col3_icon`, `col3_title`, `col3_content` |
| `four_column_numbers` | Big numbers with descriptions | `title`, `col1_number`, `col1_content`, ..., `col4_number`, `col4_content` |
| `four_column_icons` | Four columns with icons | `title`, `col1_icon`, `col1_title`, `col1_content`, ..., `col4_icon`, `col4_title`, `col4_content` |

#### Column Content Guidelines

Column text boxes are narrow — overflow is a common failure mode. Follow these rules:

**`three_column_icons`** (~25 chars/line, max 4 lines):
- `col*_title`: max 25 chars
- `col*_content`: **70-100 chars** (2-3 complete sentences, enforced range: 50-100)
- BAD: `"ML/AI pipelines with deep Spark expertise."` (43 chars — too sparse)
- GOOD: `"Industry-leading ML/AI pipeline orchestration with deep Apache Spark integration and built-in MLflow experiment tracking."` (96 chars)

**`three_column_titled`** (~28 chars/line, max 5 lines):
- `col*_title`: max 25 chars
- `col*_content`: **70-120 chars** (2-3 sentences, enforced range: 50-120)

**`four_column_numbers`** (~23 chars/line at 16pt, max 3 lines):
- `col*_number`: max 7 chars
- `col*_content`: **30-90 chars** (1-3 sentences, target ~40-55 chars for best visual fill at 16pt)
- Font scales dynamically: 16pt (<=55 chars), 15pt (56-69), 14pt (70-90)
- BAD: `"Cloud DW market share"` (21 chars — too sparse)
- GOOD: `"Cloud data warehouse market share, leading all competitors in enterprise adoption"` (80 chars)

**`four_column_icons`** (~18 chars/line, max 4 lines):
- `col*_title`: max 20 chars
- `col*_content`: **50-80 chars** (1-2 sentences, enforced range: 40-80)
- BAD: `"Multi-cloud SQL analytics with governed sharing."` (49 chars — too sparse)
- GOOD: `"Multi-cloud SQL analytics engine with cross-cloud governed data sharing and zero-copy clones."` (73 chars)

**General column rules:**
- Write `col*_content` as **prose sentences**, not lists of items
- Never use line breaks or multi-item lists in column content
- The `col*_number` / icon is the visual anchor; the description provides context

### Special

| Type | Description | Key Fields |
|------|-------------|------------|
| `split` | Half image, half content | `title`, `subtitle`, `content_title`, `content`, `image` — **IMPORTANT: `image` MUST be a JPG file from `/assets/jpg` (not SVG)**. Do NOT use `bullets`; use `content_title` (short header) + `content` (prose paragraph) instead. **`title` is half-width (30 chars max) — keep it short; move detail into `content_title`** |
| `quote` | Quote with attribution | `quote`, `author`, `role`, `company` |
| `quote_photo` | Quote with headshot | `quote`, `author`, `role`, `photo` |
| `quote_simple` | Minimal quote | `quote`, `attribution` |
| `agenda` | Numbered agenda | `title`, `items` (list of strings or single-key dicts — see below) |
| `table_styled` | Styled table with row headers | `title`, `subtitle`, `table` (`headers`, `rows`) — max 5 data rows recommended |
| `table_striped` | Striped table with header rows | `title`, `subtitle`, `table` (`headers`, `rows`) — max 5 data rows recommended |
| `speaker_headshots` | Up to 4 presenter headshots | `title` (optional), `speakers` (list: `name`, `speaker_title`, `company`, `photo`) — unfilled slots are removed automatically |
| `safe_harbor` | Legal safe harbor text | (no fields — uses template text) |
| `thank_you` | Thank you / closing | (optional: `title`, `title_line2`) |

#### Agenda Item Formats

```yaml
# Preferred format (single-key dict):
items:
  - "Current Challenges":
      subitems:
        - "Data silos across 5 systems"
  - "Next Steps"

# Also accepted (explicit title key):
items:
  - title: "Current Challenges"
    subitems:
      - "Data silos across 5 systems"
```

---

## Content Limits

These are enforced by the schema validator. Exceeding them triggers warnings or auto-truncation.

| Field | Limit | Notes |
|-------|-------|-------|
| `title` | 45-50 chars | 45 for `content`, 50 for column slides, 40 for dividers, 30 for `split`, 80 for tables |
| `subtitle` | 50-80 chars | 50 for `title_headshot`, 60 for `section`/`chapter_particle`, 80 for other slides |
| `bullets` | 6 items max, 120 chars each | Content slides (5+ bullets or >120 chars triggers font scaling; keep under 100 chars for best readability) |
| `col*_title` | 20-25 chars | Column headers |
| `col*_content` (3-col) | 50-120 chars | Three-column body text (min 50 enforced) |
| `col*_content` (4-col numbers) | 30-90 chars | Four-column-numbers body text (min 30 enforced) |
| `col*_content` (4-col icons) | 40-80 chars | Four-column-icons body text (min 40 enforced) |
| `col*_number` | 7 chars | Big number display |
| `quote` | 200 chars | Quote slides |
| `attribution` (quote_simple) | 40 chars | Single line only — bottom-positioned, limited space |
| `notes` | 4000 chars | Speaker notes |
| `table.rows` | 5 rows max | Denser tables are hard to read |
| Total slides | 50 max | Sanity limit |

---

## Text Fitting (Three-Layer Defense)

1. **Schema limits**: hard character caps prevent obviously too-long text
2. **Pre-emptive font sizing**: threshold tables calculate optimal font sizes based on character count
3. **normAutofit fallback**: PowerPoint's built-in auto-shrink (75% floor) catches edge cases

This ensures text never overflows its container while maintaining visual consistency.

---

## Speaker Notes

Every slide should have speaker notes. Good notes include:
- **Context**: Where did this data come from? Who said this?
- **Talking points**: What should the presenter emphasize?
- **Transitions**: How does this slide connect to the next?
- **References**: Where did this information come from? include hyperlinks where relevant
- **Audience cues**: Questions to ask, pauses to take

---

## Assets

Icons and graphics are bundled in `assets/`:

```
assets/
├── icons/          # 267 PNG icons (kebab-case names)
├── partner-logos/  # 117 partner and vendor logos (kebab-case names)
├── jpg/            # 34 JPG photos (photo_*, background_*)
└── png/            # 1 PNG (arrow.png)
```

Reference icons by filename in slide specs (e.g., `col1_icon: "data-engineering.png"`). Partner logos are referenced by filename in any image field (e.g., `customer_logo: "dbt.png"`, `image: "salesforce.png"`). All assets use kebab-case naming. One special file `graphic_snowflake_logo_blue.png` is the Snowflake wordmark logo.

---

### Icon Categories

Icons are organized into the following functional categories. Use the exact filename (with `.png` extension) in `col*_icon` fields.

**Snowflake Products**
`snowflake-cortex.png`, `snowflake-intelligence.png`, `snowflake-ml.png`, `snowflake-horizon.png`, `snowflake-copilot.png`, `snowpark-containers.png`, `dynamic-tables.png`, `hybrid-tables.png`, `iceberg-tables.png`, `external-tables.png`, `streamlit-in-snowflake.png`, `document-ai.png`, `llm.png`, `models.png`, `notebook.png`, `snowconvert-ai.png`, `native-app.png`, `snowflake-trail.png`, `snowpark.png`

**Data and Architecture**
`data-lake.png`, `unstructured-data.png`, `structured-data.png`, `semi-structured-data.png`, `metadata.png`, `data-engineering.png`, `sql.png`, `json.png`, `xml.png`, `xls.png`, `csv.png`, `pipe.png`, `stream.png`, `data-warehouse.png`, `database.png`, `schema.png`

**Analytics and AI**
`analytics.png`, `analytics-2.png`, `machine-learning.png`, `ai.png`, `ai-2.png`, `geospatialanalytics.png`, `embeddedanalytics.png`, `interactive-analytics.png`, `dataanalytics.png`

**Cloud and Infrastructure**
`cloud.png`, `microsoftazure-blob.png`, `aws-s3bucket.png`, `gcs.png`, `server.png`, `servers.png`, `storage.png`, `storage-compute.png`, `gen2-warehouse.png`, `spark-connect.png`, `virtualwarehouse.png`

**Security and Governance**
`secure-data.png`, `security.png`, `securitygovernance.png`, `key.png`, `policy.png`, `trusted.png`, `integrity.png`, `role.png`, `databaserole.png`

**Business and Outcomes**
`marketplace.png`, `scale.png`, `profit.png`, `target.png`, `results.png`, `case-study.png`, `webinar.png`, `cost-savings.png`, `investments.png`, `pricing.png`

**Industry Verticals**
`banking.png`, `gaming.png`, `cybersecurity.png`, `digital-health.png`, `lifescience.png`, `pharma.png`, `insurance.png`, `ecommerce.png`, `telecom.png`, `mining.png`, `sports.png`, `media-platforms.png`, `state-local.png`, `higher-education.png`, `federal.png`, `fin-tech.png`, `cpg.png`

**Collaboration and Sharing**
`collaboration.png`, `sharingcollaboration.png`, `data-providers.png`, `private-dataexchange.png`, `public-dataexchange.png`, `external-customers-and-partners.png`

**Developer and Engineering**
`code.png`, `dev.png`, `javascript.png`, `function.png`, `web-app.png`, `chat-apis.png`, `application.png`, `software-engineers.png`, `sql-analysts.png`, `machine-learning-engineers.png`

> Full list of 267 icons: `glob "assets/icons/*.png" path="{PLUGIN_ROOT}"`

---

### Partner Logos

117 partner and vendor logos are available in `assets/partner-logos/`. Reference by filename in any image field.

**When to use:**
- `title_customer_logo` slide: `customer_logo: "salesforce.png"` when presenting to or about that company
- `split` slide: `image: "dbt.png"` to anchor a slide about a specific integration or partner
- Do **not** use partner logos in `col*_icon` fields — those expect the Snowflake icon set

**Resolver note:** passing just the stem (e.g., `customer_logo: "dbt"`) also works via keyword fallback.

**Cloud hyperscalers:** `aws.png`, `google-cloud.png`, `microsoft.png`, `nvidia.png`, `meta.png`
**Data integration and ETL:** `fivetran.png`, `airbyte.png`, `informatica.png`, `matillion.png`, `dbt.png`
**Analytics and BI:** `tableau.png`, `microsoft-powerbi.png`, `qlik.png`, `sigma.png`, `domo.png`, `google-looker.png`, `thoughtspot.png`, `hex.png`
**Data catalog and observability:** `collibra.png`, `atlan.png`, `monte-carlo.png`, `observe.png`, `alation.png`
**AI and data science:** `dataiku.png`, `alteryx.png`, `anthropic.png`
**SaaS applications:** `salesforce.png`, `workday.png`, `braze.png`, `hubspot.png`, `gong.png`, `segment.png`
**Global SI partners:** `deloitte.png`, `accenture.png`, `capgemini.png`, `ey.png`, `kpmg.png`, `cognizant.png`, `infosys.png`, `tcs.png`, `wipro.png`, `ibm.png`, `slalom.png`, `hakkoda.png`, `ltimindtree.png`, `ntt-data.png`, `hcl.png`
**Snowflake-native partners:** `phdata.png`, `infostrux.png`, `aimpoint-digital.png`, `dataops-live.png`, `tredence.png`, `tiger-analytics.png`

> Full list: `glob "assets/partner-logos/*.png" path="{PLUGIN_ROOT}"`

---

## Template Info

- **File**: SNOWFLAKE TEMPLATE JANUARY 2026.pptx
- **Slides**: 23
- **Dimensions**: 13.333" × 7.5" (widescreen 16:9)
- **Brand color**: #29B5E8 (Snowflake Blue)
- **Font**: Arial (heading and body)
