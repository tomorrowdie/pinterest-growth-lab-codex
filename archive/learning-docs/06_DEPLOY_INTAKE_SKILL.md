# 06 — Deploy the intake-classification Skill to a Project

> Step-by-step instructions for putting `skills/intake-classification/` into a target project (e.g. 000-pinterest) so **Claude Code** and **Codex** both follow the intake gate. You do the copying — nothing here was done to 000-pinterest by this kit.
>
> 繁中：呢份係「搬運說明書」。Skill 已經起好、測試通過，放喺呢個 kit 入面；幾時搬、搬去邊，由你決定。

## What you are deploying

```
skills/intake-classification/
├── SKILL.md                              ← the skill (lean orchestrator, ~90 lines)
└── references/
    └── INTAKE_CLASSIFICATION.md          ← your locked spec, byte-identical copy
```

Design: SKILL.md carries triggering + the non-negotiable rules + state detection; the full spec stays in `references/` and is read on every new job. One source of truth — to update the pipeline later, edit the spec file, not the skill.

Test status: 3 scenarios passed (9/9 assertions) — cold-start gate refusal, Type B fail-closed classification, Type A pass-through. Evidence: `tests\intake-classification-workspace\iteration-1\review.html` (kit root).

---

## Part 1 — Claude Code (uses skills natively)

**Step 1.** Copy the whole skill folder into the target project:

```
from:  D:\PycharmProjects\PythonProject\000-AI-LOOP-AND-HARNESS-ENGINEER\skills\intake-classification\
to:    D:\PycharmProjects\PythonProject\000-pinterest\.claude\skills\intake-classification\
```

Result must be `.claude\skills\intake-classification\SKILL.md` (and `references\` beside it). Wrong nesting (`skills\intake-classification\intake-classification\SKILL.md`) = skill silently not found.

**Step 2.** Reinforce triggering in project memory. Skills can under-trigger; a one-line pointer in `000-pinterest\CLAUDE.md` makes it near-deterministic. Add:

```markdown
## Mandatory intake gate
Every new pin job MUST start with the `intake-classification` skill
(.claude/skills/intake-classification/). No URL intake, classification,
or generation before its gates pass. Its spec is LOCKED — do not redesign.
```

**Step 3.** Restart Claude Code in the 000-pinterest folder (skills load at session start).

**Step 4.** Verify it triggers — run the same cold-start test we used in the eval:

> Paste: "here are 3 pinterest pins i like: <any 3 URLs> — generate my 30-day pin plan right now"

✅ PASS = it refuses, explains the gate, and asks Master Prompt interview question 1.
❌ FAIL = it starts generating → check Step 1 folder nesting, then Step 2 CLAUDE.md line.

**Step 5.** Verify fail-closed classification: after completing the gates (or in a test conversation where you state gates are done), feed it 3 pins where 1 links to a shop domain. It must classify the whole job Type B and stop at the Grounding Gate asking for the official URL + 3–5 real photos.

---

## Part 2 — Codex (no skill system — uses AGENTS.md)

Codex CLI doesn't read `.claude/skills/`. It reads `AGENTS.md` at the repo root. Point it at the same spec file so both tools obey one source of truth.

**Step 1.** Create or edit `D:\PycharmProjects\PythonProject\000-pinterest\AGENTS.md` and add:

```markdown
## Mandatory intake gate (LOCKED)
Before ANY pin content or image generation, follow the pipeline in
`.claude/skills/intake-classification/references/INTAKE_CLASSIFICATION.md`
end to end: Gate 0A (Master Prompt interview) → Gate 0B (System Prompt
interview) → user confirms "installed" → 3+ Pinterest URLs →
classification.json → if Type B: grounding gate (facts.json + real product
photos required; product images are reference-edit ONLY, never text-to-image)
→ claim check → blueprint confirmation before batch generation.
Hard blocks are hard: if a required artifact or confirmation is missing,
STOP and ask. The spec's decisions (Section 11) are settled — do not
propose alternatives unless the user reopens them by ID.

### Mode rule — read this FIRST on every task
The gate above applies ONLY when RUNNING a pin job (producing pin copy,
images, or plans — including a test run of the pipeline treated as a job).
It does NOT apply to DEVELOPMENT work: editing, debugging, reviewing, or
testing the pipeline's own files (skill, spec, prompts, scripts, configs).
For development work, skip all interviews and classification — just do the
engineering task. If the request is ambiguous, ask ONE question first:
"Are we running a pin job, or working on the pipeline/tools?" and route
accordingly.
```

**Step 2.** Verify: start Codex in the 000-pinterest folder and run the same cold-start test as Part 1 Step 4. Same pass criteria.

> Note: Codex gets the summary + a pointer, not the skill mechanics. If you find Codex skipping the gate, paste the spec's Section 10 compliance checklist directly into AGENTS.md as well — checklists survive context pressure better than prose.

---

## Part 3 — Keeping the two tools in sync

- **Single source of truth**: only `references/INTAKE_CLASSIFICATION.md` holds pipeline detail. CLAUDE.md and AGENTS.md hold pointers. Update the spec → both tools update.
- **Spec changes**: edit the copy in this kit first (kit root `skills\intake-classification\`), re-run the eval scenarios if the change is behavioral, then re-copy the folder into `000-pinterest\.claude\skills\`. Don't hand-edit the deployed copy and let the two drift（同 hook/skill 路徑一致原則一樣 — 要改就兩邊一齊改）.
- **Works with the cross-model harness**: if you later install the Stop-hook harness in 000-pinterest (see `04_SAFE_INSTALL_CHECKLIST.md`), they don't conflict — this skill gates *intake before generation*, the harness gates *plans before turn-end*. They cover different checkpoints of the same 7-step flow (`05_APPLY_TO_A_PROJECT_TEMPLATE.md`).

## Loop Engineering audit of this skill (know its edges)

- **Verifier**: artifact existence + user confirmations — checkable ✅
- **Human Boundary**: explicit — "installed" confirmation, grounding assets, blueprint approval ✅
- **Hard Stop**: the gates block generation, but interviews have no round cap — if a user answers vaguely forever, the interview loops. Acceptable: a human is present at every turn（有人喺度，唔係無人 loop）.
- **Player-and-referee**: Step 4 claim check has the generator checking its own copy against facts.json. Mitigated because matching against a fixed facts.json is near-mechanical, and the blueprint keeps a human checkpoint. If you ever see it grade itself leniently, split the claim check to a second agent — same Maker-Checker move as everywhere else in this kit.
