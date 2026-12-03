#!/usr/bin/env python3
"""Submit the validated NV-center Ramsey scan to a free qBraid simulator.

The script deliberately refuses submission unless the selected device is a
zero-priced simulator, is online, and accepts the requested shot count. The
qBraid API key is read only at runtime from the approved local secret file.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from qbraid.runtime import QbraidProvider
from qbraid.transpiler import transpile as qbraid_transpile
from qiskit import QuantumCircuit

ARTIFACT_DIRECTORY = Path(__file__).resolve().parent
DEFAULT_REFERENCE_PATH = ARTIFACT_DIRECTORY.parent / "stageG" / "nv_ramsey_result.json"
DEFAULT_OUTPUT_PATH = ARTIFACT_DIRECTORY / "ramsey_qbraid_job.json"
API_KEY_PATH = Path.home() / ".config" / "devin" / "secrets" / "qbraid-api-key.txt"

DEFAULT_DEVICE_QRN = "qbraid:qbraid:sim:qir-sv"
DEFAULT_SHOTS = 2000
JOB_RESULT_TIMEOUT_SECONDS = 300
SECONDS_PER_MICROSECOND = 1.0e-6
GAMMA_NV_HZ_PER_TESLA = 28.024e9  # Standard NV electron gyromagnetic ratio in Hz/T.
RADIANS_PER_CYCLE = 2.0 * math.pi  # Exact conversion from cycles to radians.
ZERO_CREDITS = 0.0
SIMULATOR_SEED = 20261203  # Fixed seed for reproducible qir-sv sampling.
PRICING_FIELDS = ("perTask", "perShot", "perMinute")
COMPARISON_TOLERANCE_PROBABILITY = 0.02  # Two percentage points, conservative for 2,000-shot sampling.


def distribution_version(distribution_name: str) -> str | None:
    """Return an installed Python distribution version, or None when absent."""
    try:
        return version(distribution_name)
    except PackageNotFoundError:
        return None


def utc_now_iso() -> str:
    """Return the current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


def read_api_key() -> str:
    """Read the qBraid API key without echoing or persisting it elsewhere."""
    try:
        api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise RuntimeError(f"Unable to read qBraid API key file at {API_KEY_PATH}") from exc
    if not api_key:
        raise RuntimeError(f"qBraid API key file at {API_KEY_PATH} is empty")
    return api_key


def json_safe(value: Any) -> Any:
    """Convert SDK, pydantic, datetime, and Decimal values into JSON-safe data."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [json_safe(item) for item in value]
    if hasattr(value, "model_dump"):
        return json_safe(value.model_dump(mode="json"))
    return str(value)


def redact_secret(text: str, api_key: str) -> str:
    """Remove the API key if it unexpectedly appears in serialized output."""
    return text.replace(api_key, "<redacted-qbraid-api-key>")


def write_json_sanitized(path: Path, payload: dict[str, Any], api_key: str) -> None:
    """Write JSON after applying the secret-redaction guard."""
    serialized = json.dumps(payload, indent=2, sort_keys=True)
    path.write_text(redact_secret(serialized, api_key) + "\n", encoding="utf-8")


def load_reference(reference_path: Path) -> dict[str, Any]:
    """Load the validated local Ramsey reference artifact."""
    if not reference_path.exists():
        raise FileNotFoundError(
            f"Local Ramsey reference is missing: {reference_path}. "
            "Run artifacts/stageG/nv_ramsey_simulation.py first."
        )
    reference_data = json.loads(reference_path.read_text(encoding="utf-8"))
    fringe_scan = reference_data.get("fringe_scan")
    if not isinstance(fringe_scan, list) or not fringe_scan:
        raise ValueError(f"Local Ramsey reference has no non-empty fringe_scan: {reference_path}")
    return reference_data


def build_ramsey_circuit(phase_radians: float) -> QuantumCircuit:
    """Build the one-qubit H-phase-H Ramsey circuit for one scan point."""
    circuit = QuantumCircuit(1, 1)
    circuit.h(0)  # First pi/2 pulse.
    circuit.p(phase_radians, 0)  # Free-precession phase accumulation.
    circuit.h(0)  # Second pi/2 pulse.
    circuit.measure(0, 0)
    return circuit


def build_scan_points(reference_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Reconstruct scan points and exact circuit phases from the local reference."""
    evolution_time_seconds = float(reference_data["evolution_time_us"]) * SECONDS_PER_MICROSECOND
    scan_points = []
    for point_index, local_point in enumerate(reference_data["fringe_scan"]):
        field_tesla = float(local_point["field_T"])
        phase_radians = RADIANS_PER_CYCLE * GAMMA_NV_HZ_PER_TESLA * field_tesla * evolution_time_seconds
        ideal_population_zero = (1.0 + math.cos(phase_radians)) / 2.0
        circuit = build_ramsey_circuit(phase_radians)
        qasm3_program = qbraid_transpile(circuit, "qasm3")
        scan_points.append(
            {
                "point_index": point_index,
                "field_tesla": field_tesla,
                "phase_radians": phase_radians,
                "ideal_population_zero": ideal_population_zero,
                "local_population_zero": float(local_point["population0"]),
                "circuit_depth": circuit.depth(),
                "circuit_operations": {name: int(count) for name, count in circuit.count_ops().items()},
                "qasm3_program": qasm3_program,
            }
        )
    return scan_points


def pricing_is_zero(pricing: Any) -> bool:
    """Return True only when every explicit qBraid pricing component is zero."""
    if not isinstance(pricing, dict):
        return False
    try:
        return all(float(pricing.get(field)) == ZERO_CREDITS for field in PRICING_FIELDS)
    except (TypeError, ValueError):
        return False


def validate_free_simulator(client: Any, device: Any, device_qrn: str, shots: int) -> dict[str, Any]:
    """Validate free-simulator status, shot limits, and pre-submission cost."""
    device_model = client.get_device(device_qrn)
    device_data = json_safe(device_model)
    errors = []

    if device_data.get("deviceType") != "SIMULATOR":
        errors.append("selected device is not a simulator")
    if device_data.get("directAccess") is not True:
        errors.append("selected device is not direct-access through qBraid")
    if str(device_data.get("status")).upper() != "ONLINE":
        errors.append(f"selected device is not online: {device_data.get('status')}")
    if not pricing_is_zero(device_data.get("pricing")):
        errors.append(f"selected device is not explicitly zero-priced: {device_data.get('pricing')}")

    min_shots = device_data.get("minShots")
    max_shots = device_data.get("maxShots")
    if min_shots is None or max_shots is None:
        errors.append("selected device does not publish explicit min/max shot limits")
    elif not int(min_shots) <= shots <= int(max_shots):
        errors.append(f"requested shots {shots} outside published range [{min_shots}, {max_shots}]")

    if device_data.get("numberQubits") is not None and int(device_data["numberQubits"]) < 1:
        errors.append("selected device does not support the one-qubit Ramsey circuit")

    try:
        estimate = client.estimate_cost(device_qrn, shots=shots)
        estimate_data = json_safe(estimate)
    except Exception as exc:
        estimate_data = {"error_type": type(exc).__name__, "error_message": str(exc)}
        errors.append("cost estimate could not be obtained")
    else:
        if estimate_data.get("pricingAvailable") is not True:
            errors.append(f"pricing is not available for cost verification: {estimate_data}")
        elif float(estimate_data.get("estimatedCost")) != ZERO_CREDITS:
            errors.append(f"estimated cost is nonzero: {estimate_data.get('estimatedCost')} credits")

    validation = {
        "device_data": device_data,
        "cost_estimate_at_requested_shots": estimate_data,
        "errors": errors,
        "eligible_for_free_submission": not errors,
    }
    if errors:
        raise RuntimeError("Free-simulator validation failed: " + "; ".join(errors))
    if str(device.status()).upper() not in {"ONLINE", "DEVICESTATUS.ONLINE"}:
        raise RuntimeError(f"Live device status check failed: {device.status()}")
    return validation


def extract_job_record(job: Any, result: Any, counts: dict[str, int], submission: dict[str, Any]) -> dict[str, Any]:
    """Extract non-secret, evidence-relevant fields from a completed qBraid job."""
    metadata = job.metadata()
    selected_metadata_keys = (
        "jobQrn",
        "deviceQrn",
        "vendor",
        "provider",
        "status",
        "experimentType",
        "queuePosition",
        "timeStamps",
        "cost",
        "estimatedCost",
        "shots",
        "numCircuits",
        "runtimeOptions",
        "tags",
        "metadata",
    )
    selected_metadata = {
        key: json_safe(metadata.get(key)) for key in selected_metadata_keys if key in metadata
    }
    return {
        "job_id": str(job.id),
        "device_id": str(result.device_id),
        "success": bool(result.success),
        "counts": {str(bitstring): int(count) for bitstring, count in counts.items()},
        "result_details": json_safe(result.details),
        "job_metadata_selected": selected_metadata,
        "submission": submission,
    }


def probability_zero_from_counts(counts: dict[str, int], shots: int) -> float:
    """Compute the population of measurement outcome zero."""
    return float(counts.get("0", 0)) / float(shots)


def run_cloud_scan(
    device: Any,
    scan_points: list[dict[str, Any]],
    shots: int,
    timeout_seconds: int,
) -> list[dict[str, Any]]:
    """Submit and retrieve one free cloud job per Ramsey scan point."""
    point_results = []
    for scan_point in scan_points:
        point_index = scan_point["point_index"]
        submitted_at_utc = utc_now_iso()
        submitted_monotonic = time.monotonic()
        job = device.run(
            scan_point["qasm3_program"],
            shots=shots,
            name=f"nv-ramsey-p{point_index:02d}",
            tags={
                "project": "resilient-pipes-qbraid",
                "experiment": "nv-ramsey-smoke",
                "point_index": point_index,
            },
            runtime_options={"seed": SIMULATOR_SEED},
            metadata={
                "field_tesla": scan_point["field_tesla"],
                "phase_radians": scan_point["phase_radians"],
                "reference_artifact": "artifacts/stageG/nv_ramsey_result.json",
            },
        )
        job_id = str(job.id)
        result = job.result(timeout=timeout_seconds)
        completed_at_utc = utc_now_iso()
        elapsed_seconds = time.monotonic() - submitted_monotonic
        counts = result.data.get_counts()
        total_count = sum(int(count) for count in counts.values())
        if total_count != shots:
            raise RuntimeError(
                f"Job {job_id} returned {total_count} counts, expected {shots}; refusing silent renormalization."
            )
        cloud_population_zero = probability_zero_from_counts(counts, shots)
        submission = {
            "submitted_at_utc": submitted_at_utc,
            "completed_at_utc": completed_at_utc,
            "submission_to_result_wall_seconds": elapsed_seconds,
            "queue_time_note": "qBraid RuntimeJob exposes createdAt/endedAt/executionDuration but not a separate queue-start timestamp; wall time therefore includes queueing, execution, result retrieval, and polling granularity.",
        }
        job_record = extract_job_record(job, result, counts, submission)
        job_record.update(
            {
                "point_index": point_index,
                "field_tesla": scan_point["field_tesla"],
                "phase_radians": scan_point["phase_radians"],
                "shots": shots,
                "seed": SIMULATOR_SEED,
                "cloud_population_zero": cloud_population_zero,
                "local_population_zero": scan_point["local_population_zero"],
                "ideal_population_zero": scan_point["ideal_population_zero"],
                "absolute_difference_cloud_minus_local": abs(
                    cloud_population_zero - scan_point["local_population_zero"]
                ),
                "signed_difference_cloud_minus_local": cloud_population_zero
                - scan_point["local_population_zero"],
                "absolute_difference_cloud_minus_ideal": abs(
                    cloud_population_zero - scan_point["ideal_population_zero"]
                ),
                "qasm3_program": scan_point["qasm3_program"],
            }
        )
        point_results.append(job_record)
    return point_results


def summarize_comparison(point_results: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute cloud-versus-local and cloud-versus-ideal agreement metrics."""
    cloud_local_differences = [
        float(point["absolute_difference_cloud_minus_local"]) for point in point_results
    ]
    cloud_ideal_differences = [
        float(point["absolute_difference_cloud_minus_ideal"]) for point in point_results
    ]
    mean_cloud_local = sum(cloud_local_differences) / len(cloud_local_differences)
    mean_square_cloud_local = sum(
        difference * difference for difference in cloud_local_differences
    ) / len(cloud_local_differences)
    return {
        "point_count": len(point_results),
        "mean_absolute_difference_cloud_vs_local": mean_cloud_local,
        "max_absolute_difference_cloud_vs_local": max(cloud_local_differences),
        "root_mean_square_difference_cloud_vs_local": math.sqrt(mean_square_cloud_local),
        "mean_absolute_difference_cloud_vs_ideal": sum(cloud_ideal_differences)
        / len(cloud_ideal_differences),
        "max_absolute_difference_cloud_vs_ideal": max(cloud_ideal_differences),
        "all_points_within_tolerance": max(cloud_local_differences)
        <= COMPARISON_TOLERANCE_PROBABILITY,
        "tolerance_probability": COMPARISON_TOLERANCE_PROBABILITY,
        "interpretation": "Differences are finite-shot sampling comparisons, not exact statevector equality; local reference used 4,096 shots and cloud jobs use the shot count recorded here.",
    }


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default=DEFAULT_DEVICE_QRN, help="qBraid device QRN")
    parser.add_argument("--shots", type=int, default=DEFAULT_SHOTS, help="shots per Ramsey point")
    parser.add_argument("--reference", type=Path, default=DEFAULT_REFERENCE_PATH, help="local reference JSON")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH, help="output JSON path")
    parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=JOB_RESULT_TIMEOUT_SECONDS,
        help="per-job result timeout in seconds",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="validate inputs, conversion, device eligibility, and cost without submitting jobs",
    )
    return parser.parse_args()


def main() -> int:
    """Run the free cloud Ramsey scan and write the comparison artifact."""
    arguments = parse_arguments()
    if arguments.shots < 1:
        raise ValueError("shots must be positive")

    api_key = read_api_key()
    reference_data = load_reference(arguments.reference)
    scan_points = build_scan_points(reference_data)
    provider = QbraidProvider(api_key=api_key)
    client = provider.client
    device = provider.get_device(arguments.device)
    validation = validate_free_simulator(client, device, arguments.device, arguments.shots)

    base_payload = {
        "artifact_type": "qbraid_ramsey_smoke_test",
        "created_at_utc": utc_now_iso(),
        "authentication": {
            "method": "QbraidProvider(api_key=<read at runtime from approved secret file>)",
            "key_file_path": str(API_KEY_PATH),
            "key_material_recorded": False,
        },
        "software": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "qbraid_version": distribution_version("qbraid"),
            "qbraid_core_version": distribution_version("qbraid-core"),
            "qiskit_version": distribution_version("qiskit"),
            "qbraid_qir_version": distribution_version("qbraid-qir"),
        },
        "device_qrn": arguments.device,
        "shots_per_point": arguments.shots,
        "simulator_seed": SIMULATOR_SEED,
        "reference_artifact": str(arguments.reference),
        "reference_shots": reference_data.get("shots"),
        "evolution_time_us": reference_data.get("evolution_time_us"),
        "free_device_validation": validation,
        "scan_point_count": len(scan_points),
        "dry_run": bool(arguments.dry_run),
    }

    if arguments.dry_run:
        base_payload["scan_points_prepared"] = [
            {
                key: scan_point[key]
                for key in (
                    "point_index",
                    "field_tesla",
                    "phase_radians",
                    "ideal_population_zero",
                    "local_population_zero",
                    "circuit_depth",
                    "circuit_operations",
                )
            }
            for scan_point in scan_points
        ]
        write_json_sanitized(arguments.output, base_payload, api_key)
        print(f"dry run passed; wrote {arguments.output}")
        return 0

    execution_started_at = utc_now_iso()
    point_results = run_cloud_scan(device, scan_points, arguments.shots, arguments.timeout_seconds)
    execution_completed_at = utc_now_iso()
    comparison = summarize_comparison(point_results)
    job_costs = [
        float(point["job_metadata_selected"].get("cost") or ZERO_CREDITS) for point in point_results
    ]

    payload = {
        **base_payload,
        "execution_started_at_utc": execution_started_at,
        "execution_completed_at_utc": execution_completed_at,
        "jobs": point_results,
        "comparison": comparison,
        "cost": {
            "total_job_cost_credits": sum(job_costs),
            "all_job_costs_zero": all(cost == ZERO_CREDITS for cost in job_costs),
            "pre_submission_estimate_credits": validation["cost_estimate_at_requested_shots"].get(
                "estimatedCost"
            ),
            "currency_note": "qBraid credits; one credit is one cent USD according to qbraid-core schema documentation.",
        },
    }
    write_json_sanitized(arguments.output, payload, api_key)
    print(json.dumps({"job_ids": [point["job_id"] for point in point_results], "comparison": comparison, "cost": payload["cost"]}, indent=2, sort_keys=True))
    print(f"wrote {arguments.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
