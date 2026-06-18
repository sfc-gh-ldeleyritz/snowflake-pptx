# Phase 2: Research

**Goal**: Gather facts, statistics, and sources to support the presentation. Cap research to avoid context exhaustion.

**TIME BUDGET**: Maximum 10 minutes on research. If agent stalls, cancel and proceed.

---

## Step 1: Check Glean MCP Availability

Before starting research, check if `mcp__glean_default__search` is in your tool list.

**If Glean IS available**:
- Run at least 2 internal searches targeting:
  - Field guides
  - Battle cards
  - Competitive intel
  - Technical deep-dives
- Log which Glean queries you ran
- Do NOT skip this step

**If Glean is NOT available**:
- Add this note to the first content slide's speaker notes:
  > "Internal sources unavailable: verify claims with field team before presenting."

Do not ask the user about Glean availability - check your tool list directly.

---

## Step 2: Launch Research Agent

Launch **ONE** research agent with a strict cap:

```
Agent prompt template:
  "Search for [topic] to support a Snowflake [purpose] deck for [audience].
   Do at most 5 web searches. Return:
   - 3-5 key statistics with source URLs
   - Recent Snowflake product announcements (2025-2026) relevant to topic
   - 2-3 customer success examples
   - Competitive differentiators (if applicable)
   Be concise. Stop after 5 searches."
```

**Important constraints**:
- Maximum 5 web searches
- If agent stalls or takes too long: cancel it
- Proceed from training knowledge if needed
- Add "(unverified: update before presenting)" to uncertain facts in speaker notes

---

## Step 3: User-Provided URLs

If the user provided URLs or documents:
- Use `WebFetch` inline to retrieve them
- Do NOT delegate URL fetching to the research agent
- Extract key facts directly into your notes

---

## Step 4: Source Tracking

**Track your sources** as you research:
- Keep a running list of URLs and references
- These will go into speaker notes
- Format: `[Description]: https://example.com/source`

When exact URLs are unknown, use domain only:
- `[Snowflake documentation]: docs.snowflake.com`
- Do NOT guess full paths

---

## Research Output Format

Compile research findings into a mental summary:

```
RESEARCH FINDINGS:
- Key stat 1: [value] (source: [url])
- Key stat 2: [value] (source: [url])
- Customer example 1: [company] achieved [result]
- Customer example 2: [company] achieved [result]
- Competitive point: [differentiator vs competitor]
- Recent announcement: [feature/product] (date)
```

This summary will be used in Phase 3 to populate slide content and speaker notes.

---

## Timeout Handling

If research takes longer than expected:

1. **Cancel the research agent** if it hasn't returned after 3-4 tool calls
2. **Proceed with training knowledge** - you have good baseline Snowflake knowledge
3. **Mark uncertain facts** with "(unverified)" in speaker notes
4. **Do NOT block on research** - the deck is more valuable than perfect citations

---

## Checkpoint

After completing Phase 2, the checkpoint hook automatically saves:
- Completed phase: `research`
- Research findings summary (if captured)

If the session is interrupted during YAML generation, recovery will skip research.

---

## Next Phase

Proceed to **Phase 3: Generate YAML** by reading:
```
{PLUGIN_ROOT}/skills/common/phases/phase3-generate.md
```

Also read these reference docs (only now, not earlier):
```
{PLUGIN_ROOT}/skills/common/references/snowflake-template.md
{PLUGIN_ROOT}/skills/common/references/gotchas.md
```
