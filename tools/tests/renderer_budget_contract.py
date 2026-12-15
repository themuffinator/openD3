#!/usr/bin/env python3
"""Deterministic contract tests for per-map renderer CPU/GPU budgets."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VALIDATION_DIR = ROOT / "tools" / "validation"
if str(VALIDATION_DIR) not in sys.path:
    sys.path.insert(0, str(VALIDATION_DIR))

import renderer_budget_contract as budget


def timing_marker(
    *,
    map_name: str = "game/mars_city1",
    backend: str = "opengl",
    profile: str = "baseline",
    cpu_samples: int = 256,
    cpu: tuple[int, int, int] = (7000, 11000, 14000),
    gpu_available: bool = True,
    gpu_samples: int = 252,
    gpu: tuple[int, int, int] = (5000, 8000, 10000),
) -> str:
    return (
        f"{budget.MARKER_PREFIX} map={map_name} backend={backend} profile={profile} "
        f"cpuSamples={cpu_samples} cpuP50Us={cpu[0]} cpuP95Us={cpu[1]} cpuP99Us={cpu[2]} "
        f"gpuAvailable={int(gpu_available)} gpuSamples={gpu_samples} "
        f"gpuP50Us={gpu[0]} gpuP95Us={gpu[1]} gpuP99Us={gpu[2]}"
    )


def test_engine_marker_source() -> None:
    benchmarks_cpp = (ROOT / "src" / "renderer" / "RendererBenchmarks.cpp").read_text(
        encoding="utf-8", errors="replace"
    )
    expected_format = (
        f'"{budget.MARKER_PREFIX} map=%s backend=%s profile=%s '
        "cpuSamples=%d cpuP50Us=%llu cpuP95Us=%llu cpuP99Us=%llu "
        'gpuAvailable=%d gpuSamples=%d gpuP50Us=%lld gpuP95Us=%lld gpuP99Us=%lld\\n"'
    )
    assert expected_format in benchmarks_cpp, (
        "RendererBenchmarks.cpp must emit the exact versioned OPEND3_FRAME_TIMING_V1 marker"
    )


def test_contract_and_marker() -> None:
    contract, binding = budget.load_contract(budget.DEFAULT_CONTRACT_PATH)
    assert contract["contractId"] == "stock-baseline-targets-v1"
    assert len(contract["budgets"]) == 16
    assert binding["path"] == "tools/validation/renderer_per_map_budgets.json"
    assert not Path(binding["path"]).is_absolute()
    assert budget.verify_contract_binding(binding, contract, binding) == []

    for expected_map in (
        "game/mars_city1",
        "game/alphalabs1",
        "game/alphalabs3",
        "game/enpro",
        "game/delta1",
        "game/delta4",
        "game/hell1",
        "game/mp/d3dm1",
    ):
        for backend in budget.SUPPORTED_BACKENDS:
            selected = budget.select_budget(contract, expected_map, backend, "baseline")
            assert selected is not None, f"missing Doom 3 budget for {expected_map}/{backend}"

    assert budget.normalize_map_name(r"Game\\Mars_City1.MAP") == "game/mars_city1"
    assert budget.select_budget(contract, "game/mars_city1.map", "Vulkan", "Baseline") is not None

    marker = timing_marker()
    evidence, failures = budget.evaluate_timing_evidence(
        (marker,), contract, "game/mars_city1", "opengl", "baseline"
    )
    assert failures == [] and evidence["status"] == "pass"
    assert evidence["budgetId"] == "mars-city1-opengl-baseline"
    assert evidence["measurement"]["cpu"]["p95Us"] == 11000
    assert evidence["measurement"]["gpu"]["p99Us"] == 10000
    assert (
        budget.verify_recorded_evidence(
            evidence, (marker,), contract, "game/mars_city1", "opengl", "baseline"
        )
        == []
    )

    tampered = json.loads(json.dumps(evidence))
    tampered["measurement"]["cpu"]["p95Us"] = 1
    assert any(
        "differs from verified diagnostics" in failure
        for failure in budget.verify_recorded_evidence(
            tampered, (marker,), contract, "game/mars_city1", "opengl", "baseline"
        )
    )

    # A single console line mirrored once into stdout is accepted, but a
    # command that emits the same marker twice in one authoritative stream is
    # rejected as an ambiguous capture window.
    _, mirrored_failures = budget.parse_timing_evidence((marker, marker))
    assert mirrored_failures == []
    _, duplicate_failures = budget.parse_timing_evidence((marker + "\n" + marker,))
    assert any("contains 2" in failure for failure in duplicate_failures)
    _, conflicting_failures = budget.parse_timing_evidence(
        (marker, timing_marker(cpu=(7000, 12000, 14000)))
    )
    assert any("conflicting" in failure for failure in conflicting_failures)

    _, non_monotonic_cpu = budget.parse_timing_evidence(
        (timing_marker(cpu=(12000, 11000, 14000)),)
    )
    assert any("CPU timing percentiles are not monotonic" in f for f in non_monotonic_cpu)
    _, non_monotonic_gpu = budget.parse_timing_evidence(
        (timing_marker(gpu=(9000, 8000, 10000)),)
    )
    assert any("GPU timing percentiles are not monotonic" in f for f in non_monotonic_gpu)
    _, negative_gpu = budget.parse_timing_evidence(
        (timing_marker(gpu=(-1, 8000, 10000)),)
    )
    assert any("negative percentile" in f for f in negative_gpu)

    for changed, fragment in (
        ({"expected_map": "game/hell1"}, "does not match expected"),
        ({"expected_backend": "vulkan"}, "timing backend"),
        ({"expected_profile": "modern"}, "timing profile"),
    ):
        _, identity_failures = budget.evaluate_timing_evidence(
            (marker,),
            contract,
            changed.get("expected_map", "game/mars_city1"),
            changed.get("expected_backend", "opengl"),
            changed.get("expected_profile", "baseline"),
        )
        assert any(fragment in failure for failure in identity_failures)

    _, missing_budget_failures = budget.evaluate_timing_evidence(
        (timing_marker(map_name="game/unknown_map"),),
        contract,
        "game/unknown_map",
        "opengl",
        "baseline",
    )
    assert any("no exact per-map budget" in failure for failure in missing_budget_failures)

    unavailable = timing_marker(
        gpu_available=False, gpu_samples=0, gpu=(-1, -1, -1)
    )
    _, unavailable_failures = budget.evaluate_timing_evidence(
        (unavailable,), contract, "game/mars_city1", "opengl", "baseline"
    )
    assert "required GPU frame timing is unavailable" in unavailable_failures
    _, malformed_unavailable = budget.parse_timing_evidence(
        (timing_marker(gpu_available=False, gpu_samples=1, gpu=(-1, -1, -1)),)
    )
    assert any("zero samples" in failure for failure in malformed_unavailable)

    _, sample_failures = budget.evaluate_timing_evidence(
        (timing_marker(cpu_samples=119, gpu_samples=63),),
        contract,
        "game/mars_city1",
        "opengl",
        "baseline",
    )
    assert any("CPU samples" in failure for failure in sample_failures)
    assert any("GPU samples" in failure for failure in sample_failures)
    _, threshold_failures = budget.evaluate_timing_evidence(
        (timing_marker(cpu=(7000, 20001, 28001), gpu=(5000, 20001, 28001)),),
        contract,
        "game/mars_city1",
        "opengl",
        "baseline",
    )
    assert sum("exceeds" in failure for failure in threshold_failures) == 4


def test_schema_rejection(base: Path) -> None:
    contract, binding = budget.load_contract(budget.DEFAULT_CONTRACT_PATH)

    for field, bad_value, expected in (
        ("contractId", "wrong-contract-v1", "binding differs"),
        ("path", "tools/validation/wrong.json", "binding differs"),
        ("sha256", "not-a-sha256", "SHA-256 is malformed"),
    ):
        altered = dict(binding)
        altered[field] = bad_value
        assert any(
            expected in failure
            for failure in budget.verify_contract_binding(altered, contract, binding)
        )

    payload = json.loads(budget.DEFAULT_CONTRACT_PATH.read_text(encoding="utf-8"))
    payload["budgets"].append(dict(payload["budgets"][0]))
    duplicate = base / "duplicate.json"
    duplicate.write_text(json.dumps(payload), encoding="utf-8")
    try:
        budget.load_contract(duplicate)
    except ValueError as exc:
        assert "duplicate budget id" in str(exc)
    else:
        raise AssertionError("duplicate contract identity must fail")

    payload = json.loads(budget.DEFAULT_CONTRACT_PATH.read_text(encoding="utf-8"))
    payload["budgets"][0]["gpu"]["required"] = False
    optional_gpu = base / "optional-gpu.json"
    optional_gpu.write_text(json.dumps(payload), encoding="utf-8")
    try:
        budget.load_contract(optional_gpu)
    except ValueError as exc:
        assert "gpu.required must be true" in str(exc)
    else:
        raise AssertionError("promotion budget must fail closed on unavailable GPU timing")

    payload = json.loads(budget.DEFAULT_CONTRACT_PATH.read_text(encoding="utf-8"))
    payload["budgets"][0]["cpu"]["p99Us"] = 10000
    inverted_percentiles = base / "inverted.json"
    inverted_percentiles.write_text(json.dumps(payload), encoding="utf-8")
    try:
        budget.load_contract(inverted_percentiles)
    except ValueError as exc:
        assert "greater than or equal to p95Us" in str(exc)
    else:
        raise AssertionError("inverted p99/p95 thresholds must fail")


def main() -> None:
    test_engine_marker_source()
    test_contract_and_marker()
    temp_parent = ROOT / ".tmp" / "renderer-budget-tests"
    temp_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="contract-", dir=temp_parent) as raw:
        test_schema_rejection(Path(raw))
    print("renderer_budget_contract: ok")


if __name__ == "__main__":
    main()
