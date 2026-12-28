# 22 · Sector GP Unity Kit

From my video about the F1 game I built for my laptop with AI (Rushi Shukla, [@rushi-shukla-ai](https://www.youtube.com/@rushi-shukla-ai)):
20 drivers, 10 teams, 24 circuits, and damage that changes how the car drives.

This is the whole Unity project, so you can build the game on your own PC and then change anything you like.

## Download

**[Sector-GP-Unity-Rebuild-Kit.zip](https://github.com/shuklaRushi52/free-ai-resources/releases/download/sector-gp-unity-v4/Sector-GP-Unity-Rebuild-Kit.zip)** (87 MB). The download starts when you click it.

| In the zip | What it is |
|---|---|
| `UnityProject/` | The full editable game: code, cars, tracks and materials |
| `THREE-PROMPTS.md` | The three prompts for Claude Code or Codex ([read them here](THREE-PROMPTS.md)) |
| `START-HERE.md` and `BUILD-CHECKS.md` | Setup, build steps and the built-in tests |
| `README.md` | How to play, with every keyboard and controller button |
| `Credits/` | Who made the photos, track data, textures and fonts |

## Start in 3 steps

1. **Install Unity.** Get Unity Hub on a Windows PC, then add **Unity 6000.7.1f1** with Windows build support.
2. **Unzip the kit** into a folder with a short path, such as `C:\SectorGP`, and open that folder in Claude Code or Codex.
3. **Paste the three prompts** from [THREE-PROMPTS.md](THREE-PROMPTS.md), one at a time, in the same chat. The first one gets you a car on track at Monza.

There is no ready-made .exe in the zip: the first prompt builds it for you.

## Your first race

Choose **Grand Prix**, then Monza, and press Enter. Hold **W** when the lights go out and steer with **A** and **D**.
Press **C** to change the camera and **P** to stop the race and look at your damage.

## Good to know

- **Tested on 26 Dec 2026** on Windows 11 with an RTX 3050 laptop: the project was built from a clean copy, and all 24 circuits loaded and passed the built-in checks. The controller checks used simulated input.
- To check your download, compare it with [SHA256SUMS.txt](SHA256SUMS.txt).
- An independent fan project, not affiliated with Formula 1, its teams or Unity.
