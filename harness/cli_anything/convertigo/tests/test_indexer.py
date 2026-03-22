"""Tests index de dépendances et renommage."""

from pathlib import Path

from cli_anything.convertigo.core import indexer as indexer_mod


def _proj(tmp: Path) -> Path:
    (tmp / "c8oProject.yaml").write_text(
        """↑convertigo: 8.4.0
↓DemoProj [core.Project]:
  comment: test
""",
        encoding="utf-8",
    )
    seq = tmp / "_c8oProject" / "sequences"
    seq.mkdir(parents=True)
    (seq / "caller.yaml").write_text(
        """↓Caller [sequences.GenericSequence]:
  ↓CallOther [ngx.components.CallSequenceAction-1]:
    sequenceName: TargetSeq
""",
        encoding="utf-8",
    )
    mob = tmp / "DisplayObjects" / "mobile"
    mob.mkdir(parents=True)
    (mob / "page.ts").write_text(
        """
    this.c8o.call("TargetSeq");
    """,
        encoding="utf-8",
    )
    return tmp


def test_impact_lists_files(tmp_path: Path):
    root = _proj(tmp_path)
    data = indexer_mod.impact(root, "TargetSeq")
    files = set(data["referenced_by"])
    assert "_c8oProject/sequences/caller.yaml" in files
    assert "DisplayObjects/mobile/page.ts" in files


def test_rename_updates_references(tmp_path: Path):
    root = _proj(tmp_path)
    r = indexer_mod.rename_symbol(root, "TargetSeq", "RenamedSeq", dry_run=False)
    assert r["total_replacements"] >= 2
    text = (root / "_c8oProject" / "sequences" / "caller.yaml").read_text(encoding="utf-8")
    assert "RenamedSeq" in text
    assert "TargetSeq" not in text
    ts = (root / "DisplayObjects" / "mobile" / "page.ts").read_text(encoding="utf-8")
    assert "RenamedSeq" in ts


def test_rename_sequence_file(tmp_path: Path):
    root = tmp_path
    (root / "c8oProject.yaml").write_text(
        """↑convertigo: 8.4.0
↓DemoProj [core.Project]:
  comment: test
""",
        encoding="utf-8",
    )
    seqdir = root / "_c8oProject" / "sequences"
    seqdir.mkdir(parents=True)
    (seqdir / "TargetSeq.yaml").write_text(
        """accessibility: Private
↓TargetSeq [sequences.GenericSequence]:
  comment: leaf
""",
        encoding="utf-8",
    )
    (seqdir / "caller.yaml").write_text(
        """↓Caller [sequences.GenericSequence]:
  ↓X [ngx.components.CallSequenceAction-1]:
    sequenceName: TargetSeq
""",
        encoding="utf-8",
    )
    r = indexer_mod.rename_symbol(root, "TargetSeq", "NewLeaf", dry_run=False)
    assert r.get("sequence_file_renamed")
    assert (seqdir / "NewLeaf.yaml").is_file()
    assert not (seqdir / "TargetSeq.yaml").is_file()
