# YouTube Chapter Generator — Setup Guide

A Python script that fetches your YouTube video's description, uses the free
Groq AI API to generate chapter timestamps, and writes them back automatically.

---

## What you need (all free)

| Thing | Where to get it |
|---|---|
| Python 3.10+ | https://python.org |
| Groq API key (free) | https://console.groq.com |
| Google Cloud project + OAuth credentials | https://console.cloud.google.com |

---

## Step 1 — Install Python libraries

Open a terminal and run:

```bash
pip install groq google-auth google-auth-oauthlib google-api-python-client
```

---

## Step 2 — Get your free Groq API key

1. Go to https://console.groq.com and sign up (free)
2. Click **API Keys** → **Create API Key**
3. Copy the key

Open `youtube_chapter_generator.py` and replace:
```python
GROQ_API_KEY = "YOUR_GROQ_API_KEY_HERE"
```
with your actual key. Or set it as an environment variable:
```bash
# Mac/Linux
export GROQ_API_KEY="gsk_..."

# Windows
set GROQ_API_KEY=gsk_...
```

---

## Step 3 — Set up YouTube API credentials

This is the most involved step but you only do it once.

### 3a. Create a Google Cloud project

1. Go to https://console.cloud.google.com
2. Click **Select a project** → **New Project** → give it any name → **Create**

### 3b. Enable the YouTube Data API

1. In your project, go to **APIs & Services** → **Library**
2. Search for **YouTube Data API v3**
3. Click it → **Enable**

### 3c. Create OAuth2 credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. If prompted, configure the **OAuth consent screen** first:
   - User type: **External**
   - App name: anything (e.g. "Chapter Generator")
   - Fill in your email, save and continue through all steps
4. Back in Credentials → Create OAuth client ID:
   - Application type: **Desktop app**
   - Name: anything
   - Click **Create**
5. Click **Download JSON** on the credential that was created
6. Rename the downloaded file to **`client_secrets.json`**
7. Place it in the **same folder** as `youtube_chapter_generator.py`

### 3d. Add your account as a test user

Since the app is in "testing" mode:
1. Go to **APIs & Services** → **OAuth consent screen**
2. Scroll to **Test users** → **Add users**
3. Add your Google/YouTube account email → **Save**

---

## Step 4 — Run it

```bash
python youtube_chapter_generator.py
```

1. On the first run, a browser window opens asking you to log in to Google
   and grant permission — click **Allow**
2. The script saves a `youtube_token.json` file so you won't need to log in again
3. Paste your YouTube video URL when prompted
4. Review the generated chapters
5. Type `y` to update the description automatically, or `n` to copy-paste manually

---

## File structure

```
your-folder/
├── youtube_chapter_generator.py   ← the script
├── client_secrets.json            ← downloaded from Google Cloud
└── youtube_token.json             ← auto-created after first login
```

---

## Troubleshooting

| Error | Fix |
|---|---|
| `client_secrets.json not found` | Download OAuth credentials from Google Cloud Console (Step 3c) |
| `Access Not Configured` | Enable YouTube Data API v3 in your Google Cloud project (Step 3b) |
| `insufficientPermissions` | Make sure the OAuth scope includes `youtube.force-ssl` — it's hardcoded in the script |
| `quota exceeded` (YouTube) | YouTube free tier allows 10,000 units/day. Each run uses ~150 units — well within limits |
| Groq returns bad JSON | Run the script again — temperature 0.3 is stable but occasionally varies |

---

## How it works (no n8n needed)

```
You paste URL
     ↓
Extract video ID (regex)
     ↓
YouTube API → fetch title + description
     ↓
Groq llama-3.3-70b-versatile → generate chapters JSON
     ↓
Append chapters to description
     ↓
YouTube API → write updated description back
     ↓
Done ✅
```