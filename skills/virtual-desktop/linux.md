# Linux: private KWin session

Tested on KWin 6.8 (Plasma Wayland).

## Recipe

Set `VD` to a fresh folder in your scratch directory. Put the app under test and its checks in `task.sh`.

```bash
VD=<scratch>/vd; mkdir -p "$VD"/{config,data,cache,state}
cat > "$VD/task.sh" <<'TASK'
#!/bin/sh
# Runs inside the virtual session: WAYLAND_DISPLAY, DISPLAY and the private bus are set.
dbus-update-activation-environment WAYLAND_DISPLAY DISPLAY XDG_CURRENT_DESKTOP  # keep this first
konsole &                              # or the app under test
sleep 5
spectacle -b -n -f -o "$OUT/shot.png"  # full capture of the virtual output
TASK
chmod +x "$VD/task.sh"
SOCK="wl-agent-$$"; echo "vd=$VD socket=$SOCK start=$(date '+%F %T')"   # note these for later
env -u WAYLAND_DISPLAY -u DISPLAY -u KDE_FULL_SESSION \
  XDG_CONFIG_HOME="$VD/config" XDG_DATA_HOME="$VD/data" XDG_CACHE_HOME="$VD/cache" \
  XDG_STATE_HOME="$VD/state" OUT="$VD" \
  timeout -k 5 60 dbus-run-session -- kwin_wayland --virtual --socket "$SOCK" \
  --width 1920 --height 1080 --no-lockscreen --xwayland "$VD/task.sh"
```

KWin does not exit when `task.sh` ends, so the command returns when `timeout` fires, with status 124. Set the limit to fit the work.

Then read `shot.png` in that folder with your image reader.

## Isolation

- **A test compositor always runs under `dbus-run-session` with its own `XDG_CONFIG_HOME`.** A KWin on the user's session bus, nested or headless, joins the real shortcut service and disables every global shortcut when it exits. The private config also keeps the user's shortcuts, tiling scripts and themes out.
- Keep the `dbus-update-activation-environment` line. Without it, services the private bus starts, such as the desktop portal, find no display and crash, and the user gets the crash reports.
- Keep the real `XDG_RUNTIME_DIR` for the socket. The socket name must be your own, never `wayland-0` or `wayland-1`.
- **Never `pkill kwin`**: it hits the user's real compositor.
- **Never `kill $PPID` or any parent PID from `task.sh`.** KWin hands the script off, so its parent is the user's `systemd --user`, and killing that logs out the whole real session. Let `timeout` end the session, or kill the one `kwin_wayland` that `pgrep -af "socket <socket>"` shows.

## Input

- **Never use `ydotool` or anything else that writes to `/dev/uinput`.** It is system-wide and types into the user's real desktop.
- `xdotool` is safe only for X11 windows on the virtual session's own `DISPLAY`, from inside `task.sh`.
- Prefer driving the app through its CLI, a test API or its D-Bus on the private bus.

## Cleanup

Every run ends with these checks. `<vd>`, `<socket>` and `<start>` are what the recipe printed, since a later shell call does not keep its variables.

```bash
pgrep -a kwin    # only the user's own compositor is left
grep -lsz "^OUT=<vd>$" /proc/[0-9]*/environ    # prints nothing
coredumpctl list --since "<start>"             # nothing crashed during your session
```

A PID from the `grep` belongs to your session: kill that PID.

If the user's global shortcuts stop working, mark each one present again instead of restarting KWin:

```bash
busctl --user call org.kde.kglobalaccel /kglobalaccel org.kde.KGlobalAccel \
  setShortcut asaiu 4 kwin "<action>" KWin "<action>" 0 2
```
