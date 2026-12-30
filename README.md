<img src="assets/branding/ys-academy-crest.png" width="95" alt="YS Academy">

# YS Academy Anime
**Student Edition 1.1 · Yusuf Suhair**

Plan an original anime scene, turn it into a shot list and write a generation prompt with **Claude Code** or **Codex**. The first exercise takes a single sentence and needs no video software or generation credits.

## Inside v1.1

- 18 sound effects and ambience clips, plus four 24-second instrumental cues
- Four fonts and [styled subtitle examples](assets/previews/subtitles.png)
- Four transparent animated overlays and four [editing presets](assets/presets/edits.json)
- Two editable SVG covers for landscape and portrait releases

[Open the production guide](references/assets.md) · [Check asset sources and licenses](assets/manifest.csv)

<img src="assets/previews/thumbnail.png" width="56%" alt="Landscape kite thumbnail"> <img src="assets/previews/social.png" width="18%" alt="Portrait kite cover">

## Quick start

Install [Node.js](https://nodejs.org/) and [Git](https://git-scm.com/downloads), then run the command for your tool in a terminal. No GitHub account or invitation is required. The [student license](LICENSE.md) covers use by enrolled students.

### Claude Code

```sh
npx skills add yusufsuhair/ys-anime -a claude-code -g -y
```

Open a fresh Claude Code session in your project and type the following as your first message.

```text
/ys-anime plan A kite racer sacrifices her lead to save a rival's broken kite. Give me 15 seconds, no dialogue, and a visible decision. Explain the plan in Malay.
```

### Codex

```sh
npx skills add yusufsuhair/ys-anime -a codex -g -y
```

Start a new Codex conversation in your project and try the same scene.

```text
$ys-anime plan A kite racer sacrifices her lead to save a rival's broken kite. Give me 15 seconds, no dialogue, and a visible decision. Explain the plan in Malay.
```

Both commands install for your user account. To install in just one project, open its directory and replace `-g` with `-p`. If the skill is missing, restart your tool.

Already installed v1.0? Back up any local edits and rerun the same install command for your tool. The complete kit takes about 56 MB. Try `/ys-anime assets Pick a subtitle preset and two sounds for a quiet rooftop scene.` In Codex use `$ys-anime`.

## Manual ZIP installation

If you prefer to install manually, [download the ZIP](https://github.com/yusufsuhair/ys-anime/archive/refs/heads/main.zip). Extract it and rename the folder containing `SKILL.md` to `ys-anime`. Place it at the path for your tool, creating parent folders as needed. Back up any customized copy first.

| Tool | macOS, Linux or WSL | Windows |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/ys-anime/` | `%USERPROFILE%\.claude\skills\ys-anime\` |
| Codex | `~/.agents/skills/ys-anime/` | `%USERPROFILE%\.agents\skills\ys-anime\` |

Check that `SKILL.md` sits directly inside `ys-anime`. Restart your tool and try the matching prompt above.

## Finish the kite scene

Continue in the same conversation. Use `/ys-anime` in Claude Code and `$ys-anime` in Codex, including when adapting the linked examples.

1. **Storyboard** — Ask for the moment the red line catches the broken spar. Keep it readable on a phone.
2. **Prompt** — Ask for one Simplified Chinese generation prompt with the camera choices explained in English.
3. **Compare** — Read [The Red Thread](examples/first-episode.md). If you generate the clip in your own tool, provide it for review.
4. **Audit** — Ask “When does the rescue become clear? Give timestamps and one fix. Leave my file unchanged.”

**Success test** — Show the clip muted to a friend. Ask who won, who chose to lose and why. If the answers differ from your intent, revise the moment where the information was lost.

## Continue practicing

- [Action and spatial logic](examples/duel.md) · [Dialogue and acting](examples/emotional-scene.md)
- [Command menu](SKILL.md) · [Optional Python and FFmpeg checks](references/review.md)
- [Attribution artwork](assets/branding/README.md) · [Student license](LICENSE.md)

The package contains instructions, exercises, blank records, credit artwork and two local checkers and a preview renderer. Use your own editor, accounts and cleared media. No automatic generation or publishing is included.

© 2026 Yusuf Suhair · YS Academy
