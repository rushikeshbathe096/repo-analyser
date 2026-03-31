import os
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

GITHUB_API_URL = "https://api.github.com"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

def _get_headers(raw: bool = False):
    """Internal helper for API headers."""
    media_type = "vnd.github.v3.raw" if raw else "vnd.github.v3+json"
    headers = {
        "Accept": f"application/{media_type}",
        "User-Agent": "Repo-Analyser/1.0"
    }
    # Only use token if it looks valid (simple check for "ghp_" or other common prefixes)
    if GITHUB_TOKEN and not GITHUB_TOKEN.startswith("optional_"):
        headers["Authorization"] = f"token {GITHUB_TOKEN}"
    return headers

async def fetch_tree(owner: str, repo: str, ref: str = "HEAD") -> list[dict]:
    """
    Fetch repo tree recursively using GitHub REST API.
    Returns: list of dicts {path, type, sha, url}
    """
    url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/git/trees/{ref}?recursive=1"
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        resp = await client.get(url, headers=_get_headers())
        resp.raise_for_status()
        data = resp.json()
    
    # Filter and format tree components
    return [
        {
            "path": item["path"],
            "type": "blob" if item["type"] == "blob" else "tree",
            "sha": item["sha"],
            "url": item["url"]
        }
        for item in data.get("tree", [])
    ]

async def fetch_file(owner: str, repo: str, path: str, ref: str = "HEAD") -> str:
    """
    Fetch a single file's raw content.
    Returns: string (decoded utf-8) or empty string on error.
    """
    url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/contents/{path}?ref={ref}"
    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        # Request raw content directly via headers
        resp = await client.get(url, headers=_get_headers(raw=True))
        if resp.status_code != 200:
            return "" # Skip on not found or other errors
        
        try:
            return resp.content.decode("utf-8")
        except UnicodeDecodeError:
            return "" # Skip on decode error as requested
