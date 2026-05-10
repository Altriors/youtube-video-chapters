# YouTube Chapter Generator

A Python script that fetches a YouTube video's title and description, uses the Groq API to generate chapter timestamps, and writes the updated description back to YouTube automatically.

---

## Requirements

| Requirement | Source |
|---|---|
| Python 3.10 or later | https://python.org |
| Groq API key (free tier) | https://console.groq.com |
| Google Cloud project with OAuth2 credentials | https://console.cloud.google.com |

---

## Workflow

```mermaid
flowchart TD
    A([User pastes YouTube URL]) --> B[Extract video ID]
    B --> C[Fetch video details\nYouTube Data API v3]
    C --> D[Generate chapter timestamps\nGroq · llama-3.3-70b-versatile]
    D --> E[Append chapters to description]
    E --> F[Write updated description\nYouTube Data API v3]
    F --> G{Update successful?}
    G -- Yes --> H([Done — description updated])
    G -- No --> I([Output printed to terminal\nfor manual copy-paste])
```

---

## Setup

### Step 1 — Install dependencies

```bash
pip install groq google-auth google-auth-oauthlib google-api-python-client
```

### Step 2 — Configure your Groq API key

Sign up at https://console.groq.com, create an API key, then either set it as an environment variable:

```bash
# macOS / Linux
export GROQ_API_KEY="gsk_..."

# Windows
set GROQ_API_KEY=gsk_...
```

Or open `youtube_chapter_generator.py` and replace the placeholder directly:

```python
GROQ_API_KEY = "YOUR_GROQ_API_KEY_HERE"
```

### Step 3 — Set up YouTube API credentials

This is a one-time process.

**3a. Create a Google Cloud project**

1. Go to https://console.cloud.google.com
2. Click **Select a project** → **New Project**, give it any name, and click **Create**

**3b. Enable the YouTube Data API**

1. Go to **APIs & Services** → **Library**
2. Search for **YouTube Data API v3** and click **Enable**

**3c. Create OAuth2 credentials**

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. If prompted, set up the OAuth consent screen first:
   - User type: **External**
   - App name: any name (e.g. `Chapter Generator`)
   - Add your email address, then save and continue through all steps
4. Return to **Credentials** → **Create OAuth client ID**:
   - Application type: **Desktop app**
   - Click **Create**
5. Download the JSON file that is created
6. Rename it to `client_secrets.json`
7. Place it in the same folder as `youtube_chapter_generator.py`

**3d. Add yourself as a test user**

1. Go to **APIs & Services** → **OAuth consent screen**
2. Scroll to **Test users** → **Add users**
3. Enter your Google account email and click **Save**

---

## Running the script

```bash
python youtube_chapter_generator.py
```

On the first run, a browser window will open asking you to log in to Google and grant permission. After that, the token is saved locally and you will not be prompted again.

When the script runs, it will ask you to paste a YouTube video URL, display the generated chapters for review, and then ask whether to update the description automatically or print it to the terminal for manual copy-paste.

---

## File structure

```
your-folder/
├── youtube_chapter_generator.py   # main script
├── client_secrets.json            # downloaded from Google Cloud Console
└── youtube_token.json             # created automatically after first login
```

---

## Troubleshooting

| Error | Resolution |
|---|---|
| `client_secrets.json not found` | Download OAuth credentials from Google Cloud Console (Step 3c) |
| `Access Not Configured` | Enable YouTube Data API v3 in your Google Cloud project (Step 3b) |
| `insufficientPermissions` | The OAuth scope `youtube.force-ssl` is required and is already set in the script — re-authenticate by deleting `youtube_token.json` and running again |
| `quota exceeded` | YouTube free tier provides 10,000 units per day; each run uses approximately 150 units |
| Groq returns invalid JSON | Run the script again — output is occasionally malformed at low frequency |
