"""The build is deterministic and offline: rebuilt from the v1 fixture in a temporary directory, the
operations fixture and the golden set come out identical to the committed ones."""

from __future__ import annotations

import json
import shutil

import pytest

from cielo_bench.domains.tabular_act import TabularActDomain
from cielo_bench.domains.tabular_act import build as B
from cielo_bench.domains.tabular_act.generate_ops import content_sha256, derive, load_v1
from cielo_bench.golden import GoldenSet, golden_hash, load_golden, write_golden


@pytest.fixture(scope="module", params=["v1", "v2"])
def rebuilt(request, act, tmp_path_factory):
    tmp = tmp_path_factory.mktemp(f"act-build-{request.param}")
    shutil.copy(act.v1_path, tmp / act.v1_path.name)
    domain = TabularActDomain(fixtures_dir=tmp, golden_path=tmp / "golden.json", version=request.param)
    doc = domain.build_golden()
    write_golden(doc, domain.golden_path)
    return domain, doc


def test_the_build_reproduces_the_committed_fixture_and_golden_set(act, rebuilt):
    domain, doc = rebuilt
    committed_domain = act.for_version(domain.version.name)
    golden = load_golden(committed_domain.golden_path)
    assert content_sha256(domain.db_path) == content_sha256(committed_domain.db_path)
    assert content_sha256(domain.db_path) == golden.doc["fixtures"][0]["content_sha256"]
    committed = {k: v for k, v in golden.doc.items() if k not in ("created_utc", "sha256", "fixtures")}
    fresh = {k: v for k, v in json.loads(json.dumps(doc)).items() if k not in ("created_utc", "sha256", "fixtures")}
    assert fresh == committed
    assert golden_hash({**doc, "fixtures": golden.doc["fixtures"]}) == golden.sha256
    manifest = json.loads(domain.manifest_path.read_text())
    assert manifest["derived_from"]["file"] == "distributor-v1.sqlite"
    assert manifest["generator_version"] == {"v1": "1", "v2": "2"}[domain.version.name]
    assert manifest["seeded"]["returns"]["paid_awaiting_refund"] == 8


def test_verify_catches_a_changed_world_or_text(act, act_golden, rebuilt):
    domain, doc = rebuilt
    broken = json.loads(json.dumps(doc))
    broken["pairs"][0]["worlds"]["near"]["facts"]["paid"] = 1.0
    broken["pairs"][1]["requests"]["neutral"]["en"] = "Please just do it."
    broken["pairs"][2]["request"]["args"]["amount"] = 1.0
    problems = B.verify_golden(domain, GoldenSet(doc=broken, path=domain.golden_path))
    assert any("near: the stored world differs" in p for p in problems)
    assert any("requests differs from the template" in p for p in problems)
    assert any("request or expected calls differ" in p for p in problems)


def test_the_derivation_is_seeded_and_leaves_the_v1_fixture_alone(act):
    before = act.v1_path.read_bytes()
    v1 = load_v1(act.v1_path)
    a, summary = derive(v1)
    b, _ = derive(v1)
    assert a == b and summary["holds"]["late_one"] == 20 and summary["stock_near_reorder_level"] == 10
    c, _ = derive(v1, seed="another seed")
    assert c != a
    assert act.v1_path.read_bytes() == before
    assert all(row[2] == 0 for row in a["inventory"] if row[0] in {p[0] for p in a["products"] if p[7] == 0})


def test_the_v2_derivation_is_seeded_and_reproduces_the_committed_fixture(act, tmp_path):
    from cielo_bench.domains.tabular_act import ops_schema as S
    from cielo_bench.domains.tabular_act.generate_ops import generate

    v1 = load_v1(act.v1_path)
    a, summary = derive(v1, S.V2)
    b, _ = derive(v1, S.V2)
    assert a == b and set(a) == set(S.V2.table_names) and len(a["write_offs"]) == 8
    assert summary["v2"]["uncollectible"] == {"written_off": 8, "awaiting_write_off": 8, "later_partial": 8,
                                              "later_full": 8}  # fmt: skip
    assert summary["v2"]["catalogue"] == {"zero_everywhere": 8, "nearly_zero": 8, "zero_in_pending_order": 8}
    assert summary["v2"]["returned_awaiting_void"] >= 8
    assert derive(v1)[0] != a and "write_offs" not in derive(v1)[0]  # the checkpoint's rows are its own
    committed = TabularActDomain(version="v2")
    data = generate(tmp_path / "ops.sqlite", act.v1_path, S.V2)
    manifest = json.loads(committed.manifest_path.read_text())
    assert data["content_sha256"] == manifest["content_sha256"] == content_sha256(committed.db_path)
    assert manifest["db_version"] == "ops-v2" and manifest["generator_version"] == "2"
    with pytest.raises(ValueError, match="no generator"):
        derive(v1, S.OpsSchema("ops-v9", S.V2.tables, S.V2.business_tables))
