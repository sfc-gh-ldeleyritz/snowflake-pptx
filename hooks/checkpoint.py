#!/usr/bin/env python3
"""
PostToolUse hook: creates checkpoints after significant milestones during
PPTX generation to enable recovery from timeouts or interruptions.

Checkpoints are saved to ~/.snowflake/cortex/checkpoints/<session-id>/
and contain:
- completed_phases: list of phases already done
- research_findings: summarized research data
- outline: slide outline (types + titles)
- partial_yaml: YAML content written so far
- timestamp: when checkpoint was created

Triggered after Write tool use on YAML files and certain bash completions.
"""
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path


def get_checkpoint_dir() -> Path:
    """Get or create the checkpoint directory for the current session."""
    session_id = os.environ.get("CORTEX_SESSION_ID", "unknown")
    checkpoint_base = Path.home() / ".snowflake" / "cortex" / "checkpoints"
    checkpoint_dir = checkpoint_base / session_id
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    return checkpoint_dir


def is_pptx_yaml_file(path: str) -> bool:
    """Check if the file is a PPTX spec YAML file."""
    if not path:
        return False
    p = path.lower()
    if not (p.endswith(".yaml") or p.endswith(".yml")):
        return False
    # Check for presentation spec indicators
    return "spec" in p or "pptx" in p or "deck" in p or "slides" in p


def extract_outline_from_yaml(content: str) -> list[dict]:
    """Extract slide types and titles from YAML content for checkpoint."""
    outline = []
    # Simple extraction: find type: and title: lines
    type_pattern = re.compile(r"^\s*-?\s*type\s*:\s*['\"]?([a-z_]+)['\"]?", re.MULTILINE | re.IGNORECASE)
    
    # Split by slide markers
    slides = re.split(r"(?=^\s*-\s*type\s*:)", content, flags=re.MULTILINE)
    
    for slide in slides:
        type_match = type_pattern.search(slide)
        if type_match:
            slide_type = type_match.group(1)
            # Try to extract title
            title_match = re.search(r"^\s*title\s*:\s*['\"]?(.+?)['\"]?\s*$", slide, re.MULTILINE)
            title = title_match.group(1) if title_match else None
            outline.append({"type": slide_type, "title": title})
    
    return outline


def determine_phase(tool_result: str, yaml_content: str = None) -> str:
    """Determine which phase was just completed based on tool result."""
    result_lower = tool_result.lower()
    
    # Phase 1: Requirements gathered (config read)
    if "presenter_name" in result_lower and "presenter_title" in result_lower:
        return "requirements"
    
    # Phase 2: Research complete (research agent finished or Glean results)
    if "research" in result_lower or "glean" in result_lower:
        return "research"
    
    # Phase 3: YAML generation (spec written)
    if yaml_content and ("slides:" in yaml_content or "type:" in yaml_content):
        # Check how much content is there
        slide_count = yaml_content.lower().count("- type:")
        if slide_count >= 3:
            return "yaml_complete"
        elif slide_count >= 1:
            return "yaml_partial"
    
    # Phase 4: Build complete
    if ".pptx" in result_lower and ("saved" in result_lower or "created" in result_lower or "built" in result_lower):
        return "build_complete"
    
    return "unknown"


def save_checkpoint(phase: str, data: dict):
    """Save a checkpoint file."""
    checkpoint_dir = get_checkpoint_dir()
    timestamp = datetime.now().isoformat()
    
    checkpoint = {
        "phase": phase,
        "timestamp": timestamp,
        "session_id": os.environ.get("CORTEX_SESSION_ID", "unknown"),
        **data
    }
    
    # Use phase name in filename for easy identification
    filename = f"{phase}_{datetime.now().strftime('%H%M%S')}.json"
    checkpoint_path = checkpoint_dir / filename
    
    with open(checkpoint_path, "w", encoding="utf-8") as f:
        json.dump(checkpoint, f, indent=2)
    
    return str(checkpoint_path)


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    tool_name = data.get("tool_name", "")
    tool_input = data.get("tool_input", {})
    tool_result = data.get("tool_result", "")
    
    # Only process Write and Bash tools
    if tool_name not in ("Write", "Bash"):
        sys.exit(0)
    
    checkpoint_data = {}
    phase = "unknown"
    
    if tool_name == "Write":
        file_path = tool_input.get("file_path", "")
        content = tool_input.get("content", "")
        
        if not is_pptx_yaml_file(file_path):
            sys.exit(0)
        
        # Extract outline from YAML
        outline = extract_outline_from_yaml(content)
        phase = determine_phase(tool_result, content)
        
        checkpoint_data = {
            "yaml_path": file_path,
            "yaml_content": content,
            "outline": outline,
            "slide_count": len(outline),
        }
    
    elif tool_name == "Bash":
        command = tool_input.get("command", "")
        
        # Check for build completion
        if "build.sh" in command or "build.cmd" in command or "SnowflakePptx" in command:
            if ".pptx" in tool_result.lower():
                phase = "build_complete"
                # Try to extract output path
                pptx_match = re.search(r"([^\s]+\.pptx)", tool_result, re.IGNORECASE)
                checkpoint_data = {
                    "pptx_path": pptx_match.group(1) if pptx_match else None,
                    "build_output": tool_result[:2000],  # Truncate for storage
                }
    
    # Only save checkpoint for meaningful phases
    if phase in ("requirements", "research", "yaml_partial", "yaml_complete", "build_complete"):
        checkpoint_path = save_checkpoint(phase, checkpoint_data)
        
        # Inject reminder about checkpoint
        output = {
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": f"Checkpoint saved: {phase} ({checkpoint_path}). If interrupted, resume with 'continue my deck'.",
            }
        }
        print(json.dumps(output))
    
    sys.exit(0)


if __name__ == "__main__":
    main()
