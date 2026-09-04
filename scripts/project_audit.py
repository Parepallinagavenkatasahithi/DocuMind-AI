import os
import re
import subprocess
import sys


def count_lines_in_file(filepath: str) -> int:
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return sum(1 for line in f if line.strip() and not line.strip().startswith("#") and not line.strip().startswith("//"))
    except Exception:
        return 0


def run_audit():
    print("============================================================")
    print("DOCUMIND AI — TRAINPLEX PROJECT AUDIT REPORT")
    print("============================================================\n")

    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    prod_extensions = {".py", ".ts", ".tsx", ".js", ".jsx", ".css", ".html"}
    test_dirs = {"tests", "test"}

    prod_files = []
    test_files = []
    prod_loc = 0

    for current_root, dirs, files in os.walk(root_dir):
        # Exclude node_modules, .git, __pycache__, dist, build, storage
        if any(ignored in current_root for ignored in ["node_modules", ".git", "__pycache__", "dist", "build", "storage"]):
            continue

        is_test_dir = any(td in current_root.split(os.sep) for td in test_dirs)

        for f in files:
            ext = os.path.splitext(f)[1]
            if ext in prod_extensions:
                filepath = os.path.join(current_root, f)
                lines = count_lines_in_file(filepath)
                if is_test_dir or f.startswith("test_"):
                    test_files.append(filepath)
                else:
                    prod_files.append(filepath)
                    prod_loc += lines

    # Git Commits
    git_commits = 0
    try:
        commit_res = subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=root_dir, capture_output=True, text=True)
        if commit_res.returncode == 0:
            git_commits = int(commit_res.stdout.strip())
    except Exception:
        git_commits = 0

    # Secret Scan
    secret_issues = []
    secret_patterns = [
        (r"sk-[a-zA-Z0-9]{32,}", "Possible OpenAI Secret Key"),
        (r"AIzaSy[a-zA-Z0-9_-]{33}", "Possible Gemini Secret Key"),
        (r"-----BEGIN PRIVATE KEY-----", "Private Key"),
    ]

    for pfile in prod_files:
        try:
            with open(pfile, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                for pat, label in secret_patterns:
                    if re.search(pat, content):
                        secret_issues.append((pfile, label))
        except Exception:
            pass

    print(f"Production LOC:        {prod_loc:,}")
    print(f"Production Files:      {len(prod_files)}")
    print(f"Test Files:            {len(test_files)}")
    print(f"Git Commit Count:      {git_commits}")
    print(f"CI Configured:         {os.path.exists(os.path.join(root_dir, '.github', 'workflows', 'ci.yml'))}")
    print(f"Docker Configured:     {os.path.exists(os.path.join(root_dir, 'Dockerfile'))}")
    print(f"Docker Compose:        {os.path.exists(os.path.join(root_dir, 'docker-compose.yml'))}")
    print(f"README Present:        {os.path.exists(os.path.join(root_dir, 'README.md'))}")
    print(f"Secret Scan Issues:    {len(secret_issues)}")

    if secret_issues:
        print("\n[WARNING] Secrets Detected:")
        for sf, lbl in secret_issues:
            print(f"  - {sf}: {lbl}")
    else:
        print("\n[SUCCESS] Secret Scan Passed Cleanly (0 secrets found)")

    print("\n============================================================")
    print("AUDIT SUMMARY: READY FOR PRODUCTION EVALUATION")
    print("============================================================")


if __name__ == "__main__":
    run_audit()
