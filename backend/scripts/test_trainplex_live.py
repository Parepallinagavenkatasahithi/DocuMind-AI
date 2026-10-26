import os
import sys

# Forward execution to root scripts/test_trainplex_live.py
root_script = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "scripts", "test_trainplex_live.py"))
if os.path.exists(root_script):
    with open(root_script, "r", encoding="utf-8") as f:
        code = f.read()
    exec(compile(code, root_script, "exec"), globals())
else:
    print(f"Cannot find root script at {root_script}")
