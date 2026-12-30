<img src="assets/branding/ys-academy-crest.png" width="95" alt="YS Academy">

# YS Academy Anime
**Student Edition 1.0 · Yusuf Suhair**

Direct your first 15-second scene. You can start with a sentence and use the planning tools without video software or generation credits.

## Install in Codex with npx

Install Node.js and Git first. For this private repository, accept your GitHub invitation and sign in with the invited account. If using GitHub CLI, run `gh auth login` and select HTTPS with Git authentication.

```sh
npx skills add yusufsuhair/ys-anime -a codex -g -y
```

This installs the skill for your user account. For a single project, open its directory and replace `-g` with `-p`. Restart Codex, open a fresh conversation and try the first exercise below. If you see “Repository not found”, check access to this repository in GitHub and verify Git is using the same account.

## Manual ZIP installation

Choose one installation method. If you downloaded the source from GitHub, rename the extracted `ys-anime-main` folder to `ys-anime` before copying it.


1. Extract the ZIP. Find the folder named `ys-anime` containing `SKILL.md`.
2. Copy that folder into your personal skills directory. Create the directories if missing. If you already have a customized copy, back it up first.
   - **macOS** — In Finder press Shift + Command + G and open `~/.agents/skills/`.
   - **Windows** — In File Explorer enter `%USERPROFILE%\.agents\skills\`. When using Codex inside WSL, use the Linux home directory `~/.agents/skills/` instead.
3. Confirm the final path ends in `.agents/skills/ys-anime/SKILL.md`. Restart Codex and open a fresh conversation in your own project folder. Type `$ys-anime` and select the skill. If missing, check that the folder is not nested twice.

## First exercise

Paste this into Codex.

> $ys-anime plan A kite racer sacrifices her lead to save a rival's broken kite. Give me 15 seconds, no dialogue, and a visible decision. Explain the plan in Malay.

Then try these follow-ups in the same conversation.

1. `$ys-anime storyboard Show the moment the red line catches the broken spar. Keep it readable on a phone.`
2. `$ys-anime prompt Write one Simplified Chinese prompt for that scene. Explain the camera choices in English.`
3. Compare with [The Red Thread](examples/first-episode.md). Generate manually in your own tool if desired. Attach the result before the next step.
4. `$ys-anime audit Watch my clip. Where does the rescue become clear? Give timestamps and one fix. Leave my file unchanged.`

**Success test** — Show the clip muted to a friend. Ask who won, who chose to lose and why. If the answers differ from your intent, revise the moment where the information was lost.

## Continue practicing

- [Action and spatial logic](examples/duel.md) · [Dialogue and acting](examples/emotional-scene.md)
- [Command menu](SKILL.md) · [Optional Python and FFmpeg checks](references/review.md)
- [Attribution artwork](assets/branding/README.md) · [Student license](LICENSE.md)

The package contains instructions, exercises, blank records, credit artwork and two local checkers. Use your own editor, accounts and cleared media. No automatic generation or publishing is included.

© 2026 Yusuf Suhair · YS Academy
