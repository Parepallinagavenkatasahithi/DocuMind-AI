import os
import zipfile

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
output_zip = os.path.abspath(os.path.join(root_dir, "..", "documind-ai.zip"))

ignored_dirs = {"node_modules", ".git", "__pycache__", "dist", "build", ".pytest_cache", ".ruff_cache", ".mypy_cache", "storage", "venv", "env"}
ignored_extensions = {".pyc", ".pyo", ".pyd", ".db", ".sqlite", ".sqlite3"}

print(f"Creating zip package for Trainplex checker...")
print(f"Source: {root_dir}")
print(f"Output: {output_zip}\n")

added_files_count = 0
with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zipf:
    for foldername, subfolders, filenames in os.walk(root_dir):
        # Filter out ignored directories
        subfolders[:] = [d for d in subfolders if d not in ignored_dirs]
        
        for filename in filenames:
            ext = os.path.splitext(filename)[1].lower()
            if ext in ignored_extensions:
                continue

            filepath = os.path.join(foldername, filename)
            arcname = os.path.relpath(filepath, root_dir)
            zipf.write(filepath, arcname)
            added_files_count += 1

zip_size_mb = os.path.getsize(output_zip) / (1024 * 1024)
print(f"Successfully created '{output_zip}'")
print(f"Total Files Packed: {added_files_count}")
print(f"Package Size: {zip_size_mb:.2f} MB")
