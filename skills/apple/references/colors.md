# Colors

From Apple's Color and Dark Mode pages, read 2026-12-25.

In native code use the named color (`Color.blue`, `UIColor.systemBlue`, `NSColor.systemBlue`). Apple says not to hard-code these values, which can change between releases. The hex values are for web mockups and design tools.

## System colors

visionOS uses the dark values.

| Color | Light | Dark | Increased contrast light | Increased contrast dark |
| --- | --- | --- | --- | --- |
| Red | #FF383C | #FF4245 | #E9152D | #FF6165 |
| Orange | #FF8D28 | #FF9230 | #C55300 | #FFA056 |
| Yellow | #FFCC00 | #FFD600 | #A16A00 | #FEDF43 |
| Green | #34C759 | #30D158 | #008932 | #4AD968 |
| Mint | #00C8B3 | #00DAC3 | #008575 | #54DFCB |
| Teal | #00C3D0 | #00D2E0 | #008198 | #3BDDEC |
| Cyan | #00C0E8 | #3CD3FE | #007EAE | #6DD9FF |
| Blue | #0088FF | #0091FF | #1E6EF4 | #5CB8FF |
| Indigo | #6155F5 | #6D7CFF | #564ADE | #A7AAFF |
| Purple | #CB30E0 | #DB34F2 | #B02FC2 | #EA8DFF |
| Pink | #FF2D55 | #FF375F | #E7124D | #FF8AC4 |
| Brown | #AC7F5E | #B78A66 | #956D51 | #DBA679 |

## iOS and iPadOS grays

| Color | Light | Dark | Increased contrast light | Increased contrast dark |
| --- | --- | --- | --- | --- |
| Gray | #8E8E93 | #8E8E93 | #6C6C70 | #AEAEB2 |
| Gray (2) | #AEAEB2 | #636366 | #8E8E93 | #7C7C80 |
| Gray (3) | #C7C7CC | #48484A | #AEAEB2 | #545456 |
| Gray (4) | #D1D1D6 | #3A3A3C | #BCBCC0 | #444446 |
| Gray (5) | #E5E5EA | #2C2C2E | #D8D8DC | #363638 |
| Gray (6) | #F2F2F7 | #1C1C1E | #EBEBF0 | #242426 |

## Semantic colors

Use each for its meaning only. Apple publishes the names, not fixed values.

- Text: `label`, `secondaryLabel`, `tertiaryLabel`, `quaternaryLabel`, `placeholderText`, `link`.
- Lines: `separator` (lets content show through) and `opaqueSeparator`.
- Plain screens: `systemBackground`, `secondarySystemBackground`, `tertiarySystemBackground`.
- Grouped screens: `systemGroupedBackground`, `secondarySystemGroupedBackground`, `tertiarySystemGroupedBackground`.
- Primary is the whole view, secondary groups content inside it, tertiary groups inside secondary.
- macOS has its own set (`windowBackgroundColor`, `controlAccentColor` and so on). The user's accent color overrides yours unless theirs is multicolor.

## Rules

- Every custom color needs light, dark and increased-contrast versions.
- Never let color be the only signal. Add a shape, label or icon.
- Do not use one color to mean two things.
- On Liquid Glass, use color sparingly. Tint the background of a primary action, not every control.
- visionOS has no separate dark mode. Use color sparingly on glass.
