---
description: "Create a new DeepTwin vault in this project"
argument-hint: "[twin-name] e.g. writing-voice"
allowed-tools: ["Bash", "Read", "Write", "AskUserQuestion", "Glob"]
---

# Create a twin

Set up one DeepTwin vault under `.deeptwin/` in the current project.

## Before anything

Check whether `.deeptwin/` already holds twins (`ls .deeptwin/ 2>/dev/null`). If the twin the user
named exists, stop and say so — silently overwriting a vault destroys judgment history that cannot
be recovered.

## Step 1 — name and scope

If `$ARGUMENTS` gives a name, use it. Otherwise ask.

A twin covers **one kind of judgment**, not one project. Split by the kind of decision:
`writing-voice`, `code-review`, `api-design`, `design-critique`. If the user proposes something
that spans several kinds ("my whole style"), push back once with the reason: attention spreads
thin across a large vault, and edits in one area start corrupting another. Then follow their call.

Ask for the scope in one sentence — what decisions this twin rules on, and what it does not. Write
their answer down as given rather than polishing it; the scope line is what the judgment agent
uses to refuse out-of-scope questions.

## Step 2 — create the vault

Copy the template and fill placeholders:

```bash
mkdir -p .deeptwin/<name>
cp -R "${CLAUDE_PLUGIN_ROOT}/templates/vault/." .deeptwin/<name>/
```

Then replace in every copied file: `TWIN_NAME` → the name, `TWIN_SCOPE` → the scope sentence,
`TWIN_DATE` → today. Leave `_TEMPLATE.md` files intact — they are the schema, not content.

## Step 3 — make sure it is versioned

The vault must be committed. Check the project `.gitignore` does not exclude `.deeptwin/`, and say
plainly if it does. Version history *is* the record of how the person's standards moved; an
ignored vault throws that away.

If the project has no git repository, say so — the twin still works, but `/deeptwin:mine` will
have only transcripts and no diffs to learn from.

## Step 4 — hand off

Report the path, then name the next step:

- `/deeptwin:mine` if the project has history worth mining. Say roughly what is available — count
  the transcripts and commits rather than guessing.
- `/deeptwin:absorb` to start recording from here on, if there is little history.

Do not offer to invent starter principles. A principle with no case behind it is exactly the thing
this design exists to prevent.
