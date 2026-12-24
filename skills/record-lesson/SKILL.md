---
name: record-lesson
description: Save a specific, reusable lesson from the work just done to knowledge/learned/, so later sessions don't rediscover it. Use at the end of a task that brought a surprise, took longer than expected, or showed a tool behaving in a non-obvious way, when wrapping up a session and noting anything non-obvious, or when the user asks to remember or write down what was learned. Not for task summaries, user memory or preferences outside the repo, or changing a skill or AGENTS.md.
license: MIT
metadata:
  owner-agent: make-ai-agents
  goal: Turn each surprise into knowledge the next session starts with (P-009, Hansei and Yokoten).
---

# Record a lesson

## 1. Decide whether there is a lesson

A lesson is specific and reusable: a surprise, a tool's non-obvious behaviour, a check that misled, a user preference that changes how work is done. "The task went well" is not one, and neither is a restatement of what was done. If there is none, write nothing and say so in one sentence.

Done when: you can state the lesson in one sentence that would change what a later agent does.

## 2. Check it isn't already known

Search `knowledge/learned/` (and the skill or doc it concerns) for the same lesson. If it is there, add the new evidence to that file instead of writing a second one. If it contradicts what is there, say so and update the old file.

Done when: you know whether this is a new file or an update.

## 3. Write it

New file: `knowledge/learned/YYYY-MM-DD-<short-slug>.md`, dated today, in the format of the newest files there:

```markdown
---
name: <the lesson, as a short title>
observed_in: <ticket, task or session it came from>
confidence: low | med | high
---

# Lesson: <one line>

**Trigger:** <when a later agent should remember this>

- <evidence: what happened, with numbers or names where you have them>

**Suggested rule:** <what to do differently>
```

Write only what you saw. Use `low` confidence for a single observation. Leave out secrets, personal data and anything from a private repo.

Done when: the file exists and reads correctly to someone who wasn't there.

## 4. Tell the user

End your reply with "Worth noting: <the lesson>" and the file path. If the lesson means a skill or `AGENTS.md` should change, suggest the change; don't make it unasked. Committing the file follows the user's usual wishes for the task.
