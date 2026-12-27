# macOS

The Tart route was tried on a Mac mini (macOS 27.3.1, 2026-12-27). The Simulator route is **untested**: check each command with `xcrun simctl help <subcommand>` before relying on it, and tell the user what differed.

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

[Tart](https://tart.run/quick-start/) runs a macOS guest on Apple silicon. Installing it and pulling an image (27 GB download, 33 GB on disk) need the user's yes first.

```bash
brew trust --formula openai/tools/softnet    # a Tart dependency; brew refuses it untrusted
brew install openai/tools/tart
tart clone ghcr.io/cirruslabs/macos-tahoe-base:latest agent-test
tart run agent-test --no-graphics > tart-run.log 2>&1 &    # no window on the host
tart ip agent-test --wait 120    # returns once the guest is up
tart exec agent-test sh -c 'screencapture -x shot.png && ls -l shot.png'    # no password
tart stop agent-test
tart delete agent-test
```

`tart exec` runs a command in the guest without a password, and `screencapture` works through it. SSH (`admin`, password `admin`) also works but asks for the password.

Untested: starting an app through `tart exec`, and copying files out of the guest with it (`tart exec agent-test cat shot.png > shot.png`). `open -a TextEdit` followed by `screencapture` worked over SSH.

Stop and delete only the VM and simulator you created.
