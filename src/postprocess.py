from datetime import date
from typing import Any


def enrich_and_sort_visits(extraction_payload: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Validates post-op dates, sorts deterministically by eye and chronology,
    and computes PtIDDOS, POD, POV, and Order.
    """
    raw_visits = extraction_payload.get("postoperative_visits", [])
    valid_visits: list[dict[str, Any]] = []

    for visit in raw_visits:
        dos_str = visit.get("dos")
        visit_str = visit.get("visit_date")
        if not dos_str or not visit_str:
            continue

        dos_dt = date.fromisoformat(dos_str)
        visit_dt = date.fromisoformat(visit_str)
        pod = (visit_dt - dos_dt).days

        # Guardrail: exclude pre-operative visits if extracted by mistake
        if pod < 0:
            continue

        visit["_dos_dt"] = dos_dt
        visit["_visit_dt"] = visit_dt
        visit["pod"] = pod
        valid_visits.append(visit)

    # Sort Right Eye (0) before Left Eye (1), then oldest to newest
    valid_visits.sort(key=lambda v: (v["eye_id"], v["_visit_dt"]))

    enriched_rows: list[dict[str, Any]] = []
    pov_counters: dict[int, int] = {0: 0, 1: 0}

    for order_idx, visit in enumerate(valid_visits, start=1):
        eye_id = int(visit["eye_id"])
        pt_id = str(visit["pt_id"]).strip()

        pov_counters[eye_id] = pov_counters.get(eye_id, 0) + 1

        # Clean up temporary sort keys and attach deterministic fields
        visit.pop("_dos_dt", None)
        visit.pop("_visit_dt", None)

        enriched_rows.append(
            {
                "Order": order_idx,
                "Pt ID": pt_id,
                "EyeID": eye_id,
                "PtIDDOS": f"{pt_id}{eye_id}",
                "DOS": visit["dos"],
                "Post-op visit date": visit["visit_date"],
                "POD": visit["pod"],
                "POV": pov_counters[eye_id],
                **visit,
            }
        )

    return enriched_rows