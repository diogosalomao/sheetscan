"""Build-time vendoring of pinned OMR runtimes; production scans are same-origin."""
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public" / "runtime"
py = ROOT / "node_modules" / "pyodide"
ort = ROOT / "node_modules" / "onnxruntime-web"
py_target = PUBLIC / "pyodide"
ort_target = PUBLIC / "ort"
for directory in (py_target, ort_target):
    directory.mkdir(parents=True, exist_ok=True)

for name in ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "pyodide-lock.json", "python_stdlib.zip"):
    copy2(py / name, py_target / name)
for prefix, package, target in (("pyodide", py, py_target), ("ORT", ort, ort_target)):
    for candidate in package.glob("LICENSE*"):
        if candidate.is_file():
            copy2(candidate, target / candidate.name)

copy2(ort / "dist" / "ort.wasm.min.mjs", ort_target)
for candidate in (ort / "dist").glob("ort-wasm-simd-threaded*"):
    if candidate.suffix in (".wasm", ".mjs"):
        copy2(candidate, ort_target / candidate.name)

lock = json.loads((py / "pyodide-lock.json").read_text())
version = json.loads((py / "package.json").read_text())["version"]
packages = lock["packages"]
pending = ["numpy", "opencv-python", "pillow", "typing-extensions"]
seen = set()
while pending:
    name = pending.pop()
    if name in seen:
        continue
    seen.add(name)
    spec = packages[name]
    pending.extend(spec.get("depends", []))
    f = spec["file_name"]
    filename = py_target / f
    expected = spec["sha256"]
    if filename.exists() and sha256(filename.read_bytes()).hexdigest() == expected:
        continue
    url = f"https://cdn.jsdelivr.net/pyodide/v{version}/full/{f}"
    with urlopen(url, timeout=90) as response:
        data = response.read()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 divergente: {f}")
    filename.write_bytes(data)
print("Runtimes OMR preparados:", ", ".join(sorted(seen)))
