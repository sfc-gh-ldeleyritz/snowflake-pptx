#!/usr/bin/env python3
"""
UserPromptSubmit hook: detects resume/continue requests and loads checkpoints
from previous interrupted sessions to enable seamless recovery.

Triggers when user says "resume", "continue", "finish my deck", etc.
Loads the most recent checkpoint and injects it as additional context.

Checkpoint files are stored in ~/.snowflake/cortex/checkpoints/<session-id>/
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path


# Keywords that indicate a resume request
RESUME_KEYWORDS = [
    "resume",
    "continue",
    "finish",
    "pick up",
    "where we left",
    "timeout",
    "timed out",
    "interrupted",
    "keep going",
    "carry on",
]

# Keywords that indicate this is a PPTX-related request
PPTX_KEYWORDS = [
    "deck",
    "slides",
    "presentation",
    "pptx",
    "snowflake-pptx",
]


def is_resume_request(prompt: str) -> bool:
    """Check if the prompt is asking to resume a previous session."""
    text = prompt.lower()
    
    # Check for resume keywords
    has_resume = any(kw in text for kw in RESUME_KEYWORDS)
    
    # If it mentions resume with PPTX context, definitely a resume request
    has_pptx = any(kw in text for kw in PPTX_KEYWORDS)
    
    if has_resume and has_pptx:
        return True
    
    # Also check for patterns like "continue my deck" or "finish the presentation"
    resume_patterns = [
        r"continue\s+(my|the|this)\s+(deck|presentation|slides)",
        r"finish\s+(my|the|this)\s+(deck|presentation|slides)",
        r"resume\s+(my|the|this)\s+(deck|presentation|slides)",
        r"pick\s+up\s+where",
        r"(it|session|request)\s+(timed?\s*out|was\s+interrupted)",
    ]
    
    for pattern in resume_patterns:
        if re.search(pattern, text):
            return True
    
    return False


def get_checkpoint_dirs() -> list[Path]:
    """Get all checkpoint directories, sorted by modification time (newest first)."""
    checkpoint_base = Path.home() / ".snowflake" / "cortex" / "checkpoints"
    if not checkpoint_base.exists():
        return []
    
    dirs = [d for d in checkpoint_base.iterdir() if d.is_dir()]
    # Sort by modification time, newest first
    dirs.sort(key=lambda d: d.stat().st_mtime, reverse=True)
    return dirs


def find_latest_checkpoint(max_age_hours: int = 48) -> dict | None:
    """Find the most recent checkpoint within the max age window."""
    checkpoint_dirs = get_checkpoint_dirs()
    if not checkpoint_dirs:
        return None
    
    cutoff = datetime.now() - timedelta(hours=max_age_hours)
    
    for checkpoint_dir in checkpoint_dirs:
        # Find all checkpoint files in this directory
        checkpoint_files = list(checkpoint_dir.glob("*.json"))
        if not checkpoint_files:
            continue
        
        # Sort by modification time, newest first
        checkpoint_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
        
        for checkpoint_file in checkpoint_files:
            # Check if within age window
            mtime = datetime.fromtimestamp(checkpoint_file.stat().st_mtime)
            if mtime < cutoff:
                continue
            
            try:
                with open(checkpoint_file, "r", encoding="utf-8") as f:
                    checkpoint = json.load(f)
                
                # Return the most recent valid checkpoint
                checkpoint["_checkpoint_path"] = str(checkpoint_file)
                checkpoint["_checkpoint_dir"] = str(checkpoint_dir)
                return checkpoint
            except (json.JSONDecodeError, IOError):
                continue
    
    return None


def summarize_checkpoint(checkpoint: dict) -> str:
    """Create a human-readable summary of checkpoint state."""
    phase = checkpoint.get("phase", "unknown")
    timestamp = checkpoint.get("timestamp", "unknown")
    
    summary_parts = [f"Phase completed: {phase}", f"Timestamp: {timestamp}"]
    
    if "outline" in checkpoint:
        slide_count = len(checkpoint["outline"])
        summary_parts.append(f"Slides in outline: {slide_count}")
        
        # List slide types
        types = [s.get("type", "?") for s in checkpoint["outline"][:5]]
        if len(checkpoint["outline"]) > 5:
            types.append(f"... +{len(checkpoint['outline']) - 5} more")
        summary_parts.append(f"Slide types: {', '.join(types)}")
    
    if "yaml_path" in checkpoint:
        summary_parts.append(f"YAML spec path: {checkpoint['yaml_path']}")
    
    if "pptx_path" in checkpoint:
        summary_parts.append(f"PPTX output path: {checkpoint['pptx_path']}")
    
    return "\n".join(summary_parts)


def determine_next_phase(checkpoint: dict) -> str:
    """Determine which phase to resume from based on checkpoint."""
    phase = checkpoint.get("phase", "unknown")
    
    phase_order = ["requirements", "research", "yaml_partial", "yaml_complete", "build_complete"]
    
    if phase == "requirements":
        return "Phase 2: Research. Requirements already gathered; skip to research."
    elif phase == "research":
        return "Phase 3: Generate YAML. Research complete; generate the YAML spec now."
    elif phase == "yaml_partial":
        return "Phase 3: Continue YAML generation. Partial spec exists; complete remaining slides."
    elif phase == "yaml_complete":
        return "Phase 4: Build and QA. YAML spec complete; proceed to build."
    elif phase == "build_complete":
        return "Phase 5: QA. Build complete; run visual QA and deliver."
    else:
        return "Unknown state. Review checkpoint data and determine next step."


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    prompt = data.get("prompt", "")
    
    # Check if this is a resume request
    if not is_resume_request(prompt):
        sys.exit(0)
    
    # Look for checkpoints
    checkpoint = find_latest_checkpoint(max_age_hours=48)
    
    if not checkpoint:
        # No checkpoint found - let the agent know
        output = {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": (
                    "RESUME REQUEST DETECTED but no checkpoint found.\n"
                    "No recent PPTX generation session found in the last 48 hours.\n"
                    "Starting fresh. If you have an existing YAML spec file, "
                    "provide its path and I'll use Regeneration Mode."
                ),
            }
        }
        print(json.dumps(output))
        sys.exit(0)
    
    # Checkpoint found - inject recovery context
    summary = summarize_checkpoint(checkpoint)
    next_phase = determine_next_phase(checkpoint)
    
    # Build the recovery context
    recovery_context = [
        "=" * 60,
        "RECOVERY MODE ACTIVATED",
        "=" * 60,
        "",
        "Previous session checkpoint found:",
        summary,
        "",
        f"RESUME FROM: {next_phase}",
        "",
        "INSTRUCTIONS:",
        "1. Do NOT re-run completed phases",
        "2. Do NOT re-read reference docs already loaded",
        "3. Use the checkpoint data below to continue",
        "",
    ]
    
    # Add YAML content if available
    if "yaml_content" in checkpoint:
        yaml_preview = checkpoint["yaml_content"][:1500]
        if len(checkpoint["yaml_content"]) > 1500:
            yaml_preview += "\n... [truncated]"
        recovery_context.extend([
            "YAML SPEC FROM CHECKPOINT:",
            "```yaml",
            yaml_preview,
            "```",
            "",
        ])
    
    # Add outline if available (and no full YAML)
    elif "outline" in checkpoint:
        outline_text = "\n".join(
            f"  - {s.get('type')}: {s.get('title', '(no title)')}"
            for s in checkpoint["outline"]
        )
        recovery_context.extend([
            "SLIDE OUTLINE FROM CHECKPOINT:",
            outline_text,
            "",
        ])
    
    recovery_context.append("=" * 60)
    
    output = {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": "\n".join(recovery_context),
        }
    }
    print(json.dumps(output))
    sys.exit(0)


if __name__ == "__main__":
    main()
