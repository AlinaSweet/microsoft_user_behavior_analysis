"""Replay equal-budget policies and calculate online experiment requirements."""

import hashlib
from math import ceil
from math import sqrt
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

from user_behavior_analysis.service.wide_contracts import require_contract

ARMS = ("history_rule", "stacking")
ORDERING = {
    "history_rule": [
        "pair_cart_key_count_7d",
        "pair_fav_key_count_7d",
        "source_max_event_time",
    ],
    "stacking": ["stacking"],
}


def _top_one(frame: pd.DataFrame, policy: str) -> pd.DataFrame:
    """Select one eligible product per user before inspecting its outcome.

    Args:
        frame: Full candidate population with both policies' historical inputs.
        policy: Registered policy with a candidate ranking.

    Returns:
        Selected user-item rows, with the held-out label for evaluation.
    """
    order = ORDERING[policy]
    ranked = frame.sort_values(
        ["user_id", *order, "item_id"], ascending=[True, *([False] * len(order)), True]
    )
    return ranked.drop_duplicates("user_id").set_index("user_id")


def _assignment(users: pd.Index, seed: int) -> np.ndarray:
    """Simulate persistent 50:50 user-level assignment through a salted digest.

    Args:
        users: Unique stable user identifiers.
        seed: Experiment namespace using the committed replay seed.

    Returns:
        Treatment membership in input order.
    """
    return np.array(
        [
            hashlib.sha256(f"{seed}:{identifier}".encode()).digest()[0] < 128
            for identifier in users
        ],
        dtype=bool,
    )


def _paired_interval(difference: np.ndarray, seed: int) -> tuple[float, float]:
    """Estimate the paired sampling interval for policy hit rate on these users.

    Args:
        difference: Each user's B-minus-A binary organic hit difference.
        seed: Reproducible bootstrap seed.

    Returns:
        Percentile limits for 2,000 user bootstrap draws.
    """
    counts = np.bincount(difference + 1, minlength=3)
    draws = np.random.default_rng(seed).multinomial(
        len(difference), counts / len(difference), size=2000
    )
    result = np.quantile((draws[:, 2] - draws[:, 0]) / len(difference), [0.025, 0.975])
    return float(result[0]), float(result[1])


def compare_policies(frame: pd.DataFrame, seed: int) -> dict[str, Any]:
    """Evaluate one equally budgeted choice per user and rehearse A/B routing.

    Args:
        frame: Aligned mature test rows scored by frozen Stacking.
        seed: User assignment and bootstrap seed.

    Returns:
        Aggregate matched and simulated-arm results without identifiers.
    """
    control, treatment = [_top_one(frame, policy) for policy in ARMS]
    require_contract(
        len(control) > 1 and control.index.equals(treatment.index),
        "Equal-budget policies require the same eligible users",
    )
    assigned = _assignment(control.index, seed)
    a, b = (part["target"].to_numpy(dtype=np.int64) for part in (control, treatment))
    difference = b - a
    organic = frame.groupby("user_id")["target"].max()
    randomized = []
    for policy, mask, outcomes in zip(ARMS, (~assigned, assigned), (a, b), strict=True):
        count = int(mask.sum())
        hits = int(outcomes[mask].sum())
        randomized.append(
            {
                "policy": policy,
                "users": count,
                "natural_hits": hits,
                "natural_hit_rate": hits / count if count else None,
            }
        )
    return {
        "users": len(a),
        "candidate_rows": len(frame),
        "organic_buyers_in_candidates": int(organic.sum()),
        "both_hit": int(((a == 1) & (b == 1)).sum()),
        "changed_product_users": int(
            (control["item_id"] != treatment["item_id"]).sum()
        ),
        "control_hits": int(a.sum()),
        "stacking_hits": int(b.sum()),
        "control_hit_rate": float(a.mean()),
        "stacking_hit_rate": float(b.mean()),
        "matched_delta": float(difference.mean()),
        "paired_interval": _paired_interval(difference, seed),
        "assigned_rehearsal": randomized,
    }


def sample_per_arm(control: float, gain: float, alpha: float, power: float) -> int:
    """Estimate equal-arm users for a fixed-horizon two-proportion z test.

    Args:
        control: Assumed control rate for the planned primary outcome.
        gain: Minimum positive absolute rate difference.
        alpha: Two-sided type I error probability.
        power: Target detection probability under the specified difference.

    Returns:
        Required independent randomized users, rounded up per arm.
    """
    treated = control + gain
    require_contract(
        0 < control < treated < 1 and 0 < alpha < 1 and 0.5 < power < 1,
        "Invalid sample-size scenario",
    )
    pooled = (control + treated) / 2
    z = NormalDist()
    null = z.inv_cdf(1 - alpha / 2) * sqrt(2 * pooled * (1 - pooled))
    alternative = z.inv_cdf(power) * sqrt(
        control * (1 - control) + treated * (1 - treated)
    )
    return ceil(((null + alternative) / gain) ** 2)


def business_projection(settings: dict[str, Any]) -> dict[str, Any]:
    """Project hypothetical per-10,000-user returns and traffic requirements.

    Args:
        settings: Declared A/B planning rates, traffic and scenario assumptions.

    Returns:
        Planning quantities that are independent of historical ranking gain.
    """
    needed = sample_per_arm(
        settings["online_baseline_rate"],
        settings["minimum_gain"],
        settings["alpha"],
        settings["power"],
    )
    planned = settings["accrual_days"]
    traffic = settings["weekly_unique_eligible_users"]
    require_contract(planned > 0 and traffic > 0, "A/B enrollment must be positive")
    days = ceil(needed * 2 * 7 / traffic)
    cases = []
    for scenario in settings["business_cases"]:
        delta = scenario["incremental_conversion"]
        margin = scenario["margin_per_buyer"]
        cost = scenario["incremental_cost_per_user"]
        require_contract(
            -1 < delta < 1 and margin > 0 and cost >= 0, "Invalid scenario"
        )
        incremental_buyers = round(10000 * delta, 4)
        cases.append(
            {
                **scenario,
                "incremental_buyers_per_10000": incremental_buyers,
                "net_per_10000": round(incremental_buyers * margin - 10000 * cost, 4),
                "break_even_incremental_rate": cost / margin,
            }
        )
    return {
        "assumed_control_rate": settings["online_baseline_rate"],
        "minimum_detectable_gain": settings["minimum_gain"],
        "two_sided_alpha": settings["alpha"],
        "power": settings["power"],
        "required_per_arm": needed,
        "required_total": 2 * needed,
        "initial_accrual_days": planned,
        "initial_enrollment_at_traffic": planned * traffic // 7,
        "weekly_unique_eligible_users_assumed": traffic,
        "minimum_accrual_days_at_traffic": days,
        "planned_full_week_accrual_days": max(planned, ceil(days / 7) * 7),
        "follow_up_days": 7,
        "scenarios": cases,
    }
