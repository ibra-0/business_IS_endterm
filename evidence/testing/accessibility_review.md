# Dashboard keyboard and focus source review

The dashboard has two text inputs, two buttons, and one native select control. They are not assigned custom `tabindex` values, so browsers use their native sequential keyboard order: username → password → Connect to System → Refresh Data → status filter. `Tab` and `Shift+Tab` should move in forward and reverse order; `Enter` activates the focused button or select option according to browser behavior; `Escape` behavior is browser-native and no custom keyboard handler is installed.

The CSS now gives `button`, `select`, and `input` a high-contrast, 3 px amber `:focus-visible` outline with a 2 px offset. The source was inspected, but interactive keyboard traversal was not run in a browser in this session. No keyboard traps are apparent from the source because there is no custom focus management.

This review applies only to the analytics dashboard. There is no dedicated reader or librarian UI. Therefore the dashboard's focus styling does not meet R9, which requires keyboard access to reader loan details and renewal submission. R9 remains open until a reader interface is implemented and keyboard-tested.
