# Handover Prompt — New Cowork Session to Update 000-pinterest

> How to use: start a NEW Cowork session, select the folder `D:\PycharmProjects\PythonProject\000-pinterest`, then copy-paste everything below the line into the chat.
>
> 繁中：開新 Cowork session → 揀 000-pinterest folder → 貼底下成段 prompt。

---

## Context (read fully before acting)

I'm John. This project (000-pinterest) has an intake-gate system deployed from my engineering kit at `D:\PycharmProjects\PythonProject\000-AI-LOOP-AND-HARNESS-ENGINEER` (the kit is the SOURCE OF TRUTH for the skill — you may read it if accessible, but do not modify it in this session).

Current deployed pieces in THIS folder (000-pinterest):
- `.claude\skills\intake-classification\SKILL.md` + `references\INTAKE_CLASSIFICATION.md` — the intake gate skill for Claude Code. SKILL.md already has a "Scope — is this a pin job, or development work?" section (development mode exemption).
- `CLAUDE.md` — pointer for Claude Code.
- `AGENTS.md` — pointer for Codex. **This is the problem file.**

## The problem to fix

We finished a POC test of the pipeline. When Codex runs in this repo, it reads AGENTS.md — but AGENTS.md was written BEFORE we added the development-mode exemption. So Codex confuses two modes: it applies the intake gate (interviews, classification) to development/test work on the pipeline itself, when the gate should only apply to actually running pin jobs.

## Your tasks

1. Read the current `AGENTS.md` and `.claude\skills\intake-classification\SKILL.md` in this folder first.
2. Update the "Mandatory intake gate (LOCKED)" section of `AGENTS.md` by appending this mode rule (keep all existing content, add this subsection):

```markdown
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

3. Verify sync: confirm `.claude\skills\intake-classification\SKILL.md` contains the "Scope — is this a pin job, or development work?" section. If it's missing, tell me — do NOT rewrite it yourself; the kit copy is the source of truth and I'll re-copy it.
4. Check `CLAUDE.md`: if its intake-gate pointer has no mode note, append one short line: "Development work on the pipeline itself is exempt — see the skill's Scope section."
5. Report: show me a diff-style summary of every change you made, then give me a 2-line test I can run in Codex to confirm it now distinguishes the modes.

## Safety rules

- Modify ONLY: `AGENTS.md`, and `CLAUDE.md` (one appended line, if needed). Nothing else.
- Do NOT modify `.claude\skills\` contents, the spec, `~/.claude`, `~/.codex`, or any global config.
- Do NOT run the pipeline, generate any pin content, or start any interview — this is development work (per the very mode rule you're installing).
- Show me proposed edits and wait for my confirmation before writing.

## Acceptance criteria

- [ ] AGENTS.md contains the Mode rule subsection, existing content intact
- [ ] SKILL.md scope section confirmed present (or flagged missing)
- [ ] CLAUDE.md has the one-line mode note
- [ ] Codex test provided: a development-mode request must NOT trigger interviews; "start a new pin job" must still trigger Gate 0A
