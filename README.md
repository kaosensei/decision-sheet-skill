# decision-sheet

A Claude Code skill that turns a batch of open decisions into one visual page. You click to choose. Claude reads your choices back and asks the next round.

![One decision on a sheet: two options side by side, each with pros, cons and impact. Option A has the "recommended" badge.](docs/screenshot.png)

## Why

When Claude has 12 questions for you, a chat reply is a poor interface:

- You must type each answer and match it to a question number.
- Long paragraphs hide the difference between the options.
- Your answers stay in the chat. Claude cannot use them in the next session.

A decision sheet gives each question one card:

- **A picture first.** A context diagram, a screenshot of the current screen, or an example from research.
- **Options side by side.** Each option shows concrete pros, cons and impact. One option has the "recommended" badge.
- **Click to choose.** Write a note only when you disagree. One button accepts all other recommendations.
- **Saved answers.** Each choice goes to the artifact database. Claude reads the choices with `db_list`. You do not repeat them.

## How it finds the questions

The questioning method comes from the [grilling](https://github.com/mattpocock/skills) skill by Matt Pocock:

1. Map the decisions as a tree. Some decisions depend on other decisions.
2. Each round asks only the questions whose prerequisites are already settled.
3. Claude finds facts itself. Only decisions go to you.
4. After you answer, Claude recalculates the tree and adds the next round to the same sheet. The session ends when no open question is left.

grilling asks in plain text. decision-sheet asks with the same method on a visual page.

## Install

```bash
git clone https://github.com/kaosensei/decision-sheet-skill ~/.claude/skills/decision-sheet
```

Then ask Claude Code to "make a decision sheet", or give it a plan with many open decisions.

## Requirements

- **claude-artifacts MCP server** (`publish_files`, `declare_capabilities`, `db_list`). Without it, choices stay only in your browser and Claude cannot read them.
- A browser automation tool (for example, agent-browser) to take screenshots.
- Python 3 to run `scripts/build.py`.

## Files

| Path | Purpose |
|---|---|
| `SKILL.md` | The instructions Claude follows |
| `assets/template.html` | The page layout. Change the look here, not in `sheet.json` |
| `scripts/build.py` | Checks `sheet.json` and builds `index.html` |
| `examples/rbac/` | A real decision sheet: `sheet.json`, images, and the built page |

The skill text and the page are in Traditional Chinese. Claude writes the questions in your language.

## Credits

The question method (decision tree, frontier rounds, "facts are Claude's job, decisions are yours") comes from [grilling](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) by Matt Pocock, MIT License.

## License

MIT
