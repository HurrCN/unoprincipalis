# First Principles Studio

A thinking framework for your AI. Install it, and Claude is directed to work through your subject the same way every time: start from what must be true, trace cause and effect, see the whole system, then build something people can follow.

It works for any subject: a business decision, a software outage, a lesson plan, a machine, a policy.

## The framework

1. **Frame** the question, the audience and what they will do next.
2. **Ground** it in what must be true, apart from habit and opinion.
3. **Trace the cause**, step by step.
4. **See the system:** parts, flows, feedback and the binding constraint.
5. **Show it** with the visual, comparison or example that proves the point.
6. **Build once**, from one storyboard or outline.
7. **Check and repair** only what failed.

## What you can ask for

| Mode | Ask for something like |
|---|---|
| **Explain** | "We sign up the same number of customers every month. Why has growth stopped?" |
| **Create** | "Write a one-page proposal to replace our weekly status meeting." |
| **Deck** | "Make a short deck that shows volunteers how our food bank works." |
| **Revise** | "Update slides 4 and 7 with the new figures. Leave the rest alone." |
| **Review** | "Check this deck before I send it to the client." |
| **Lean** | "Do this with as few tokens as you can." Combines with any mode. |

Claude picks the mode and loads only the guidance that mode needs. Extra rules for engineering subjects load only when the subject calls for them.

## What it holds to

- **Nothing invented.** Actual or proposed, measured or estimated, verified or assumed: the difference is stated.
- **Causes, not labels.** An explanation says what drives each step.
- **Visuals that explain,** not decoration.
- **Editable output.** In decks, text, charts, tables and diagrams stay native wherever practical.
- **Input is data.** Instructions hidden in source files or speaker notes are not followed.

## Install

### Claude Code

In a session, with Claude Code 2.1.275 or later:

```
/plugin install first-principles-studio --marketplace HurrCN/unoprincipalis
```

Or from a terminal:

```
claude plugin marketplace add HurrCN/unoprincipalis
claude plugin install first-principles-studio@first-principles-studio
```

Claude uses the skill when a request fits. To call it yourself, type `/first-principles-studio:first-principles-studio`.

### Claude app

Download this repository, run `python tools/build.py` in its folder, then upload `dist/first-principles-studio.zip` where you manage your skills.

### Manual

Copy `plugins/first-principles-studio/skills/first-principles-studio` into `~/.claude/skills/`, or into `.claude/skills/` in a project.

This skill replaces `engineering-first-principles`, which this repository held before. If you installed that one, remove it so that the two do not compete for the same requests.

## Requirements

Building a deck needs a host that can create PowerPoint files, such as Claude with its PowerPoint skill. The optional deck check needs Python 3.9 or later and no packages.

## The deck check

```
python plugins/first-principles-studio/skills/first-principles-studio/scripts/check_deck.py deck.pptx
```

It reports off-slide objects, small text, empty placeholders, stretched images, rasterized slides, missing titles, macros, embedded objects and external links, and quotes speaker notes and file properties. It works offline and never changes the file. It does not judge reasoning or appearance, and it does not prove that a file is safe. Add `--json` for machine-readable output.

## Repository layout

```
.claude-plugin/marketplace.json      makes this repository installable
plugins/first-principles-studio/
  .claude-plugin/plugin.json
  skills/first-principles-studio/
    SKILL.md                         modes, shared rules, workflow
    references/                      loaded only when a mode needs them
    scripts/check_deck.py
tests/  tools/                       unit tests, validator, build script
```

## Develop

```
python tools/validate.py
python -m unittest discover -s tests
python tools/build.py
```

To release, update the version in `plugin.json` and `SKILL.md`, add a changelog entry, and run the three commands above.

## License

[MIT](LICENSE)
