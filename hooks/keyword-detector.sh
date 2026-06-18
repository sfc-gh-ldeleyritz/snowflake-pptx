#!/bin/bash
# keyword-detector.sh -- Detect presentation-related keywords and suggest the snowflake-pptx skill
INPUT_JSON=$(cat)
USER_PROMPT=$(echo "$INPUT_JSON" | jq -r '.prompt // empty' 2>/dev/null)
if [ -z "$USER_PROMPT" ]; then
    USER_PROMPT="$INPUT_JSON"
fi

PROMPT_LOWER=$(echo "$USER_PROMPT" | tr '[:upper:]' '[:lower:]')

if echo "$PROMPT_LOWER" | grep -qwE "deck|slides|pptx|presentation|pitch|powerpoint|slide deck"; then
    cat <<'EOF'
<system-reminder>
Presentation request detected. Use the `$snowflake-pptx` skill for Snowflake-branded PowerPoint generation with automated research and visual QA.
</system-reminder>
EOF
    exit 0
fi

exit 0
