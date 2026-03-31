import urllib.parse

def detect_repo(url: str) -> dict:
    """
    Detect repo platform and extract owner/repo.
    Returns: {platform, owner, repo, raw_base_url}
    """
    parsed = urllib.parse.urlparse(url)
    netloc = parsed.netloc.lower()
    
    # Platform detection
    if "github.com" in netloc:
        platform = "github"
    elif "gitlab.com" in netloc:
        platform = "gitlab"
    elif "codeberg.org" in netloc:
        platform = "codeberg"
    else:
        raise ValueError(f"Unsupported platform: {netloc}")

    # Path parsing
    path_parts = [p for p in parsed.path.strip("/").split("/") if p]
    if len(path_parts) < 2:
        raise ValueError(f"Invalid repository URL: {url}")

    owner, repo = path_parts[0], path_parts[1]
    
    return {
        "platform": platform,
        "owner": owner,
        "repo": repo,
        "raw_base_url": f"https://{netloc}"
    }
