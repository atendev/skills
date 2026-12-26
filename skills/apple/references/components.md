# Components

From the HIG component pages, read 2026-12-25. Use the system component first. It handles look, size and placement.

## Tab bars

- For moving between sections only, never for actions. Actions go in a toolbar.
- iPhone: floats at the bottom. It can shrink on scroll, hold an accessory view and end with a search tab.
- iPad: sits near the top and can turn into a sidebar.
- Use few tabs, so none overflows into "More". Label each one.
- Keep the tab bar visible while people move between sections. Only a modal covers it.
- Do not hide or disable a tab when its section is empty. Say why it is empty.
- visionOS: the tab bar is always vertical, floating on the window's leading side. Give each tab a symbol and a label.
- tvOS sizes are in `platforms.md`.

## Toolbars and navigation

- Toolbar items act on the current view. Use at most about three groups.
- Use the standard Back and Close buttons. Give each window a useful title, not the app's name.
- Use a large title on iPhone to help people keep their place.
- Prefer system symbols without borders. Use the prominent style for the key action, such as Done.
- Keep toolbar backgrounds and tinting to a minimum.
- macOS: every toolbar item also needs a menu bar command.
- visionOS: the toolbar sits along the bottom edge of the window. Do not make vertical toolbars.

## Sidebars

- For large windows. At most two levels deep. Let people hide it.
- On iOS and iPadOS, try a tab bar first.

## Search

- iOS: a tab, a toolbar field (bottom if there is room), or a field inline with the content it searches.
- iPad and Mac: usually the trailing end of the toolbar, or the top of the sidebar.
- Say what can be searched in the placeholder. Start searching as people type when possible.

## Buttons

- Use a prominent style for the most likely action, on one or two buttons per view at most. Show preference with style, not size.
- Custom buttons need a pressed state.
- A destructive button never gets the primary role.
- visionOS: keep button centers at least 60 pt apart. Prefer capsule or circle shapes.

## Sheets and modality

- Use a modal only when it clearly helps, keep it short, and always give an obvious way out.
- One sheet at a time. For long flows, use another view.
- iOS and iPadOS: Cancel on the leading side of the top toolbar, Done on the trailing side. In later steps, Back replaces Cancel.
- Do not show Cancel, Done and Back together.
- Support swipe to dismiss, and confirm first if work would be lost.
- A medium-height detent on iPhone reveals content gradually. Show a grabber on resizable sheets.

## Alerts and action sheets

- Alerts are for problems and risky actions, not information, common undoable actions or app launch.
- At most three buttons. Use verbs, not "OK", unless the alert only informs.
- Likely choice on the trailing side or top. Cancel on the leading side or bottom. Include Cancel next to any destructive action.
- Choices about an action the person just started go in an action sheet, not an alert or menu. Keep it short enough not to scroll. Put destructive choices at the top in the destructive style, and Cancel at the bottom (upper left on watchOS).

## Menus and popovers

- Order by importance and group related items. End a label with an ellipsis when more input is needed.
- Use menu icons sparingly, and the same way within a group.
- Context menus: few items, one level of submenu, hide what is unavailable, and offer the same actions elsewhere. On iOS, iPadOS and visionOS, put destructive items last and mark them destructive.
- Popovers hold a little content. Avoid them in compact width. Never use one for a warning.

## Lists and text input

- A disclosure indicator goes deeper. An info button shows details.
- Keep row text short.
- Text fields: show a hint, use the right keyboard, hide secrets, add a Clear button, and validate where it makes sense.

## Controls

- On iOS and iPadOS, switches go in list rows. Elsewhere on iOS, use a button that toggles. On Mac, do not swap checkboxes for switches.
- Segmented controls choose between a few related views or values, about five at most on iPhone. Do not mix text and icons.
- Sliders: not for audio volume on iOS. Pair with a field for exact values.
- Steppers need a visible value next to them.
- Progress: show real progress when you can, keep it moving, and let people cancel.
- Page controls: for ordered pages, centered at the bottom.
