import hashlib
import json
import shlex
import subprocess
import sys
from pathlib import Path


def main():
    command = [sys.executable, "-m", "bandit", "-r", "tests", "-f", "json"]
    result = subprocess.run(command, capture_output=True, text=True)
    print(f"$ {shlex.join(command)}")
    print(result.stdout)
    print(result.stderr)
    print(f"Bandit tests raw exit code: {result.returncode}")
    try:
        data = json.loads(result.stdout)
    except ValueError:
        print("Bandit did not produce a valid report.")
        return 1
    if result.returncode != 1 or data["errors"]:
        print("Unexpected Bandit status or analysis errors.")
        return 1

    reviewed = json.loads(
        Path(__file__).with_name("bandit-tests-reviewed.json").read_text()
    )
    findings = sorted(
        (
            item["filename"],
            item["test_id"],
            item["line_number"],
            item["code"].replace("\r\n", "\n"),
        )
        for item in data["results"]
    )
    digest = hashlib.sha256(
        json.dumps(findings, ensure_ascii=False).encode()
    ).hexdigest()
    if len(findings) != reviewed["count"] or digest != reviewed["sha256"]:
        print("The findings changed and need a new review. See defects.md.")
        return 1

    print(f"All {len(findings)} findings match the reviewed set:")
    for rule, reason in reviewed["reasons"].items():
        print(f"{rule}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
