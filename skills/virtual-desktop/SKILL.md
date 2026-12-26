---
name: virtual-desktop
description: "Run GUI work away from the user's real screen. Use before launching a windowed app, taking a screenshot, driving input or checking a UI on a Linux or macOS desktop, and before running a test compositor."
---

# Virtual desktop

GUI work happens in an isolated session, never on the user's real one.

## Rules

- **Never use the user's real screen, lock state or power settings.** If the user wants their screen to stay unlocked, that is theirs to change. Never change it unasked.
- **Close only programs you started.** Stop them by the PID you recorded, or let a `timeout` end the session.
- **No screen first.** Use a CLI, a test API or a unit test when one answers the question. For browser checks, follow T3's own rules.

## Pick your platform

Check `uname -s`, then read the one file and follow it:

- `Linux`: [linux.md](linux.md), a private KWin session on KDE Plasma Wayland.
- `Darwin`: [macos.md](macos.md), the iOS Simulator or a macOS VM.

No route for your platform or desktop means you stop and tell the user. The real screen is never the fallback.
