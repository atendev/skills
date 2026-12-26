# Platforms and icons

From the HIG, read 2026-12-25.

## iOS

- Few controls on screen, with the main task first. Put frequent actions within easy reach.

## iPadOS

- Use the space: fewer full-screen and modal views.
- Support touch, keyboard, trackpad and Apple Pencil. Apps must work in resizable windows and keep window controls clear of toolbar items.

## macOS

- Every command is in the menu bar and common ones have shortcuts.
- Let people resize, hide and move windows. Do not build custom window chrome.
- Keep important controls off the bottom edge of windows and content away from the camera housing.
- Some Macs now have touch displays. Support standard touch gestures and let controls grow on touch, while keeping the pointer-sized layout. Controls shown on hover also need a way to appear by tap.

## watchOS

- Quick, single-screen tasks with shallow hierarchy. Support the Digital Crown.
- At most two or three controls side by side. Primary buttons span the width.
- Full-screen sheets, used rarely.

## tvOS

- Everything works with focus and the remote. Use the system focus effects and leave room for items to grow.
- Keep content 60 pt from the top and bottom and 80 pt from the sides.
- Grid spacing is 40 pt across and at least 100 pt down.
- The tab bar is 68 pt high, 46 pt from the top.

## visionOS

- Start with a window (1280x720 pt by default) on its glass background. There is no separate dark mode.
- Keep content in the field of view, support indirect gestures, and avoid head-locked content.
- Be gentle with motion, especially at the edges of view. Give a still point of reference.

## App icons

| Platform | Canvas | Mask | Appearances |
| --- | --- | --- | --- |
| iOS, iPadOS, macOS | 1024x1024 px, layered | rounded square | default, dark, clear light, clear dark, tinted light, tinted dark |
| watchOS | 1088x1088 px, layered | circle | none |
| visionOS | 1024x1024 px, layered | circle | none |
| tvOS | 800x480 px, layered | rounded rectangle | none |

- Build layers in Icon Composer (iOS, iPadOS, macOS, watchOS). Supply them unmasked and let the system add blur and effects.
- Simple, centered shapes. Prefer drawings to photos. No UI copies or Apple hardware. Little or no text.

## Symbols

- Use SF Symbols in the interface. Never use them, or look-alikes, in app icons, logos or trademarks.
- Match symbol weight to the text beside it.
- Use the standard symbol for a standard action: `square.and.arrow.up` share, `trash` delete, `plus` add, `ellipsis` more, `magnifyingglass` search, `checkmark` done, `xmark` cancel, `square.and.pencil` compose.
- Label custom symbols for accessibility. Do not copy Apple products in icons.
