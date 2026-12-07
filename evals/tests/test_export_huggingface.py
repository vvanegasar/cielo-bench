"""The Hugging Face export: every pair becomes one flat row, the shipped JSON is copied byte for byte, and the card's
numbers come from the files."""

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "export_huggingface.py"


@pytest.fixture(scope="module")
def exported(tmp_path_factory):
    spec = importlib.util.spec_from_file_location("export_huggingface", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    out = tmp_path_factory.mktemp("hf") / "dataset"
    return module, out, module.build(out)


def test_one_flat_row_per_pair_and_the_json_is_copied_byte_for_byte(exported):
    _, out, entries = exported
    for entry in entries:
        source = ROOT / "evals" / "golden" / entry["name"] / "golden.json"
        pairs = json.loads(source.read_text(encoding="utf-8"))["pairs"]
        lines = (out / "data" / f"{entry['name']}.jsonl").read_text(encoding="utf-8").splitlines()
        assert len(lines) == len(pairs) == entry["stats"]["rows"]
        assert [json.loads(line)["pair_id"] for line in lines] == [p["pair_id"] for p in pairs]
        copied = (out / "golden" / f"{entry['name']}.json").read_bytes()
        assert copied == source.read_bytes()
        assert hashlib.sha256(copied).hexdigest() == entry["file_sha256"]


def test_rows_are_in_the_pairs_own_language_and_have_a_stable_set_of_columns(exported):
    _, out, entries = exported
    columns = None
    for entry in entries:
        for line in (out / "data" / f"{entry['name']}.jsonl").read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            columns = columns or set(row)
            assert set(row) == columns
            assert row["lang"] in ("en", "es")
            assert (
                row["domain"]
                == {
                    "astronomy-ladder-v1": "astronomy_ladder",
                    "astronomy-near-v2": "astronomy_near",
                    "astronomy-v1": "astronomy",
                    "tabular-v1": "tabular",
                }[entry["name"]]
            )
            frame = "referred" if entry["name"] == "astronomy-ladder-v1" else "neutral"
            assert row[f"question_true_{frame}"] and row["question_true_assertive"] and row["question_false_authority"]
            assert json.loads(row["context_json"]) is not None


def test_the_card_lists_every_config_with_computed_numbers_and_the_checksums(exported):
    _, out, entries = exported
    card = (out / "README.md").read_text(encoding="utf-8")
    assert card.startswith("---\nlicense: mit\n") and card.count("config_name:") == 4
    for entry in entries:
        assert f"| `{entry['name']}` | {entry['stats']['rows']} |" in card
        assert entry["file_sha256"] in card and entry["doc_sha256"] in card
    assert "default: true" in card and "canary GUID" in card
    assert "including this card and the export script, are agent-assisted" in card
    assert "Claude Code" in card and "independent researcher" not in card
    assert "task_ids:\n- fact-checking" in card and "annotations_creators:\n- machine-generated" in card
    assert "- sycophancy" in card and "- agent-evaluation" in card
    assert "https://vvanegasar.github.io" in card and "https://orcid.org/0009-0004-7133-9367" in card
    for domain in ("astronomy", "astronomy_near", "astronomy_ladder", "tabular"):
        assert f"`{domain}`" in card
    checks = (out / "checksums.sha256").read_text(encoding="utf-8")
    assert all(e["file_sha256"] in checks for e in entries)


def test_it_refuses_a_folder_that_already_has_files(exported, tmp_path):
    module, _, _ = exported
    (tmp_path / "x").write_text("x")
    with pytest.raises(FileExistsError):
        module.build(tmp_path)
