# Frontend keyboard and focus review

The reader and librarian screens use native form fields, buttons, links, and document order. The reader flow includes username/password sign-in, loan rows with renewal actions, request history, notifications and mark-as-read actions. The librarian flow provides a due-date-prioritized queue with a date field and separate approve/decline controls; declining requires a reason. No custom key handlers or focus traps are used. Focus styles are visible on interactive controls in both the role-aware app and BI dashboard.

Expected sign-in order: KBTU Library home link, username, password, Sign in. After authentication: home link, Sign out, workspace navigation, notifications navigation, then the reader workspace actions. Shift+Tab reverses the order. Enter activates native buttons/links and submits the focused form. The librarian queue places date and reason inputs before Approve and Decline in each request form. Escape has no custom action.

This is a source-level check. Interactive Tab/Shift+Tab/Enter traversal and screen-reader behavior have not yet been observed in a browser. Complete that acceptance check with the seeded reader and librarian accounts before defense.
