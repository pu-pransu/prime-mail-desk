# Server requirements (moved out of the brain)

Not read by the draft call. These checks used to be instructions to the AI in Amee's setup, where Claude handled Gmail itself. In PMD the server handles Gmail, so it enforces them in code. Collected 23 Dec 2026 for when the server is built.

## Gmail safety

- Never send. Only create or update drafts; a person sends.
- Before saving a draft, re-read the thread: use the latest message, and stop if a newer reply or a SENT reply exists.
- Never overwrite a draft a person has edited. If the live draft differs from the last AI version, keep the human version and stop for that thread only.
- Same thread, same recipients. Keep existing To/Cc; add a colleague (e.g. Aslam) only when the internal note asks for it and a person approves.
- Keep the quoted trail, inline images and attachments intact. Check each image reference has its attachment.
- Keep the email's read/unread state and labels as they were.
- Keep the AI's internal note out of the email body.

## Picking the email (Pransu, 23 Dec 2026)

- Input is the email subject. Search unread mail with that subject; if several, start with the earliest.
- Next mail from the same member: if it asks the same thing, the draft says it was answered in the other thread (only once that reply is sent); if different, the page asks "There's another mail from this member. Do it next?"
- The inbox list is oldest first.

## Customer 360

- Find the member and collect their rows as in docs/customer360-lookup.md (phone in subject, then phone in body, then email).
- Several matches: show them to the person to choose. No match: say so in the case input.
- Never write to the C360 files or use the frozen sheet starting 1lNcSo76.
