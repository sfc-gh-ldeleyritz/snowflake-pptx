# Config File Schema

**REQUIRED — the skill cannot proceed without this file.**

Read `{PLUGIN_ROOT}/config.json` using the `Read` tool as your very first action. See the Path Resolution section in the SKILL.md for how to discover `PLUGIN_ROOT`.

- If the file **does not exist**, or if either `presenter_name` or `presenter_title` is missing, stop immediately and display:

  > "No config file found (or missing required fields) at `config.json`. Please create it before generating a deck:"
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
  > Required fields: `presenter_name`, `presenter_title`. All others are optional.

  Do not continue until the user confirms the file exists with both required fields.

- If the file exists and has both required fields, use its values as defaults for all subsequent steps. Skip any `AskUserQuestion` prompts that are already answered by the config.

## Field Reference

| Field | Required | Description |
|-------|----------|-------------|
| `presenter_name` | Yes | Full name of the presenter |
| `presenter_title` | Yes | Job title of the presenter |
| `presenter_headshot` | No | Path to headshot image (supports `~`) |
| `company` | No | Company name; used as subtitle prefix on cover slide |
| `output_dir` | No | Output directory (supports `~`); defaults to current directory |
| `deck_length` | No | `"short"`, `"medium"`, or `"long"`; defaults to `"medium"` |
| `safe_harbor` | No | `true`/`false`; defaults to `true` (ignored by creative skill) |

All path fields support `~`: expand them when building the YAML spec.

## Path Expansion

Fields that contain file paths (`presenter_headshot`, `output_dir`) may use `~` as shorthand for the user's home directory. You **must** expand `~` to the absolute home directory path before passing values to build scripts or writing them into the YAML spec.

### How to expand `~`

| Platform | Home directory | Example expansion |
|----------|---------------|-------------------|
| **Windows** | `%USERPROFILE%` (e.g., `C:\Users\alexf`) | `~/Pictures/headshot.jpg` → `C:\Users\alexf\Pictures\headshot.jpg` |
| **macOS/Linux** | `$HOME` (e.g., `/Users/alexf`) | `~/Pictures/headshot.jpg` → `/Users/alexf/Pictures/headshot.jpg` |

### Rules

1. **Only expand leading `~`.** A `~` in the middle of a path (e.g., `C:\data~1\file.txt`) is a literal character — do not expand it.
2. **Use forward slashes in YAML spec values.** The Node.js renderer (creative) and .NET renderer (pixel-perfect) both accept forward slashes on all platforms. Write `/Users/alexf/Pictures/headshot.jpg`, not `C:\Users\alexf\Pictures\headshot.jpg`, in the YAML spec.
3. **Verify the expanded path exists** using the `Read` tool (for images) or `glob` (for directories) before proceeding. If the path does not exist, warn the user immediately rather than producing a broken build.
