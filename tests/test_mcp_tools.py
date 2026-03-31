import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.server import detect_repo, fetch_repo_tree, fetch_file_content, analyse_file

print("=== Tool 1: detect_repo ===")
print(detect_repo("https://github.com/tiangolo/fastapi"))

print("\n=== Tool 2: fetch_repo_tree ===")
result = fetch_repo_tree("tiangolo", "fastapi")
print(f"Total files: {result['total_files']}, first 3: {result['files'][:3]}")

print("\n=== Tool 3: fetch_file_content ===")
result = fetch_file_content("tiangolo", "fastapi", "README.md")
print(f"Length: {result['length']}, skipped: {result['skipped']}")
print(result['content'][:200])

print("\n=== Tool 4: analyse_file ===")
result = analyse_file("tiangolo", "fastapi", ".github/FUNDING.yml")
print(result)
