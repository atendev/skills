# macOS

**Untested.** Nothing here has run on a Mac. Check each command with `xcrun simctl help <subcommand>` or `tart <subcommand> --help` before relying on it, and tell the user what differed.

macOS has no private desktop session to start on the user's account. Anything opened there, and `screencapture` run there, uses the real screen. Use one of these two routes.

## iOS, iPadOS, watchOS, tvOS or visionOS app: Simulator

`simctl` drives a simulated device without the Simulator app's window. Do not run `open -a Simulator`. Use a device you create, so the user's own simulators are left alone.

```bash
xcrun simctl list devicetypes
xcrun simctl list runtimes
udid=$(xcrun simctl create agent-test <devicetype-id> <runtime-id>)
xcrun simctl boot "$udid"
xcrun simctl bootstatus "$udid"
xcrun simctl install "$udid" <path-to.app>
xcrun simctl launch "$udid" <bundle-id>
xcrun simctl io "$udid" screenshot shot.png
xcrun simctl shutdown "$udid"
xcrun simctl delete "$udid"
```

Sources: Apple's [command line guide](https://developer.apple.com/documentation/xcode/interacting-with-devices-using-the-command-line) starts simulated devices with `simctl` and points to `xcrun simctl help`. WWDC19 session 418 and [NSHipster](https://nshipster.com/simctl/) cover `list`, `boot`, `io screenshot`, `shutdown` and `delete`, and WWDC19 names `create`, `install` and `launch`.

Untested: every command. No source read gives the argument order of `create`, `install` or `launch`, or mentions `bootstatus`; those come from memory. That `boot` opens no window is inferred from the sources, not stated by them.

## Mac app: a macOS VM with Tart

[Tart](https://tart.run/quick-start/), the source for these commands, runs a macOS guest on Apple silicon. Installing it (`brew install openai/tools/tart`) and pulling an image (tens of GB) need the user's yes first.

```bash
tart clone ghcr.io/cirruslabs/macos-tahoe-base:latest agent-test
tart run agent-test --no-graphics &    # no window on the host
ssh admin@"$(tart ip agent-test --wait 120)"    # image default password: admin
# build or copy the app into the guest, then run `open <app>` and `screencapture -x shot.png` there
tart stop agent-test
tart delete agent-test
```

Untested: every command, and whether `open` and `screencapture` work over SSH. macOS may require Screen Recording permission or a logged-in graphical session inside the guest. If they fail, run `tart run agent-test --vnc-experimental --no-graphics` and drive the guest over the VNC address it prints.

Stop and delete only the VM and simulator you created.
