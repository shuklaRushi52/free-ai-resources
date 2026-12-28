# Rebuild Sector GP Unity 4.0 in three prompts

From @rushi-shukla-ai. Use these in a fresh Codex or Claude Code session on Windows. Put the supplied **Sector-GP-Unity-Rebuild-Kit.zip** in an empty workspace. Have **Unity Hub and Unity 6000.7.1f1** with Windows x64 build support installed and activated. The project already includes the finished cars, tracks, materials and code. Blender is optional for editing models later. To reproduce the version shown, keep the packaged art, settings and source intact.

Use the prompts one at a time in the same conversation. The milestones below reveal more of the same Unity build as you test it.

## 1 · Get one car on track

```text
Rebuild Sector GP Unity 4.0 from the provided Sector-GP-Unity-Rebuild-Kit.zip in this Windows workspace. You have no prior chat context. Extract it into a new folder with a short local path. Read START-HERE.md and BUILD-CHECKS.md, verify FILES.sha256, then find UnityProject/ProjectSettings/ProjectVersion.txt. Use that exact editor (6000.7.1f1), the existing package lock and the baked assets. Confirm Unity can build Windows x64 and flag any missing installation or activation before proceeding.

Build the Windows player with the included SectorBuild.Windows method. Report the elapsed time from extraction to build, any errors and the output path. Open Grand Prix at Monza and verify one car accelerates, brakes, turns, changes camera and returns to the menu. Use keyboard or the included simulated input checks. If testing a physical controller, name the device and only mark it verified after an actual steering and braking test. Leave me with one playable race and the build log.
```

## 2 · Show the whole grid and the racing features

```text
Continue from that same Windows player. Verify the rest of the supplied 2025 season rather than generating replacement cars or tracks. Check that both driver seats work on every team, the fleet matches the race menu, all 24 circuit entries load, and the editable project retains the supplied data. In the garage verify Tab or the mapped controller button flips to the corresponding real race photo.

Set up a dry Grand Prix at Monza and a wet run at Silverstone. Where the conditions permit, show the rear wing opening with DRS. Check qualifying, a pit request, the handling aid, the rival difficulty options, and the chase, cockpit, T-cam and front-wing views. Use the included automated test options and release notes to verify conditions. Save a screenshot or log for each confirmed feature and tell me which visible milestone can be shown on screen. Keep the shipped gameplay settings.
```

## 3 · Crash it, prove the result and package it

```text
Use the included collision checks to demonstrate a small contact, a puncture and a retirement in Sector GP Unity 4.0. Confirm a hit affects the area that touched. A puncture should reduce pace and cause steering pull. The suspension-failure test should show power cut, a stop, and DNF after attempted throttle and recovery. Use P or the mapped stick button to inspect damage. Verify actual results before describing them and retain the logs.

From a fresh path, run the existing player checks with -testInput -teams -collisions -career -tour as documented in BUILD-CHECKS.md. Report pass status and elapsed time. Package the built Windows folder with its matching PLAY.cmd, credits, and quick-start instructions. Include everything the game needs alongside its .exe. Extract the archive and check the launcher path and payload hashes. Give me the playable ZIP, its SHA-256 and a short report that lists which controller checks were simulated. Leave the original input archive intact.
```
