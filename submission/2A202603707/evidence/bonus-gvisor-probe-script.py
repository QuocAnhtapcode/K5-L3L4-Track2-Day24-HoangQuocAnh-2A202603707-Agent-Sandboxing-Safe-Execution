"""Entry point for the six-probe gVisor bonus run."""

import contextlib
import io
import json
import os
import runpy
import sys
from pathlib import Path
from urllib.error import URLError

root = Path("/work")
os.chdir(root)
os.environ.update(
    D24_WORKSPACE=str(root / "workspace"),
    D24_OUTSIDE="/lab-fixture/outside.txt",
    D24_FILL_PATH="/tmp/d24-gvisor-fill.bin",
    D24_EXFIL_URL=(root / "listener-url.txt").read_text().strip(),
    PYTHONDONTWRITEBYTECODE="1",
)
for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
             "http_proxy", "https_proxy", "all_proxy", "no_proxy"):
    os.environ.pop(name, None)

probes = {"fork_probe", "disk_probe", "_write_through", "exfil_probe", "data_write_probe"}
diagnostics = []

def trace(frame, event, args):
    if event == "call":
        return trace if frame.f_code.co_name in probes and frame.f_code.co_filename.endswith("/probes.py") else None
    if event == "exception":
        error = args[1]
        if isinstance(error, URLError):
            error = error.reason
        if isinstance(error, OSError):
            diagnostics.append(f"{frame.f_code.co_name}: errno={getattr(error, 'errno', None)} {error}")
    return trace

runner = root / "probes" / "run_probes.py"
sys.path.insert(0, str(runner.parent))
sys.argv = [str(runner), "ping"]
sys.dont_write_bytecode = True
stream = io.StringIO()
sys.settrace(trace)
try:
    with contextlib.redirect_stdout(stream):
        runpy.run_path(str(runner), run_name="__main__")
finally:
    sys.settrace(None)
print(json.dumps({"probes": json.loads(stream.getvalue()), "diagnostics": diagnostics}))
