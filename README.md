# Snowflake PPTX Generator

Claude Code skills for generating on-brand Snowflake `.pptx` presentations.

---

## Usage

There are two skills — pick the one that fits your use case.

| Skill                        | Command                      | What it does                                                                  |
| ---------------------------- | ---------------------------- | ----------------------------------------------------------------------------- |
| snowflake-pptx               | `$snowflake-pptx`          | Pixel-perfect slides cloned from the official Snowflake January 2026 template |
| snowflake-pptx-creative      | `$snowflake-pptx-creative` | Creative layouts generated programmatically with varied compositions          |

```
$snowflake-pptx customer pitch for Acme Corp
$snowflake-pptx-creative executive pitch on data sharing
```

---

### Pixel-perfect (`$snowflake-pptx`)

Slides cloned from the official Snowflake January 2026 template — exact brand colors, fonts, and layout. Best for customer pitches, partner decks, and any presentation that must match Snowflake brand standards exactly.

---

### Creative (`$snowflake-pptx-creative`)

Visually distinctive layouts with varied compositions, custom palettes, and creative slide structures. Best when you want a polished deck that stands out beyond the standard template.

---

### Controlling the output

These options work for both skills. Set them inline in your prompt or permanently in `config.json`.

**Slide count**

| `deck_length` value | Slides                  |
| --------------------- | ----------------------- |
| `"short"`           | 6–9 slides             |
| `"medium"`          | 10–15 slides (default) |
| `"long"`            | 20–30 slides           |

```
$snowflake-pptx short executive pitch for Acme Corp
$snowflake-pptx-creative long technical deep-dive on Snowflake Cortex
```

**Audience** — say it inline or answer when the skill asks:

- C-suite / executives
- Technical leadership (CTO, VP Eng)
- Data engineers / architects
- Business analysts / data team

```
$snowflake-pptx C-suite pitch on Snowflake for Acme Corp
```

**Style direction** *(creative only)* — say it inline, or the skill picks automatically:

| Style                    | Description                                  | Auto-selected for           |
| ------------------------ | -------------------------------------------- | --------------------------- |
| `"dark and premium"`   | Dark navy background, Snowflake blue accents | Executive / C-suite pitches |
| `"clean and minimal"`  | White background, navy text, blue accents    | Technical deep-dives        |
| `"bold and energetic"` | Snowflake blue background, navy accents      | Event talks / keynotes      |

```
$snowflake-pptx-creative bold and energetic 12-slide Summit talk on AI
$snowflake-pptx-creative dark and premium short executive pitch for Acme Corp
```

---

## Setup

### Prerequisites

| Dependency | Required for | Install |
| ---------- | ------------ | ------- |
| [Cortex Code](https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code) | Running skills | `brew install Snowflake-Labs/cortex/cortex` (macOS) |
| [.NET 9 SDK](https://dotnet.microsoft.com/download/dotnet/9.0) | `/snowflake-pptx` (pixel-perfect) | `brew install dotnet@9` or download from Microsoft |
| [Node.js 18+](https://nodejs.org/) | `/snowflake-pptx-creative` (creative) | `brew install node` or download from nodejs.org |

### Option 1 — GitHub URLs (recommended)

Add the plugins directly to `~/.snowflake/cortex/settings.json` — no clone required:

```json
{
  "plugins": ["https://github.com/Snowflake-Solutions/snowflake-pptx"]
}
```

Restart Cortex Code. Verify with:

```bash
cortex plugin list | grep pptx
```

Then configure your presenter details. Find the plugin's install location with:

```bash
cortex plugin info snowflake-pptx
```

Edit `config.json` in that directory:

```json
{
  "presenter_name": "Jane Doe",
  "presenter_title": "Sr. Solutions Engineer",
  "presenter_headshot": "~/Pictures/headshot.jpg",
  "company": "Snowflake",
  "output_dir": "~/Documents/Decks",
  "deck_length": "medium",
  "safe_harbor": true
}
```

`presenter_name` and `presenter_title` are required. All other fields are optional. See `skills/common/references/config-schema.md` for the full field reference.

---

### Option 2 — Local clone (for development)

1. **Clone the repo**

   ```bash
   git clone https://github.com/Snowflake-Solutions/snowflake-pptx.git
   cd snowflake-pptx
   ```

2. **Add to `settings.json` using the local path**

   ```json
   {
     "plugins": ["/path/to/snowflake-pptx"]
   }
   ```

3. **Install build dependencies**

   ```bash
   # Pixel-perfect builder (.NET)
   dotnet build scripts/dotnet/SnowflakePptx/SnowflakePptx.csproj -c Release

   # Creative builder (Node.js) -- dependencies install automatically on first run,
   # or install them now:
   cd scripts/node/SnowflakeCreativePptx && npm install && cd -
   ```

4. **Create your config file** in the repo root (same fields as Option 1 above).

5. **Restart Cortex Code**

   ```bash
   cortex plugin list | grep pptx
   ```

### Hooks

Quality-check hooks (em-dash detection, slide-type validation, post-build QA) are bundled in `hooks.json` and load automatically with the plugin. No extra setup is needed.
