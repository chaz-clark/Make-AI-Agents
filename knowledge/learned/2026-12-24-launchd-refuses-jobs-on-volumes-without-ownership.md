---
name: launchd won't load a job file from a volume mounted with ownership off
observed_in: "#54, installing the monthly doc refresh on a Mac whose home folder is on an external USB drive"
confidence: high
source: "observed: launchctl bootstrap error 5 for a plist in ~/Library/LaunchAgents on that drive; the same plist loaded from /private/tmp and from /Library/LaunchAgents"
---

# Lesson: a home folder on a drive with "Owners: Disabled" breaks user LaunchAgents

**Trigger:** installing a launchd job (a scheduled task) on a Mac, especially when `$HOME` is under `/Volumes/`.

- **Symptom:** `launchctl bootstrap gui/<uid> ~/Library/LaunchAgents/<job>.plist` fails with `Bootstrap failed: 5: Input/output error`, from the user's own Terminal too, and `plutil -lint` says the file is fine. Other agents in that folder silently never load.
- **Cause:** the volume is mounted with ownership off (`diskutil info <volume>` shows `Owners: Disabled`; `mount` shows `noowners`). launchd won't trust the owner of a job file there. It isn't a quarantine or provenance mark: the same file loaded from `/private/tmp`.
- **Fix used:** put the job file in `/Library/LaunchAgents` (system drive, `root:wheel`, needs sudo) and `launchctl bootstrap gui/<uid>` it. It still runs as the user and loads at every login. Turning ownership on for the volume (`sudo diskutil enableOwnership`) also works but changes how every file there is treated.
- **Test first:** bootstrap a do-nothing plist (`/usr/bin/true`) from the temp folder and from the target folder; if only the target fails, it's the location.

`scripts/monthly_refresh.py install` now detects this and prints the system-wide commands.
