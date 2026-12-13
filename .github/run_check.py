import shlex
import subprocess
import sys
from pathlib import Path

title, *command = sys.argv[1:]
report = Path("reports/static-analysis.md")
report.parent.mkdir(exist_ok=True)
if not report.exists():
    report.write_text("# Static analysis report\n\n", encoding="utf-8")

print(f"$ {shlex.join(command)}", flush=True)
try:
    result = subprocess.run(
        command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    output, code = result.stdout, result.returncode
except OSError as error:
    output, code = f"{error}\n", 127

print(output, end="", flush=True)
print(f"Exit code: {code}", flush=True)
with report.open("a", encoding="utf-8") as file:
    file.write(f"## {title}\n\n")
    file.write(f"```sh\n{shlex.join(command)}\n```\n\n")
    file.write(f"````text\n{output}\n````\n\n")
    file.write(f"Exit code: **{code}**\n\n")

sys.exit(code)
