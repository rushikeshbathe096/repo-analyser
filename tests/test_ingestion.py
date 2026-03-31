import asyncio
from ingestion.detector import detect_repo as detect
from ingestion.fetchers.github import fetch_tree, fetch_file

async def main():
    # Test detector
    info = detect("https://github.com/tiangolo/fastapi")
    print("Detected:", info)

    # Test tree fetch (limit to 10 entries)
    tree = await fetch_tree(info["owner"], info["repo"])
    print(f"\nTree ({len(tree)} files total), first 10:")
    for f in tree[:10]:
        print(" ", f["path"], f["type"])

    # Test file fetch on README
    readme = await fetch_file(info["owner"], info["repo"], "README.md")
    print(f"\nREADME first 200 chars:\n{readme[:200]}")

if __name__ == "__main__":
    asyncio.run(main())
