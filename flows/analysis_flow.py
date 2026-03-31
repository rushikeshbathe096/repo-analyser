import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
import json
from metaflow import FlowSpec, step, Parameter
from google import genai
from dotenv import load_dotenv

# Import fetchers from ingestion module
from ingestion.fetchers.github import fetch_tree, fetch_file

# Load environment
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

class AnalysisFlow(FlowSpec):
    """
    Parallel file analysis flow using Metaflow and Gemini.
    """
    
    # Parameters
    owner = Parameter("owner", required=True, help="GitHub repo owner")
    repo = Parameter("repo", required=True, help="GitHub repo name")
    ref = Parameter("ref", default="HEAD", help="Branch/Ref to analyse")
    max_files = Parameter("max_files", default=50, type=int, help="Limit number of files")

    @step
    def start(self):
        """Initial check and tree fetching."""
        # Fetch repo tree recursively
        tree = asyncio.run(fetch_tree(self.owner, self.repo, self.ref))
        
        # Filter for code files only
        skip_exts = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".pdf", ".zip", ".tar", ".gz", ".lock", ".sum"}
        
        self.file_list = []
        for item in tree:
            if item["type"] == "blob":
                path = item["path"]
                _, ext = os.path.splitext(path.lower())
                if ext not in skip_exts:
                    self.file_list.append(path)
        
        # Truncate to limit
        self.file_list = self.file_list[:self.max_files]
        
        print(f"Starting parallel analysis for {len(self.file_list)} files.")
        self.next(self.analyse_file, foreach="file_list")

    @step
    def analyse_file(self):
        """Analyse a single file from the repo."""
        self.path = self.input
        
        # Fetch raw content
        content = asyncio.run(fetch_file(self.owner, self.repo, self.path, self.ref))
        
        if not content:
            self.result = {"path": self.path, "skipped": True}
            self.next(self.join)
            return

        # Prepared context
        truncated_content = content[:3000]
        
        prompt = f"""Analyse this file from a GitHub repository.
File path: {self.path}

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

        try:
            client = genai.Client(api_key=GOOGLE_API_KEY)
            # Use gemini-3-flash-preview as 1.5-flash is not available here
            response = client.models.generate_content(
                model="gemini-2.5-flash", 
                contents=[prompt, truncated_content]
            )
            text = response.text.strip()
            
            # Simple cleanup for potential markdown fences
            if text.startswith("```json"):
                text = text[len("```json"):].split("```")[0].strip()
            elif text.startswith("```"):
                text = text[len("```"):].split("```")[0].strip()
            
            parsed = json.loads(text)
            self.result = {**parsed, "path": self.path}
        except Exception as e:
            print(f"Error analyzing {self.path}: {e}")
            self.result = {"path": self.path, "error": "parse_failed"}

        self.next(self.join)

    @step
    def join(self, inputs):
        """Collect all file analysis results."""
        self.results = [inp.result for inp in inputs]
        self.next(self.end)

    @step
    def end(self):
        """Generate final report and summary."""
        total = len(self.results)
        skipped = sum(1 for r in self.results if r.get("skipped"))
        errors = sum(1 for r in self.results if r.get("error"))
        
        print(f"Analysis completed for {self.owner}/{self.repo}")
        print(f"Total processed: {total}")
        print(f"Skipped: {skipped}")
        print(f"Errors: {errors}")
        
        # Result artifact
        self.report = {
            "owner": self.owner,
            "repo": self.repo,
            "total_files": total,
            "files": self.results
        }

if __name__ == "__main__":
    AnalysisFlow()
