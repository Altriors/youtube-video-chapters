"""
YouTube Chapter Generator
-------------------------
Fetches a YouTube video's title + description, uses Groq (free) to generate
chapter timestamps, then writes the updated description back to YouTube.

Requirements:
    pip install google-auth google-auth-oauthlib google-api-python-client groq

Setup:
    1. Get a FREE Groq API key at https://console.groq.com
    2. Set up YouTube API credentials (see README.md)
    3. Run:  python youtube_chapter_generator.py
"""

import os
import re
import json
import sys
from dotenv import load_dotenv

# ── Third-party (install via pip) ────────────────────────────────────────────
try:
    from groq import Groq
except ImportError:
    sys.exit("Missing library. Run:  pip install groq")

try:
    from googleapiclient.discovery import build
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
except ImportError:
    sys.exit("Missing libraries. Run:  pip install google-auth google-auth-oauthlib google-api-python-client")

# ── Config ────────────────────────────────────────────────────────────────────
GROQ_API_KEY        = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY_HERE")
GROQ_MODEL          = "llama-3.3-70b-versatile"

# YouTube OAuth2 — download this JSON from Google Cloud Console
CLIENT_SECRETS_FILE = "client_secrets.json"
TOKEN_FILE          = "youtube_token.json"          # auto-created after first login
SCOPES              = ["https://www.googleapis.com/auth/youtube.force-ssl"]

# ── Helpers ───────────────────────────────────────────────────────────────────

load_dotenv()

def extract_video_id(url: str) -> str | None:
    """Pull the video ID out of any standard YouTube URL."""
    match = re.search(r"(?:youtube\.com/watch\?v=|youtu\.be/)([^&?/]+)", url)
    return match.group(1) if match else None


def get_youtube_client():
    """Authenticate with YouTube OAuth2 and return a service client."""
    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CLIENT_SECRETS_FILE):
                sys.exit(
                    f"\n❌  '{CLIENT_SECRETS_FILE}' not found.\n"
                    "    Download it from Google Cloud Console → APIs & Services → Credentials.\n"
                    "    See README.md for step-by-step instructions."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)


def fetch_video_details(youtube, video_id: str) -> dict:
    """Return title, description, and categoryId for a video."""
    response = youtube.videos().list(
        part="snippet,contentDetails",
        id=video_id
    ).execute()

    items = response.get("items", [])
    if not items:
        sys.exit(f"❌  No video found for ID: {video_id}")

    snippet = items[0]["snippet"]
    return {
        "title":       snippet["title"],
        "description": snippet.get("description", ""),
        "categoryId":  snippet.get("categoryId", "22"),
    }


def generate_chapters(title: str, description: str) -> list[dict]:
    """
    Call Groq with llama-3.3-70b-versatile.
    Returns a list of {"timestamp": "M:SS", "title": "..."} dicts.
    """
    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""You are a YouTube chapter generator. Analyze the video title and description, then create chapter timestamps.

Video Title: {title}

Video Description:
{description}

Your task:
- If the description already contains timestamps (e.g. "00:00 Intro"), extract and reformat them.
- Otherwise, create logical chapters based on the content clues in the title and description.

Rules:
- Use M:SS or MM:SS format ("0:00", "2:30", "10:45")
- Always start with 0:00
- Include at least 3 chapters
- Keep chapter titles short (3-6 words)
- Return ONLY valid JSON — no markdown, no extra text

Required format:
{{
  "chapters": [
    {{"timestamp": "0:00", "title": "Introduction"}},
    {{"timestamp": "2:30", "title": "Main Topic"}}
  ]
}}"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=1024,
    )

    raw = response.choices[0].message.content.strip()

    # Strip markdown fences if the model added them anyway
    raw = re.sub(r"^```(?:json)?", "", raw, flags=re.MULTILINE).strip()
    raw = re.sub(r"```$", "", raw, flags=re.MULTILINE).strip()

    try:
        data = json.loads(raw)
        chapters = data.get("chapters", [])
        if not chapters:
            raise ValueError("Empty chapters list")
        return chapters
    except (json.JSONDecodeError, ValueError) as e:
        print(f"\n⚠️  Could not parse LLM output as JSON: {e}")
        print("Raw output:\n", raw)
        sys.exit("❌  Chapter generation failed. Try running again.")


def update_video_description(youtube, video_id: str, title: str, category_id: str, new_description: str):
    """Write the updated description back to YouTube."""
    youtube.videos().update(
        part="snippet",
        body={
            "id": video_id,
            "snippet": {
                "title":      title,
                "categoryId": category_id,
                "description": new_description,
            }
        }
    ).execute()


# ── Main flow ─────────────────────────────────────────────────────────────────

def main():
    print("\n🎬  YouTube Chapter Generator")
    print("─" * 40)

    # 1. Get URL from user
    url = input("\nPaste the YouTube video URL: ").strip()
    video_id = extract_video_id(url)
    if not video_id:
        sys.exit("❌  Could not extract a video ID from that URL. Please check and try again.")
    print(f"✅  Video ID: {video_id}")

    # 2. Authenticate + fetch video details
    print("\n🔑  Authenticating with YouTube...")
    youtube = get_youtube_client()

    print("📥  Fetching video details...")
    video = fetch_video_details(youtube, video_id)
    print(f"📹  Title: {video['title']}")

    # 3. Generate chapters via Groq
    print("\n🤖  Generating chapters with Groq (llama-3.3-70b-versatile)...")
    chapters = generate_chapters(video["title"], video["description"])

    print("\n📑  Generated chapters:")
    for ch in chapters:
        print(f"    {ch['timestamp']}  {ch['title']}")

    # 4. Build updated description
    chapter_text = "\n".join(f"{ch['timestamp']} {ch['title']}" for ch in chapters)
    updated_description = (
        video["description"].rstrip()
        + "\n\n📑 AI-Generated Chapters:\n"
        + chapter_text
    )

    # 5. Confirm before writing
    print("\n" + "─" * 40)
    confirm = input("Update the YouTube video description now? (y/n): ").strip().lower()
    if confirm != "y":
        print("\n📋  Chapters NOT saved to YouTube. Here's the text to paste manually:\n")
        print(updated_description)
        return

    # 6. Write back to YouTube
    print("\n📤  Updating YouTube description...")
    try:
        update_video_description(
            youtube,
            video_id,
            video["title"],
            video["categoryId"],
            updated_description,
        )
        print("✅  Description updated successfully!")
    except Exception as e:
        print(f"\n⚠️  YouTube API update failed: {e}")
        print("\n📋  Copy the description below and paste it manually into YouTube Studio:\n")
        print(updated_description)


if __name__ == "__main__":
    main()