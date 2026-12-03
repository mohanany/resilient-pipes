#!/usr/bin/env python3
"""Inventory qBraid runtime devices without recording credential material.

The API key is read from the approved local secret file only at runtime and is
never printed. The output JSON is additionally passed through a redaction guard
before it is written.
"""
from __future__ import annotations

import json
import platform
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from qbraid.runtime import QbraidProvider

ARTIFACT_DIRECTORY = Path(__file__).resolve().parent
OUTPUT_PATH = ARTIFACT_DIRECTORY / "device_inventory.json"
API_KEY_PATH = Path.home() / ".config" / "devin" / "secrets" / "qbraid-api-key.txt"

# Public qBraid documentation states that the free QIR state-vector simulator
# accepts up to 2,000 shots. The same shot count is used as a conservative
# probe when asking the API for simulator cost estimates.
SHOT_COUNT_FOR_COST_PROBE = 2000
ZERO_PRICE = 0.0
PRICING_FIELDS = ("perTask", "perShot", "perMinute")


def distribution_version(distribution_name: str) -> str | None:
    """Return an installed Python distribution version, or None when absent."""
    try:
        return version(distribution_name)
    except PackageNotFoundError:
        return None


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
    """Convert SDK and pydantic values into JSON-serializable data."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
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


def pricing_is_zero(pricing: Any) -> bool:
    """Return True only when all explicit qBraid pricing components are zero."""
    if not isinstance(pricing, dict):
        return False
    try:
        return all(float(pricing.get(field)) == ZERO_PRICE for field in PRICING_FIELDS)
    except (TypeError, ValueError):
        return False


def estimate_cost_if_simulator(client: Any, device_data: dict[str, Any]) -> dict[str, Any] | None:
    """Estimate simulator cost at the documented free-simulator shot probe."""
    if device_data.get("deviceType") != "SIMULATOR":
        return None
    device_qrn = device_data.get("qrn")
    if not device_qrn:
        return None
    try:
        estimate = client.estimate_cost(device_qrn, shots=SHOT_COUNT_FOR_COST_PROBE)
        return json_safe(estimate)
    except Exception as exc:  # The inventory should record API limitations, not hide them.
        return {
            "error_type": type(exc).__name__,
            "error_message": str(exc),
            "shots": SHOT_COUNT_FOR_COST_PROBE,
        }


def build_device_record(device_model: Any, client: Any) -> dict[str, Any]:
    """Build a sanitized inventory record for one qBraid runtime device."""
    device_data = json_safe(device_model)
    pricing = device_data.get("pricing")
    zero_priced = pricing_is_zero(pricing)
    device_type = device_data.get("deviceType")

    if device_type == "SIMULATOR" and zero_priced:
        cost_class = "free_simulator_by_zero_pricing"
    elif device_type == "SIMULATOR":
        cost_class = "simulator_paid_or_pricing_unknown"
    else:
        cost_class = "non_simulator_not_eligible_under_free_only_rule"

    return {
        "qrn": device_data.get("qrn"),
        "name": device_data.get("name"),
        "vendor": device_data.get("vendor"),
        "device_type": device_type,
        "status": device_data.get("status"),
        "status_message": device_data.get("statusMsg"),
        "direct_access": device_data.get("directAccess"),
        "num_qubits": device_data.get("numberQubits"),
        "run_input_types": device_data.get("runInputTypes"),
        "noise_models": device_data.get("noiseModels"),
        "min_shots": device_data.get("minShots"),
        "max_shots": device_data.get("maxShots"),
        "queue_depth": device_data.get("queueDepth"),
        "average_queue_time_seconds": device_data.get("avgQueueTime"),
        "pricing": pricing,
        "pricing_model": device_data.get("pricingModel"),
        "cost_class": cost_class,
        "cost_estimate_at_probe_shots": estimate_cost_if_simulator(client, device_data),
        "raw_schema_record": device_data,
    }


def main() -> int:
    """Authenticate, inventory devices, and write the sanitized JSON artifact."""
    api_key = read_api_key()
    provider = QbraidProvider(api_key=api_key)
    client = provider.client

    retrieved_at = datetime.now(timezone.utc).isoformat()
    runtime_devices = client.list_devices(include_retired=False)
    direct_devices = [device for device in runtime_devices if getattr(device, "directAccess", False)]
    records = [build_device_record(device, client) for device in direct_devices]

    free_simulators = [
        record for record in records if record["cost_class"] == "free_simulator_by_zero_pricing"
    ]
    online_free_simulators = [
        record for record in free_simulators if str(record.get("status")).upper() == "ONLINE"
    ]

    payload = {
        "artifact_type": "qbraid_device_inventory",
        "retrieved_at_utc": retrieved_at,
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
        "cost_probe": {
            "shots": SHOT_COUNT_FOR_COST_PROBE,
            "basis": "qBraid documentation identifies qbraid:qbraid:sim:qir-sv as a free 30-qubit QIR state-vector simulator with a 2,000-shot maximum.",
        },
        "summary": {
            "direct_access_device_count": len(records),
            "free_simulator_count": len(free_simulators),
            "online_free_simulator_count": len(online_free_simulators),
            "free_simulator_qrns": [record["qrn"] for record in free_simulators],
            "online_free_simulator_qrns": [record["qrn"] for record in online_free_simulators],
        },
        "devices": records,
    }

    serialized = json.dumps(payload, indent=2, sort_keys=True)
    OUTPUT_PATH.write_text(redact_secret(serialized, api_key) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2, sort_keys=True))
    print(f"wrote {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
