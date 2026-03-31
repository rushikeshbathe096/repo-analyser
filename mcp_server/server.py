import sys
import os
import asyncio
import json
from dotenv import load_dotenv
from google import genai
from mcp.server.fastmcp import FastMCP

# Fix sys.path to allow imports from parent (e.g. from /mcp_server/ to /ingestion/)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import core ingestion logic
from ingestion.detector import detect_repo as _detect_repo
from ingestion.fetchers.github import fetch_tree as _fetch_tree
from ingestion.fetchers.github import fetch_file as _fetch_file

# Environment Setup
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Initialize FastMCP
mcp = FastMCP("repo-analyser-tools", host="0.0.0.0", port=int(os.getenv("PORT", 8001)))

@mcp.tool()
def detect_repo(url: str) -> dict:
    """
    Detect repository platform and extract owner/repo details.
    Calls ingestion.detector.detect_repo.
    """
    return _detect_repo(url)

@mcp.tool()
async def fetch_repo_tree(owner: str, repo: str, ref: str = "HEAD") -> dict:
    """
    Fetch repository file tree and filter by extension.
    Returns: {owner, repo, total_files, files}
    """
    tree = await _fetch_tree(owner, repo, ref)
    
    # Filter out binary or metadata lock files
    skip_exts = {
        ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", 
        ".pdf", ".zip", ".tar", ".gz", ".lock", ".sum", ".pyc"
    }
    
    files = []
    for item in tree:
        if item["type"] == "blob":
            path = item["path"]
            _, ext = os.path.splitext(path.lower())
            if ext not in skip_exts:
                files.append(path)
                
    return {
        "owner": owner,
        "repo": repo,
        "total_files": len(files),
        "files": list(set(files)) # Ensure uniqueness
    }

@mcp.tool()
async def fetch_file_content(owner: str, repo: str, path: str, ref: str = "HEAD") -> dict:
    """
    Fetch raw file content from GitHub.
    Returns: {path, content, length, skipped}
    """
    content = await _fetch_file(owner, repo, path, ref)
    is_skipped = not content or len(content.strip()) == 0
    
    return {
        "path": path,
        "content": content,
        "length": len(content),
        "skipped": is_skipped
    }

@mcp.tool()
async def analyse_file(owner: str, repo: str, path: str, ref: str = "HEAD") -> dict:
    """
    Perform a deep analysis of a single file using Gemini 2.0 Flash.
    Returns: parsed JSON analysis merged with repo metadata.
    """
    # 1. Fetch content
    content = await _fetch_file(owner, repo, path, ref)
    if not content:
        return {
            "path": path, 
            "owner": owner, 
            "repo": repo, 
            "skipped": True
        }
        
    # 2. Prepare payload
    truncated_content = content[:3000]
    prompt = f"""Analyse this file from a GitHub repository.
File path: {path}

Return a JSON object with these keys:
- purpose: one sentence describing what this file does
- language: programming language or file type
- classes: list of class names defined (empty list if none)
- functions: list of function/method names defined (empty list if none)
- imports: list of external packages imported (empty list if none)
- exports: list of names exported/exposed (empty list if none)
- bugs: list of objects with keys: severity (critical/major/minor), 
        description, fix_suggestion

Return only valid JSON, no markdown, no explanation."""

    # 3. Call Gemini
    try:
        client = genai.Client(api_key=GOOGLE_API_KEY)
        # Using gemini-2.5-flash as requested
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt, truncated_content]
        )
        
        text = response.text.strip()
        
        # Strip potential markdown fences
        if text.startswith("```json"):
            text = text[len("```json"):].split("```")[0].strip()
        elif text.startswith("```"):
            text = text[len("```"):].split("```")[0].strip()
            
        parsed = json.loads(text)
        return {**parsed, "path": path, "owner": owner, "repo": repo}
        
    except Exception as e:
        print(f"Analysis error for {path}: {e}")
        return {
            "path": path, 
            "owner": owner, 
            "repo": repo, 
            "error": "parse_failed"
        }

if __name__ == "__main__":
    # Start FastMCP server on port 8001
    mcp.run(transport="sse")
