# Gotchas

Operational knowledge from past sessions. Read before starting any deck generation.

## Pixel-Perfect Gotchas

1. **Use wrapper scripts, NOT raw `dotnet` commands.** Environment variable propagation fails in cmd.exe with `&&` chaining. Always use `scripts\build.cmd` (Windows) or `scripts/build.sh` (macOS/Linux).

2. **QA subagents MUST read image files directly.** Do not trust subagent findings that don't reference specific visual observations. If a subagent says "looks good" without mentioning concrete details from the image, it likely didn't load the image.

3. **NEVER edit spec.yaml with parallel `edit` calls.** Parallel edits to the same YAML file will corrupt it. If you need to fix 3+ fields, use the `write` tool to rewrite the entire file with all fixes pre-applied. This is the single most common cause of file corruption.

4. **`quote_simple` attribution wraps if longer than ~30 chars.** Keep attributions short (validator allows 40, but visual wrap starts earlier).

5. **`split` slide `title` is half-width: max 30 chars.** Move detail into `content_title`.

6. **Table slides: 5 rows max.** 5 columns causes tight spacing; prefer 3-4 columns.

7. **`export-slides.ps1` output filenames** are `slide-01.jpg` through `slide-NN.jpg` (lowercase, zero-padded, `.jpg` extension). Always glob with `glob "temp/qa/slide-*.jpg"`. The old `Slide1.JPG` / `Slide*.JPG` patterns are stale and will return no results.

8. **`dotnet` not found in WSL/bash.** The .NET SDK is installed on Windows, not in WSL. Use the full Windows path: `"/mnt/c/Program Files/dotnet/dotnet.exe"`. The wrapper scripts handle this automatically — always prefer wrapper scripts over direct `dotnet` invocation.

9. **Divider slide capitalization**: Both `section` and `chapter_particle` auto-uppercase titles and subtitles. If they don't match visually, check ContentInjector.cs for the uppercase transform list.

10. **Agenda items use single-key dict format.** Each agenda item with subitems must be `"Title": {subitems: [...]}` (one key = title text). The format `{title: "...", subitems: [...]}` (two keys) is accepted as a fallback but is error-prone and generates a validator warning.

11. **`four_column_numbers` font sizing is dynamic.** Content descriptions use a sliding scale (16pt -> 14pt) based on text length. Validator allows up to 90 chars (23 chars/line x 3 lines). Target ~40-55 chars for best visual fill at 16pt. Number values use `NumberSizing.NumberThresholds`. Do NOT flatten the font table to a single size — it removes graceful degradation for longer text. If the user wants bigger fonts, reduce the text length instead.

12. **Title slide subtitle overlaps headshot** when subtitle exceeds ~50 chars. If the presenter has a headshot (`title_headshot`), keep the subtitle under 50 characters. The validator enforces this limit.

13. **Divider subtitles should be short phrases, not sentences.** `section` and `chapter_particle` subtitles are limited to 60 chars. Use 6-8 words max — these slides are visual breaks, not content carriers.

14. **Content slide titles wrap at ~40-45 chars** causing subtitle overlap. The validator limits content titles to 45 chars and warns when text would wrap to 2+ lines at the title font size (~30 chars/line).

15. **macOS first-run: scripts may lack execute permission.** Run `chmod +x scripts/*.sh` if you get "Permission denied". The `build-and-validate.sh` script self-heals this on subsequent runs.

16. **Em-dashes survive across sessions.** The `yaml-emdash-check.py` PostToolUse hook blocks new em-dashes from being written in the current session, but YAML files created in a previous session may already contain them. Always run Step 0 (em-dash scan) from Phase 3 — especially when regenerating an existing deck. The `yaml-emdash-prebuild.py` PreToolUse hook provides a backstop at the tool-call layer, but Step 0 should still run explicitly.

17. **`del "quoted path"`, `mkdir "quoted path"`, and `cd "path" &&` fail in cmd.exe.** Use `del /q path` (no quotes), `mkdir path` (no quotes), and `cd /d path && command` (no quotes, `/d` to switch drive). Never wrap paths in double-quotes for `del`, `mkdir`, or `cd /d` on Windows — cmd.exe rejects them with "filename syntax incorrect". For `mkdir`, use `if not exist temp\qa mkdir temp\qa` (no quotes around the path).

18. **Config file is `config.json`, not `config.json`.** The plugin ships with `config.json` as the canonical name. The preflight hook checks both names (with fallback), but all documentation and SKILL.md files reference `config.json`. If you see "file not found" for the config, glob for `**/snowflake-pptx/config.json` to locate it.

19. **Always discover `PLUGIN_ROOT` before referencing any plugin file.** The plugin may be installed at any path. Use the multi-strategy discovery from SKILL.md: (A) check `CORTEX_PLUGIN_ROOT` env var, (B) glob for `**/snowflake-pptx/config.json`, (C) Windows fallback with `dir /b /s`. Never hardcode absolute paths or use `../` relative paths from the skill directory — the directory layout between the skill and the plugin root varies by installation.

20. **Use `qa-export.cmd` / `qa-export.sh` for slide image export.** These wrappers handle directory creation, path quoting, and platform differences automatically. They live in `{PLUGIN_ROOT}/scripts/`. Fall back to `export-slides.ps1` directly only if the wrappers are missing. Never use `mkdir temp\qa 2>/dev/null` — that mixes bash redirection syntax (`2>/dev/null`) with Windows cmd.exe (`mkdir temp\qa`), causing errors on both platforms.

21. **`emdash-fix.cmd` requires an absolute path to both the script and the spec file.** Always call it as `{PLUGIN_ROOT}\scripts\emdash-fix.cmd C:\absolute\path\to\spec.yaml`. Never rely on `cd /d` to a parent project directory — that directory does not contain a `scripts\` subfolder and the script will not be found. If the spec file path is relative, the script will also fail to find it.

22. **`validate-spec --strict` exits 0 when there are only warnings (no hard errors).** Check the JSON `warnings[]` array — warnings must still be fixed before building. `clean: true` in the JSON means zero issues. `valid: false` with `clean: false` in strict mode means warnings exist but the spec is buildable. Exit code 1 means hard errors that block the build.

23. **PowerPoint COM `Quit()` HRESULT `0x80048240` is suppressed in `export-slides.ps1`.** This exception can fire on some machines even after all slides are successfully written. The `finally` block now wraps `$ppt.Quit()` in a try-catch so the script exits 0. If slide images exist in the output directory, export succeeded regardless of any warning in the script output.

24. **Context exhaustion causes timeouts during YAML generation.** If you load all reference docs upfront (snowflake-template.md, gotchas.md, qa-workflow.md, etc.) plus extensive research results, you may run out of context budget before writing the YAML spec. **Load phase docs just-in-time**: read phase1-requirements.md in Phase 1, phase2-research.md in Phase 2, and snowflake-template.md + gotchas.md only when starting YAML generation in Phase 3.

25. **Research can consume excessive context.** Cap research to: max 5 web searches, max 2 Glean queries, and max 10 minutes total. If the research agent stalls, cancel it and proceed with training knowledge. Add "(unverified: update before presenting)" to uncertain facts in speaker notes. Do NOT block indefinitely on research.

26. **Checkpoints enable recovery from timeouts.** The `checkpoint.py` hook automatically saves state after: requirements gathered, research complete, partial YAML written, full YAML written, and build complete. If a session times out, say "continue my deck" or "resume" to trigger the `resume-detector.py` hook, which loads the most recent checkpoint and injects recovery context. Skip already-completed phases.

27. **Generate YAML incrementally, not all at once.** Write the spec in batches: (1) outline with types/titles only, (2) opening slides 1-3, (3) content slides in groups of 3-5, (4) closing slide. Each write triggers a checkpoint. If timeout occurs mid-generation, recovery loads the partial YAML and continues from the next batch.

28. **Do NOT re-read reference docs after recovery.** When resuming from a checkpoint, the agent should NOT re-read snowflake-template.md, gotchas.md, or other reference docs that were already loaded before the timeout. The checkpoint contains enough context to continue. Re-reading wastes context budget and risks another timeout.

29. **`copy "source" "dest"` fails in cmd.exe with "filename syntax incorrect".** The Windows `copy` command rejects quoted paths that contain spaces or long directory names. Use PowerShell instead: `powershell -Command "Copy-Item 'source' 'destination'"`. This applies to all file copy operations including deck delivery. Never use `cmd /c copy` as a workaround — it has the same quoting issue.

30. **`glob` with absolute Windows paths may return no results.** The `glob` tool sometimes fails to match files when patterns include absolute Windows paths (e.g., `glob "C:\Users\...\**\*"`). If a glob returns no files for a path you know exists, fall back to `dir <path> /b /s` on Windows or `find <path>` on macOS/Linux. This is especially common with deep `remote-cache` paths and user home directories.

## Creative Gotchas

1. **Must `npm install` before first build.** Check for `node_modules/` directory. If missing: `cd scripts/node/SnowflakeCreativePptx && npm install`.

2. **`icon-grid` requires exactly 4 or 6 items.** 5 is a validation error; there is no 5-item grid layout.

3. **`timeline` requires 3-5 steps.** 2 steps is not supported; use `section` + `columns` instead.

4. **`comparison` max 5 bullets per panel.** More than 5 is a validation error.

5. **Use `qa-export.cmd` / `qa-export.sh` for image export**, not inline PowerShell COM snippets. The wrappers handle COM timing issues and process cleanup. Fall back to `export-slides.ps1` directly only if wrappers are missing.

6. **cmd.exe path failures**: Do not chain commands with `&&` on Windows when paths contain spaces or special characters. Use the `creative-build.cmd` wrapper script instead of invoking `node` directly from cmd.exe.

7. **Glob for exported slide assets**: Both Windows (via `export-slides.ps1`) and LibreOffice produce `slide-01.jpg` (lowercase, zero-padded). Always glob `slide-*.jpg`. The old `Slide*.JPG` pattern is stale and will return no results.

8. **Character limit headroom**: Timeline step body text truncates visually above ~50 characters even though the validator allows 120. Keep timeline bodies short and punchy. Similarly, comparison panels with <=2 bullets per side look sparse; aim for 3 bullets.
