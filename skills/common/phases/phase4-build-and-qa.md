# Phase 4: Build & QA

**Goal**: Compile the PPTX, run visual QA, fix issues, and deliver.

**MANDATORY**: Do NOT deliver without completing visual QA. This is the #1 cause of broken deliverables.

---

## Step 0: Em-Dash Scan (MUST RUN FIRST)

Before any validation or build, fix em/en-dashes in the YAML spec:

```bash
# macOS/Linux
python3 {PLUGIN_ROOT}/scripts/emdash-fix.py /absolute/path/to/spec.yaml
```

```cmd
REM Windows - use FULL paths to both script and spec
{PLUGIN_ROOT}\scripts\emdash-fix.cmd C:\absolute\path\to\spec.yaml
```

**Important**: 
- Always use absolute paths
- Never `cd` to a different directory first
- Script reports "No em/en-dashes found" or lists what was fixed

---

## Step 1: Validate Spec

Run validation with `--strict` flag:

```bash
# macOS/Linux
{PLUGIN_ROOT}/scripts/validate-spec.sh spec.yaml --strict
```

```cmd
REM Windows
{PLUGIN_ROOT}\scripts\validate-spec.cmd spec.yaml --strict
```

**Must return 0 errors.** Without `--strict`, field-length violations are only warnings.

### Fixing Validation Errors

If 3+ errors: **Rewrite the entire spec.yaml** using the `write` tool with all fixes applied.
Do NOT use individual `edit` calls - they are unreliable with repeated YAML patterns.

After ANY edit, re-run `validate-spec` to confirm fixes took effect.

---

## Step 2: Pre-Build Check

Verify the build binary exists:

```bash
ls {PLUGIN_ROOT}/scripts/dotnet/SnowflakePptx/bin/Release/net9.0/SnowflakePptx.dll
```

If missing, rebuild:
```bash
dotnet build {PLUGIN_ROOT}/scripts/dotnet/SnowflakePptx -c Release
```

---

## Step 3: Build PPTX

Use wrapper scripts (handles environment variables correctly):

```bash
# macOS/Linux
{PLUGIN_ROOT}/scripts/build.sh spec.yaml output.pptx
```

```cmd
REM Windows
{PLUGIN_ROOT}\scripts\build.cmd spec.yaml output.pptx
```

> **WARNING**: Do NOT use `set VAR=... && dotnet ...` on Windows - the `&&` corrupts environment variables.

**Save the spec YAML** alongside the PPTX (e.g., `output-spec.yaml`). Required for reproducibility.

---

## Step 4: Validate Built PPTX

```bash
# macOS/Linux
{PLUGIN_ROOT}/scripts/validate.sh output.pptx
```

```cmd
REM Windows
{PLUGIN_ROOT}\scripts\validate.cmd output.pptx
```

Must return 0 errors.

---

## Step 5: Export Slides to Images

Use the QA export wrapper:

```bash
# macOS/Linux
{PLUGIN_ROOT}/scripts/qa-export.sh output.pptx temp/qa
```

```cmd
REM Windows
{PLUGIN_ROOT}\scripts\qa-export.cmd output.pptx temp\qa
```

Verify images exist:
```
glob "temp/qa/slide-*.jpg"
```

Expected: `slide-01.jpg` through `slide-NN.jpg` (lowercase, zero-padded).

If no files found, re-run the export command.

---

## Step 6: Visual QA with Subagent

**Always use a subagent** - you've been staring at the code and will see what you expect.

### For decks with <10 slides
Launch one QA subagent covering all slides.

### For decks with 10+ slides
Launch multiple subagents in parallel:
- Agent 1: slides 1-6
- Agent 2: slides 7-12
- Agent 3: slides 13+ (remaining)

> **Fallback**: If `run_in_background` is not available (error: "Background agent execution is not enabled"), use `run_in_foreground: true` and run QA subagents sequentially instead. Do NOT retry `run_in_background` — switch to foreground immediately on first failure.

### QA Subagent Prompt Template

```
You are a visual QA inspector. Read each slide image and check for:

1. Text overflow or truncation
2. Misaligned elements
3. Placeholder text remaining (xxxx, lorem, ipsum)
4. Incorrect formatting (wrong font size, missing elements)
5. Visual inconsistencies with Snowflake brand

For each slide, report:
- Slide number and title
- Issues found (with specific details)
- Severity: Critical / Major / Minor

Read these images: [list slide image paths]
```

### Detecting Subagent Hallucination

Before acting on QA results, verify:
1. **Slide titles match** your YAML spec
2. **Slide numbers exist** (don't report slide 15 for a 12-slide deck)
3. **Findings are specific** (not vague "looks truncated")

If 30%+ findings fail these checks, discard the report and re-dispatch.

---

## Step 7: Fix Issues and Re-QA

If QA reports **Critical** or **Major** issues:

1. Edit the YAML spec to fix issues
2. Re-run em-dash scan (Step 0)
3. Re-run validate-spec (Step 1)
4. Re-build (Step 3)
5. Re-export images (Step 5)
6. Re-run QA (Step 6)

**Repeat until QA returns PASS** (no Critical/Major issues).

---

## Step 8: Deliver

Only deliver after QA passes.

If `config.json` specifies an `output_dir`, copy the PPTX to that directory:
- **Windows**: Use PowerShell — `cmd.exe` `copy` fails with quoted paths containing spaces:
  ```powershell
  powershell -Command "Copy-Item 'C:\path\to\output.pptx' 'C:\Users\name\Documents\Decks\deck-name.pptx'"
  ```
- **macOS/Linux**: `cp output.pptx ~/Documents/Decks/deck-name.pptx`

Provide:
- Path to the PPTX file (in the delivery directory)
- Path to the spec YAML (for future edits)

If `speaker_headshots` slide has <4 speakers, add this note:
> "Note: The speaker headshots slide has [N] placeholder stock photo(s) - delete unused slots before presenting."

---

## Checkpoint

After successful build, checkpoint saves:
- Completed phase: `build_complete`
- PPTX output path
- Build output summary

If interrupted during QA, recovery can skip rebuild and continue from QA.

---

## Quick Reference: Command Sequence

```bash
# 1. Em-dash fix
python3 {PLUGIN_ROOT}/scripts/emdash-fix.py spec.yaml

# 2. Validate spec
{PLUGIN_ROOT}/scripts/validate-spec.sh spec.yaml --strict

# 3. Build
{PLUGIN_ROOT}/scripts/build.sh spec.yaml output.pptx

# 4. Validate PPTX
{PLUGIN_ROOT}/scripts/validate.sh output.pptx

# 5. Export for QA
{PLUGIN_ROOT}/scripts/qa-export.sh output.pptx temp/qa

# 6. Launch QA subagent with slide images

# 7. Fix issues if any, repeat from step 1

# 8. Deliver
```
