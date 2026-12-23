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

## Letting colleagues use it

Add a password to `~/.pmd/config.env`:
```
PMD_PASSWORD=choose-something
```
Restart the server. Colleagues on the same Wi-Fi open `http://<your-mac-name>.local:8000` (System Settings > General > Sharing shows the name) and enter the password (any username). It works only while your Mac is awake and the server is running. If it doesn't open for them, the office network may block laptop-to-laptop traffic; tell Claude and we'll pick another way.

## Safety built in (docs/server-requirements.md)

- No send permission is even requested from Google.
- Before saving, it re-reads the thread. It stops if a newer message arrived or someone already replied.
- It never overwrites a draft a person edited in Gmail, and never touches a draft it didn't make.
- Reading doesn't change unread state or labels.
- The internal note stays on the page, never in the email.
- Inline images in the quoted original are not re-attached (test version limit).

## Cost

About $0.15–0.50 a draft on Opus 5.6. The repo is cached for an hour after each draft, so drafts in a working session are the cheaper end. The page shows the cost of every draft.

## Private files (never in Git)

`~/.pmd/` holds the API key, Google tokens and the session logs (customer emails and C360 rows). Delete a session file to forget it.
