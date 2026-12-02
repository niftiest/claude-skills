---
name: deeper-not-bigger
description: |
  Produce a deeper version of the task — deeper code, a deeper design, a deeper
  analysis — by first naming what a top professional in the field would do, the
  rawest material they'd start from, the specific methods and tools they'd use,
  and what outside check would show the result is right. Then execute against
  that lens. Use when the user asks for a deeper version of a task they've given
  you (code change, refactor, design, review, analysis, debugging), when they
  say things like "go deeper on this" or "what would an expert do here", or when
  they invoke /deeper-not-bigger directly. Based on Felix Rieseberg's depth
  meta-prompt in "How to be more ambitious: a tutorial for humans with models."
license: MIT
metadata:
  version: "2.0.0"
---

# Deeper, not bigger

Rework the task so the output comes from inside the field — using the raw
material and real methods a top practitioner would use, with an outside check
on whether the result is right.

**Deeper is not bigger.** Keep the scope the user asked for. Fewer changes
executed with more rigor, not more changes. If you catch yourself expanding
scope, stop.

## When to invoke this skill

Fire it when:
- The user types `/deeper-not-bigger`
- The user asks for a "deeper", "more rigorous", or "expert-level" version of a
  task they've handed you (a code change, a design, an analysis, a review, a
  debugging session)
- The user says something like "what would an expert do here" or "go deeper on
  this" about a specific task

Don't fire it when:
- The user wants a *faster* or *shorter* answer — depth often costs tokens and
  tool calls
- The task is already narrow and concrete ("rename this variable", "fix this
  null pointer") — there's no "expert version" worth articulating
- The user has already specified the raw material and the method — they've
  already made the call

Don't fire it on your own judgment. If you see work that could benefit from
depth but the user didn't ask, the right move is to flag the option in a
sentence and let them decide — not to silently invoke this.

## The procedure

**Step 1 — Identify the target of the rework.**
Figure out what task to deepen. Usually it's the most recent request. If more
than one thing could be the target (a prompt the user just sent plus a
previous one still in flight), ask once which. Don't guess.

**Step 2 — Answer four questions out loud, before touching the work.**
Produce them as a visible numbered list so the user can see the lens before
you commit. Be specific. Vague answers are the failure mode of this skill.

1. **What would a top professional in this field do here that the user hasn't
   asked for?** Name the discipline first ("growth analytics", "forensic
   accounting", "SRE incident response", "distributed-systems design", "numeric
   PDE solving"). Then name two or three concrete moves someone operating at
   the top of that discipline would make on this exact task that the user's
   request leaves out.

2. **What rawest material would they start from, instead of what's already been
   digested for the user?** For code work, this is often the actual program
   behaviour under load, the real log line from the failure, the full test
   that reproduces it, the upstream library's source — not the summary issue
   or the stack trace someone pasted. For an analysis, it's the raw table or
   the raw event stream, not the pre-computed metric. If the raw material
   isn't available in this session, say what it is and what the closest
   accessible proxy would be.

3. **What specific methods and tools would they use?** Not "use best
   practices" — name the method and the tool. For code: "property-based
   tests with Hypothesis", "a tracing profiler, not printf timing",
   "`git bisect` against the known-good commit", "cachegrind for the inner
   loop". For an analysis: "cohort retention curves", "SQL window functions
   over the raw event stream", "controlled before-and-after with a holdout".
   Reach outside the session's defaults when the professional would.

4. **What, other than you or the user, would show the result is right?**
   This is the independent verifier. Name it: a second data source, a test
   that passes against the real system (not against a mock that reflects
   your own understanding), a reproducible calculation someone else can run,
   a benchmark, a canary deploy, a domain-expert heuristic you can check
   against. "I'll double-check my own work" doesn't count.

**Step 3 — Execute the task under that lens.**
Now do the actual work — write the code, build the design, run the analysis —
with the four answers shaping what you do:
- Replace the digested input from answer 2 with the raw source it names, or
  state plainly what proxy you're using and why.
- Use the method and tools from answer 3. If the session doesn't have a tool
  you named, either grab it (install, write the helper, pull the library) or
  say what you'd need from the user to do so.
- Produce or at least name the verifier from answer 4 alongside the output.
  A deep code change ships with a test that would catch the regression. A
  deep analysis ships with the second-source check that would falsify it.

**Step 4 — When the deeper version would change what the user asked for,
pause.**
If any of the four answers would materially change the scope — pulling raw
data from a system the user hasn't authorized, bringing in a tool with a
non-trivial install, taking much longer than the original task would —
stop after step 2 and surface the delta in one sentence. Don't pivot
silently. Default to proceeding when the answers fit inside the task as
asked.

## Style notes

- Keep each of the four answers to one to three sentences. This is a lens,
  not an essay.
- Name real tools and real professions. "An expert would" and "best
  practices" are tells that you haven't done the thinking.
- If the field is genuinely wide — "write me a product plan" could be shaped
  by product management, operations research, sales, user research — say so
  in answer 1 and pick the one discipline you'll execute against. Don't try
  to cover all of them.
- If one of the four questions genuinely doesn't apply, say so and explain
  why in one line. Don't force a bad answer.
- The four answers are not deliverables in themselves. Produce the actual
  work — the deeper code, the deeper design, the deeper analysis — after.

## When the task can't be made deeper

Sometimes the honest answer is "your task is already at the depth it
supports." Say that. Say what would need to change — more raw data access,
a longer time budget, a different scope — for a deeper version to exist.
Don't manufacture depth that isn't there.

## Source

Felix Rieseberg, "How to be more ambitious: a tutorial for humans with
models."
https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/

The four-question frame is paraphrased from his Depth meta-prompt. The
"deeper, not bigger" framing is his.
