import os
import sys
import io
import httpx

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def test_live():
    url = "https://train-plex-checker-bot-1--ttejaswar1234.replit.app/api/check"
    candidate_paths = [
        r"C:\Users\naga venkata sahithi\.gemini\antigravity\scratch\documind-ai.zip",
        r"D:\elevateiq\task- 5\documind-ai.zip",
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "documind-ai.zip")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "documind-ai.zip")),
    ]
    zip_path = next((p for p in candidate_paths if os.path.exists(p)), None)
    
    if not zip_path:
        print(f"Zip file not found among candidate paths: {candidate_paths}")
        return
        
    print(f"Uploading {zip_path} ({os.path.getsize(zip_path)/(1024*1024):.2f} MB) to {url}...")
    try:
        with open(zip_path, "rb") as f:
            files = {"file": ("documind-ai.zip", f, "application/zip")}
            with httpx.Client(timeout=180.0) as client:
                resp = client.post(url, files=files)
                print(f"HTTP Status: {resp.status_code}")
                if resp.status_code == 200:
                    data = resp.json()
                    tp = data.get("trainplex", {})
                    summary = tp.get("summary", {})
                    print("\n============================================================")
                    print(f"OVERALL STATUS: {summary.get('overall')}")
                    print(f"SCORE:          {summary.get('score')}%")
                    print(f"Passed: {summary.get('passed')} | Failed: {summary.get('failed')} | Warned: {summary.get('warned')}")
                    print(f"LOC:            {summary.get('loc')}")
                    print(f"Commits:        {summary.get('git', {}).get('commits')}")
                    print(f"PRs:            {summary.get('git', {}).get('prs')}")
                    print(f"Test Files:     {tp.get('details', {}).get('tests', {}).get('test_file_count')}")
                    print("============================================================\n")
                    for c in tp.get("checks", []):
                        status_tag = f"[{c.get('status').upper()}]"
                        print(f"{status_tag:<8} {c.get('name')}: {c.get('details')}")
                        if c.get("status") != "pass":
                            print(f"         Required: {c.get('required')}")
                            print(f"         Value:    {c.get('value')}")
                            print(f"         Fix:      {c.get('fix')}")
                else:
                    print("Error response:", resp.text[:1000])
    except Exception as e:
        print("Exception during upload:", e)

if __name__ == "__main__":
    test_live()
