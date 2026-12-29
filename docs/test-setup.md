# Test setup: run Prime Mail Desk on your Mac

For testing before AWS. The page runs on one Mac; colleagues on the same office Wi-Fi can open it too. Not read by the draft call.

## What it does

1. Type an email subject. It finds the unread email in Prateek's Gmail (earliest first if several).
2. It reads the thread and finds the member in Customer 360 (phone in subject, then phone in body, then email). Several matches: you pick. None: you can search by phone, email or user ID.
3. **Draft reply**: one API call reads the whole repo plus the thread and C360 rows.
4. Type corrections and **Redraft**, as many rounds as needed. You can also edit the text directly.
5. **Save to Gmail drafts**: the reply goes into the same thread as a draft. It never sends.
6. Every draft, correction, edit and the optional "why" is logged in `~/.pmd/sessions/` for the learning step later.

## One-time setup (about 20 minutes)

### 1. Install
The Mac's built-in Python (3.9) is too old for the Anthropic library; uv downloads Python 3.12 for this folder only.
```
git clone https://github.com/pu-pransu/prime-mail-desk.git && cd prime-mail-desk
curl -LsSf https://astral.sh/uv/install.sh | sh   # once; then reopen Terminal
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
mkdir -p ~/.pmd
```

### 2. API key
On platform.claude.com (the account with your credits): Settings > API keys > Create key. Then create `~/.pmd/config.env`:
```
ANTHROPIC_API_KEY=sk-ant-...
```
Keep the key only in this file. Never paste it in chat or commit it. Opus 5.6 needs 30-day data retention on the account (the default).

### 3. Google sign-in (an OAuth client in your existing Google Cloud project)
1. console.cloud.google.com > pick the existing project > APIs & Services > Library: enable **Gmail API**, **Google Sheets API**, **Google Drive API**.
2. OAuth consent screen: User type **Internal** (PowerUp workspace only; no Google review, sign-in doesn't expire weekly). App name "Prime Mail Desk".
3. Credentials > Create credentials > OAuth client ID > Application type **Desktop app**. Download the JSON and save it as `~/.pmd/client_secret.json`.
4. Sign in once for each:
   ```
   python -m app.google_auth gmail     # Prateek's account: read mail + create drafts (no send permission)
   python -m app.google_auth sheets    # an account that can open the Customer 360 files: read-only
   ```
   Prateek can sign in on your Mac; a browser window opens, he approves, done. The tokens stay in `~/.pmd`.

### 4. Run
```
python -m app.server
```
Open http://localhost:8000.

## Logins

Everyone, you included, signs up on the page with their @powerup.money email, their name and a password (8+ characters), then logs in. Passwords are stored scrambled in `~/.pmd/users.json`. The email isn't verified yet; that comes with Google sign-in on AWS. To remove someone, delete their line from that file. A forgotten password: delete their line and they sign up again.

## Admins

Admins see everyone's numbers on the Dashboard, plus an Admin view: who signed up, everyone's On hold threads and an activity log (who drafted, saved, held or marked sent which email, and when). Everyone else sees only their own numbers, On hold and Recent. List admins in `~/.pmd/config.env`:
```
PMD_ADMINS=first@powerup.money,second@powerup.money
```
Restart the server after changing it. An admin listed before they sign up becomes admin as soon as they do.

## Letting colleagues use it

Add this line to `~/.pmd/config.env`:
```
PMD_SHARE=1
```
Restart the server. Colleagues on the same Wi-Fi open `http://<your-mac-name>.local:8000` (System Settings > General > Sharing shows the name) and sign up. It works only while your Mac is awake and the server is running. If it doesn't open for them, the office network may block laptop-to-laptop traffic; tell Claude and we'll pick another way. (An old `PMD_PASSWORD` line also turns sharing on; it's no longer asked for.)

## Sent, hold and the dashboard

- **Mark as sent**: press it after the reply goes out from Gmail. If Gmail shows no reply in the thread yet, the page asks you to confirm.
- **Hold for later**: sets the thread aside. It shows under **On hold** (top right) only for the person who held it; click it to pick it up. Press **Take off hold** to put it back to open.
- **Dashboard**: per person per day, how many emails they drafted, marked sent and put on hold; and how many "Elite Prime Investor" emails came in each day. A day is counted from Gmail the day after (so late tagging is included) and then kept as is. Our own sent replies are not counted. Change the label with `PMD_INBOX_LABEL=` in config.env.

## Safety built in (docs/server-requirements.md)

- No send permission is even requested from Google.
- Before saving, it re-reads the thread. It stops if a newer message arrived or someone already replied.
- It never overwrites a draft a person edited in Gmail, and never touches a draft it didn't make.
- Reading doesn't change unread state or labels.
- The internal note stays on the page, never in the email.
- Inline images in the quoted original are not re-attached (test version limit).

## Cost

About $0.15–0.50 a draft on Opus 5.6. The repo is cached for an hour after each draft, so drafts in a working session are the cheaper end. The page shows the cost of every draft.

## Learnings (admins only)

The **Learnings** button (top right, admins only) is how the repo learns from the team's work.

1. Press **Find learnings**. It reads every email worked on since the last run and keeps the ones where something changed: a correction typed in the tool, a comment on a source, an edit before saving to Gmail, or a sent reply in Gmail that differs from our last draft.
2. One API call (about $1–3) reads those changes against the whole repo, following skills/06-learn-from-feedback.md. It proposes rules (file, exact wording, the emails it came from, any clash with an existing rule). One-off fixes are listed but not turned into rules. When it can't tell why something changed, it asks you "why?"; your answer is used in the next run, or press Skip.
3. For each proposal pick **Add to repo**, **This email only** or **Skip**. You can edit the wording first. A warning shows if the text looks like customer data.
4. **Save approved to a branch** writes the approved rules on a new `learn/<date-time>` branch with a changelog line, in a separate folder (`~/.pmd/learn-worktree`), so the running app is not touched. It pushes the branch and shows the GitHub link to open the pull request. Merge it there as usual; the tool picks it up after `git pull` and a restart. If the push fails (for example, no GitHub sign-in on the Mac), the panel shows the one command to run in Terminal.

It is a button, not a timer, because the Mac may be asleep. Run it once or twice a week.

## Private files (never in Git)

`~/.pmd/` holds the API key, Google tokens and the session logs (customer emails and C360 rows). Delete a session file to forget it. `learnings.json` keeps the proposals, decisions and answers to "why?" questions; `learn-worktree/` is the folder used to save learnings to a branch.

## Who is copied on drafts

Every draft the tool saves copies Arush Kapoor (Pransu's rule, 29 Dec 2026), on top of the people already on the member's email. To change this, set `PMD_ALWAYS_CC` in `~/.pmd/config.env` to a comma list of addresses, or leave it empty for nobody.
