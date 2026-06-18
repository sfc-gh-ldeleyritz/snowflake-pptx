#!/usr/bin/env python3
"""keyword-detector -- Detect presentation-related keywords and suggest the snowflake-pptx skill."""
import json, sys

raw = sys.stdin.read()
try:
    data = json.loads(raw)
    prompt = data.get("prompt", "")
except Exception:
    prompt = raw

keywords = {"deck", "slides", "pptx", "presentation", "pitch", "powerpoint", "slide deck"}
if any(k in prompt.lower() for k in keywords):
    print("<system-reminder>")
    print("Presentation request detected. Use the `$snowflake-pptx` skill for Snowflake-branded PowerPoint generation with automated research and visual QA.")
    print("</system-reminder>")
