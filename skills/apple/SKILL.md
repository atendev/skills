---
name: apple
description: "Apple design rules for iPhone, iPad, Mac, Apple Watch, Apple TV and Vision Pro screens."
disable-model-invocation: true
---

# Apple design

Rules from Apple's Human Interface Guidelines (HIG), read 2026-12-25. Use this for Apple platforms only, not Android or general web pages.

## How to use it

1. Name the target platforms, then read the files you need from the table below.
2. In native code (SwiftUI, UIKit, AppKit), use system components, text styles and named colors. They bring the right sizes, materials and accessibility behavior. Do not rebuild them with fixed numbers.
3. In web mockups and custom drawing, take numbers from these files. Read "Web mockups" first, and tell the user which values are your own estimates.
4. If Apple publishes no number for something, say so. Do not present a guess as a rule.
5. For anything not covered here, or when this file looks old, read the live page: `https://developer.apple.com/design/human-interface-guidelines/<topic>`. The page needs JavaScript. The same content is at `https://developer.apple.com/tutorials/data/design/human-interface-guidelines/<topic>.json`.

| Read | When |
| --- | --- |
| `references/type.md` | setting text sizes, weights or tracking |
| `references/colors.md` | choosing colors |
| `references/components.md` | using bars, search, sheets, alerts, menus or controls |
| `references/platforms.md` | building for iPad, Mac, Watch, TV or Vision Pro, or making icons |

## Target sizes

| Platform | Default | Minimum |
| --- | --- | --- |
| iOS, iPadOS | 44x44 pt | 28x28 pt |
| macOS | 28x28 pt | 20x20 pt |
| watchOS | 44x44 pt | 28x28 pt |
| tvOS | 66x66 pt | 56x56 pt |
| visionOS | 60x60 pt | 28x28 pt |

- Aim for the default. On touch screens a button's hit area should be at least 44x44 pt, and 60x60 pt in visionOS, even when it looks smaller.
- Leave about 12 pt of padding around controls with a visible background, and about 24 pt around the visible edges of controls without one.

## Text and contrast

| Platform | Default size | Smallest size |
| --- | --- | --- |
| iOS, iPadOS | 17 pt | 11 pt |
| macOS | 13 pt | 10 pt |
| watchOS | 16 pt | 12 pt |
| tvOS | 29 pt | 23 pt |
| visionOS | 17 pt | 12 pt |

| Text | Lowest contrast |
| --- | --- |
| Up to 17 pt | 4.5:1 |
| 18 pt and larger | 3:1 |
| Bold, any size | 3:1 |

For your own colors, especially on small text, aim for 7:1.

- Support Dynamic Type. At the large accessibility sizes, stack side-by-side content and do not clip text.
- Avoid thin weights at small sizes.
- Let text grow to at least 200%, or 140% on watchOS.
- Check light, dark, and Increase Contrast. If the normal colors miss these ratios, the Increase Contrast ones must meet them.

## Layout

- Keep content inside the system's safe areas and margins. Read them from the system (safe area, layout guides). Do not hard-code them per device.
- Decide layout by size class and window size, not by device model. Windows resize on iPad and Mac, and iPhone apps can be mirrored and resized.
- Backgrounds and scrolling content reach the edges, behind bars and sidebars.
- Put the most important content first, group related items, and show detail only when asked for.

## Liquid Glass and materials

Liquid Glass is Apple's current material for the layer of controls and navigation that floats above content.

- System bars, sidebars, sheets and controls get it automatically. Remove custom bar backgrounds that would hide it.
- Do not put it in the content layer. Sliders and toggles taking the effect while in use are the exception.
- Use it on few custom controls. Too much pulls attention from the content.
- Use the regular variant by default. Use the clear variant only over rich media. Over bright content, consider a 35% dark dimming layer under it.
- In the content layer, use standard materials (ultra-thin, thin, regular, thick). Thicker gives more contrast. Use vibrant colors for text on them.

## Accessibility and motion

- Label every control and image for VoiceOver. Support keyboard-only use.
- Give every gesture another way to do the same thing.
- Add motion only when it helps. Keep feedback short, let people interrupt it, and do not animate things used all the time.
- With Reduce Motion on, cut zooming, scaling and depth effects, reduce bounce, and replace sliding transitions with fades.
- Never make motion, sound or color the only signal. Add text, shape or haptics.
- Use the system haptic patterns for their documented meanings, and let people turn haptics off.
- Give audio and video captions or transcripts.
- Follow the system's light or dark setting. Do not add an appearance switch inside the app.
- Avoid controls that disappear on a timer. Confirm actions that are hard to undo.

## Web mockups

The HIG gives no values for iPhone or iPad bar heights, or for iPhone, iPad or Mac corner radii, blur strength, animation curves or per-device safe areas. The Mac menu bar is 24 pt high. Anything you write in CSS for these is an imitation.

- For exact shapes, use Apple's design files at `https://developer.apple.com/design/resources/`, or check in the Simulator.
- A usable iPhone frame is 402x874 pt. Leave about 62 pt at the top and 34 pt at the bottom. These are estimates, not HIG values.
- Imitate glass with `backdrop-filter: blur() saturate()` on floating bars only, and give it a solid fallback under `prefers-reduced-transparency`.
- Honor `prefers-reduced-motion`, `prefers-contrast` and `prefers-color-scheme`.
- Keep nested corners concentric: inner radius is the outer radius minus the padding.
- Use `-apple-system, system-ui` for the font and `tabular-nums` for changing numbers. Read the SF Symbols license before putting symbols on a website.

## Before you finish

Check target sizes, contrast in light and dark, the largest text size, Reduce Motion, Reduce Transparency, VoiceOver labels, and the smallest and largest window.
