"""
Manual smoke test for the analysis flow.
Run with: python -m tests.test_analysis_flow
This does NOT invoke Metaflow — it tests each step function in isolation.
"""
import asyncio
import json
from ingestion.fetchers.github import fetch_tree, fetch_file

OWNER = "tiangolo"
REPO = "fastapi"
REF = "HEAD"
MAX_FILES = 3  # keep low for smoke test

SKIP_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico",
    ".pdf", ".zip", ".tar", ".gz", ".lock", ".sum"
}

async def smoke_test():
    print("=== Step 1: fetch + filter tree ===")
    tree = await fetch_tree(OWNER, REPO, REF)
    blobs = [
        f["path"] for f in tree
        if f["type"] == "blob"
        and not any(f["path"].endswith(ext) for ext in SKIP_EXTENSIONS)
    ]
    blobs = blobs[:MAX_FILES]
    print(f"Filtered to {len(blobs)} files: {blobs}")

    print("\n=== Step 2: fetch + analyse each file ===")
    from google import genai
    import os
    from dotenv import load_dotenv
    load_dotenv()
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

    for path in blobs:
        content = await fetch_file(OWNER, REPO, path, REF)
        if not content:
            print(f"  SKIPPED (empty): {path}")
            continue
        content = content[:3000]
        prompt = f"""Analyse this file from a GitHub repository.
File path: {path}

Return a JSON object with these keys:
- purpose: one sentence describing what this file does
- language: programming language or file type
- classes: list of class names defined (empty list if none)
- functions: list of function/method names defined (empty list if none)
- imports: list of external packages imported (empty list if none)
- exports: list of names exported/exposed (empty list if none)
- bugs: list of objects with keys: severity (critical/major/minor), description, fix_suggestion

Return only valid JSON, no markdown, no explanation."""

        try:
            resp = client.models.generate_content(
                model="gemini-3-flash-preview", 
                contents=[prompt, content]
            )
            raw = resp.text.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
            if "```" in raw: # Handle cases where lstrip/rstrip wasn't enough
                raw = raw.split("```")[0].strip()
            result = json.loads(raw)
            result["path"] = path
            print(f"\n  OK: {path}")
            print(f"     purpose: {result.get('purpose', '')[:80]}")
            print(f"     language: {result.get('language', '')}")
            print(f"     functions: {result.get('functions', [])[:5]}")
            print(f"     bugs: {len(result.get('bugs', []))} found")
        except Exception as e:
            print(f"  ERROR: {path} — {e}")

asyncio.run(smoke_test())
