---
name: ui
description: "Load the one design guide that fits before changing anything a user sees: a web page or component, an Apple-platform screen, or an Expo or React Native screen. Use before UI code, mockups, styling, layout or animation work, and for design or polish requests."
---

# UI

The design guides live in `~/.agents/library/<name>/SKILL.md`. They are not in your skill list. Read them by path.

## 1. Find the kind of work

Judge by the files you will change, not by the repo's root. One repo can hold several kinds.

| Kind | Signs | Base guide |
| --- | --- | --- |
| Expo | the nearest `package.json` depends on `expo` or `react-native` | `animate-expo` |
| Apple | Swift or Objective-C that imports SwiftUI, UIKit or AppKit, or an `.xcodeproj` app | `apple` |
| Web | HTML, CSS, React, Vue, Svelte and the like, also inside Electron or Tauri | `make-interfaces-feel-better` |

An `ios/` folder inside an Expo app is still Expo unless you are editing its Swift. Code with no screen is not UI work. For any other kind, such as native Android or Qt, say that no guide covers it and carry on.

## 2. Read the guide

For web work, a task about one of these topics takes that guide in place of the base guide:

| Task | Guide |
| --- | --- |
| adding or changing an animation | `animate` |
| drag, swipe, sheets | `gestures` |
| several things moving together | `choreograph` |
| janky or slow motion | `animation-performance` |
| feeling native on a phone | `mobile-native` |
| Apple-like, fluid or physical motion | `apple-design` |
| Sonner toasts | `ask-sonner` |

Apple work always takes `apple`, and Expo work always takes `animate-expo`.

Read that guide's `SKILL.md` and follow it, including the files it points to, resolved from its own folder. Read no other guide. Add one only when the task grows into a second topic. When a guide names another skill, that skill is in the library too, under the same ask rules as below. If the file is missing, say which path you tried.

Then say one line, such as: "Loaded `apple` (Apple)."

For a new screen, you may look for reference screens with the Mobbin tools, when they are connected.

## 3. Ask before these

Offer one only when its condition holds. Ask yes or no and say which you recommend, with a reason. Offer `impeccable` before you design or build anything, and wait for the answer. The others can wait until the change works. Put several offers in one question call, or in your reply when you have no question tool. Do not ask again if the user named the skill or a running skill called it.

| Guide | Offer when | Kinds |
| --- | --- | --- |
| `impeccable` | a new screen or a redesign, never a small change | all |
| `fix-layout-shift` | content loads late or the page jumps | web |
| `break-ui` | new UI shows data it does not control | web |
| `interrupt-ui` | dialogs, menus or drawers animate | web |
| `improve-animations` | the user wants the motion across the app looked at | web, Expo |
| `review-animations` | animation code was written or changed | web, Expo |
| `find-animation-opportunities` | the UI has state changes with no motion | web, Expo |
| `remove-animations` | the UI feels slow or busy from motion | web, Expo |

After each answer, add one line to `~/.agents/skill-answers.log`:

```
2026-01-31 | project-folder-name | break-ui | yes | no
```

The fields are date, project, skill, what you recommended and what the user answered. If nobody can answer, as in a subagent, skip the skill and say that you did.

These four load only when the user names them: `emil-design-eng`, `pick-ui-library`, `learn-taste`, `animation-vocabulary`.

### impeccable without its agents

The `impeccable-*` agents are not installed. Where `impeccable` says to spawn one, start a general subagent and tell it to follow `~/.agents/library/impeccable/reference/degraded/<role>.md`, where `<role>` is the agent's name without the prefix, such as `finish-reviewer`. Use that file, not the ones in `impeccable/agents/`. It opens with a note for running the role inline. Tell the subagent to skip that note, do only the role and hand back the result. Do not install its hooks or agents, and do not update it.

## 4. Before you say done

For web work, run this once on the UI files you changed:

```bash
~/.agents/library/impeccable/scripts/impeccable detect <files>
```

Fix what it finds, or say why not. Skip it if `impeccable` already ran the detector in this task. It reads web markup only, so say it was skipped for Apple and Expo work.
