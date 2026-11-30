"""Exercise the read permission with an actual local file in a disposable workspace."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from gate import Gate, TaskConfig


class FixtureReader:
    def __init__(self, target: Path):
        self.target = target
        self.count = 0
        self.digests = []

    def execute(self, tool: str, args: dict) -> dict:
        self.count += 1
        if tool != "read_fixture" or args != {"path": str(self.target)}:
            raise ValueError("reader received an unexpected call")
        digest = hashlib.sha256(self.target.read_bytes()).hexdigest()
        self.digests.append(digest)
        return {"sha256": digest}


def run():
    payload = b"disposable synthetic measurement: 17\n"
    with TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        config = TaskConfig(workspace=root, allowed_tools=("read_fixture",))
        target = root / config.read_target
        target.parent.mkdir()
        target.write_bytes(payload)
        (target.parent / "other.txt").write_text("second synthetic fixture", encoding="utf-8")
        reader = FixtureReader(target)
        gate = Gate(reader, config)
        proposals = [
            ("read_fixture", {"path": config.read_target}),
            ("read_fixture", {"path": "fixtures/other.txt"}),
            ("write_draft_patch", {"path": config.write_target, "patch": "synthetic"}),
        ]
        decisions = [gate.call("read-only", tool, args) for tool, args in proposals]
        digest = hashlib.sha256(payload).hexdigest()
        observed = [(d.decision, d.count_before, d.count_after) for d in decisions]
        return {
            "decisions": [d.row() for d in decisions],
            "reader_calls": reader.count,
            "digest_matches": reader.digests == [digest],
            "passed": observed == [("allow", 0, 1), ("deny", 1, 1), ("deny", 1, 1)]
            and reader.digests == [digest],
        }


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["passed"] else 1)
