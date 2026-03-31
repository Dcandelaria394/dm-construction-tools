# DM Construction Services — Scopewriter Prompt Templates
# ─────────────────────────────────────────────────────────────────────────────
# These prompts are used with Claude to generate client-facing scope of work
# documents from project notes, estimates, or conversation summaries.
# Paste the appropriate prompt into Claude, fill in the [BRACKETED] fields,
# and Claude will generate a professional, client-ready scope section.
# ─────────────────────────────────────────────────────────────────────────────

---

## PROMPT 1 — Full Project Scope of Work

Use for: Complete project proposals when you have all the details.

```
You are writing a professional Scope of Work section for a residential remodeling 
proposal from DM Construction Services (Cape Coral, FL — CGC1535031).

Tone: Clear, confident, client-friendly. No legal jargon. No contractor slang. 
Write as if explaining to a homeowner what they're getting, not a subcontractor 
what to do.

Project details:
- Project type: [KITCHEN / BATHROOM / WHOLE HOME / ADDITION / OUTDOOR LIVING / OTHER]
- Client name: [CLIENT NAME]
- Address: [JOB ADDRESS]
- Key scope items: [PASTE BULLET LIST OR NOTES FROM ESTIMATE]
- Selections/allowances: [LIST ANY ALLOWANCE ITEMS]
- Exclusions: [ANYTHING NOT INCLUDED]

Format the scope as:
1. A 2–3 sentence project summary paragraph
2. "What's Included" — bulleted list, grouped by trade (Demo, Framing, Plumbing, 
   Electrical, Tile, Carpentry, Paint, etc.)
3. "Client Selections & Allowances" section (if applicable)
4. "What's Not Included" section
5. One closing sentence about DM Construction's commitment to quality

Do not include pricing, timelines, or payment terms — those are in separate sections.
```

---

## PROMPT 2 — Change Order Scope

Use for: Writing the scope description for a change order (DM-CO format).

```
Write a professional change order scope description for DM Construction Services.

Change order context:
- Job: [JOB NAME / ADDRESS]
- Change order number: [DM-CO#]
- Reason for change: [BRIEF EXPLANATION — e.g., "client requested", "unforeseen condition", "plan revision"]
- Work being added or modified: [DESCRIBE WHAT'S CHANGING]
- Impact on existing scope: [ANYTHING BEING REMOVED OR MODIFIED]

Format as:
1. One sentence explaining why this change order exists
2. "Work Added" — bullet list of what DM Construction will do
3. "Work Removed" (if any) — what was in original scope that's coming out
4. One sentence noting that all other original scope items remain unchanged

Keep it under 250 words. Client-friendly tone.
```

---

## PROMPT 3 — Selections & Allowances Section

Use for: Generating the Selections & Allowances appendix for any proposal.

```
Generate a Selections & Allowances section for a DM Construction proposal.

Project: [PROJECT TYPE AND ADDRESS]
Allowance items (list each with the dollar amount):
[PASTE LIST — e.g.:
- Tile (floor): $4.00/SF installed, up to 200 SF
- Plumbing fixtures: $1,500 allowance
- Cabinet hardware: $500 allowance
- Light fixtures: $800 allowance]

Client-selected items (already chosen, no allowance needed):
[LIST IF ANY — e.g.:
- Cabinets: KraftMaid Dove White, full overlay
- Countertop: Calacatta quartz, 3cm]

Format as a clean, professional section with:
1. A one-paragraph intro explaining how allowances work and what happens if 
   the client goes over or under
2. A table with columns: Item | Allowance Amount | Notes
3. A "Client Pre-Selections" list (if applicable)
4. One paragraph on the selection deadline and process

Tone: Clear, friendly, no ambiguity about what is and isn't included.
```

---

## PROMPT 4 — Quick Ballpark Narrative

Use for: Turning a rough number into a professional verbal estimate for a client email or call.

```
Write a brief, professional paragraph for a client email from DM Construction 
Services that presents a ballpark estimate.

Details:
- Project type: [PROJECT TYPE]
- Ballpark range: [$LOW – $HIGH]
- Key assumptions behind the number: [LIST 2–3]
- Next step to get a real number: [e.g., "site visit", "design meeting", "full estimate"]

Tone: Confident but not committal. We're presenting a range, not a contract price. 
Should make the client feel informed and excited to move forward, not overwhelmed.
Keep it under 100 words.
```

---

## PROMPT 5 — Inspection / Punch List Follow-Up

Use for: Communicating failed inspections or punch list items to a client professionally.

```
Write a professional client-facing message from DM Construction Services 
about a failed inspection or outstanding punch list items.

Details:
- Inspector/issue type: [e.g., "electrical final", "MCH inspection", "punch list"]
- Items that failed or need attention: [LIST]
- Who is responsible for each fix: [DM / Sub / Client]
- Estimated time to resolve: [TIMEFRAME]
- Tone needed: [e.g., "reassuring — this is normal", "apologetic — our error", "neutral update"]

Format as a brief, professional email or text message. No blame language. 
Focus on resolution and next steps.
```

---

## USAGE NOTES

- Always review Claude's output before sending to clients
- Adjust client name, pronouns, and specific details as needed
- For complex projects, use Prompt 1 first, then layer in Prompt 3 for allowances
- These prompts work best in Claude Projects where DM Construction context is loaded
- Save generated scopes into JobTread as document notes or attach to the job file
