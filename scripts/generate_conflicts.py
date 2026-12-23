import pandas as pd
from pathlib import Path

# Define metadata directory
metadata_dir = Path("data/metadata")

# Load master fact sheet
facts = pd.read_csv(
    metadata_dir / "facts.csv",
    keep_default_na=False
)

# Define conflict scenarios and expected behaviour
conflict_rules = {

    "C1": {
        "type": "version_conflict",
        "is_conflict": True,
        "resolution": "prefer_latest_version",
        "preferred_fact": "F004",
        "expected_behavior": (
            "Explain that version 1.0 specifies 5 attempts "
            "while version 2.0 specifies 3 attempts. "
            "Use 3 attempts for the current policy."
        )
    },

    "C2": {
        "type": "date_conflict",
        "is_conflict": True,
        "resolution": "prefer_latest_date",
        "preferred_fact": "F023",
        "expected_behavior": (
            "Explain that the older billing FAQ specifies "
            "30 days while the newer billing policy "
            "specifies 14 days. Use the newer policy."
        )
    },

    "C3": {
        "type": "environment_difference",
        "is_conflict": False,
        "resolution": "clarify_environment",
        "preferred_fact": "",
        "expected_behavior": (
            "Production allows 600 requests per minute "
            "per workspace and staging allows 100. "
            "Ask which environment applies if unspecified."
        )
    },

    "C4": {
        "type": "direct_contradiction",
        "is_conflict": True,
        "resolution": "report_conflict",
        "preferred_fact": "",
        "expected_behavior": (
            "Report both 30-minute and 60-minute session "
            "timeouts with citations. Do not select one "
            "without additional authoritative evidence."
        )
    },

    "C5": {
        "type": "version_conflict",
        "is_conflict": True,
        "resolution": "prefer_latest_version",
        "preferred_fact": "F040",
        "expected_behavior": (
            "Explain that version 2.0 allows 50 MB "
            "while version 2.1 allows 100 MB. "
            "Use 100 MB for the latest version."
        )
    },

    "N1": {
        "type": "role_difference",
        "is_conflict": False,
        "resolution": "differentiate_roles",
        "preferred_fact": "",
        "expected_behavior": (
            "Non-admin user passwords expire after "
            "90 days and administrator passwords "
            "expire after 60 days."
        )
    },

    "N2": {
        "type": "subscription_difference",
        "is_conflict": False,
        "resolution": "differentiate_subscriptions",
        "preferred_fact": "",
        "expected_behavior": (
            "Monthly subscriptions renew monthly "
            "and annual subscriptions renew yearly."
        )
    },

    "N3": {
        "type": "plan_difference",
        "is_conflict": False,
        "resolution": "differentiate_plans",
        "preferred_fact": "",
        "expected_behavior": (
            "Starter plan provides 10 GB and "
            "Pro plan provides 100 GB of storage."
        )
    }
}

# Validate input
assert facts["fact_id"].is_unique
assert len(facts) == 50

existing_pairs = set(facts["pair_id"]) - {""}

assert existing_pairs == set(conflict_rules)

# Store generated conflict records
conflicts = []

# Process each scenario
for pair_id, rule in conflict_rules.items():

    # Retrieve matching facts
    pair = facts[facts["pair_id"] == pair_id]

    if len(pair) != 2:
        raise ValueError(
            f"{pair_id} must contain exactly two facts."
        )

    fact_a = pair.iloc[0]
    fact_b = pair.iloc[1]

    # Validate preferred fact
    preferred = rule["preferred_fact"]

    if preferred and preferred not in pair["fact_id"].values:
        raise ValueError(
            f"Invalid preferred fact for {pair_id}"
        )

    # Create conflict mapping
    conflicts.append({

        "conflict_id": pair_id,

        "topic": fact_a["fact"],

        "fact_a_id": fact_a["fact_id"],
        "fact_b_id": fact_b["fact_id"],

        "document_a": fact_a["document"],
        "document_b": fact_b["document"],

        "value_a": fact_a["value"],
        "value_b": fact_b["value"],

        "scope_a": fact_a["scope"],
        "scope_b": fact_b["scope"],

        "version_a": fact_a["version"],
        "version_b": fact_b["version"],

        "date_a": fact_a["date"],
        "date_b": fact_b["date"],

        "conflict_type": rule["type"],

        "is_conflict": rule["is_conflict"],

        "resolution_strategy": rule["resolution"],

        "preferred_fact": preferred,

        "expected_behavior": rule["expected_behavior"]
    })

# Convert to DataFrame
conflict_df = pd.DataFrame(conflicts)

# Validate generated dataset
assert len(conflict_df) == 8
assert conflict_df["conflict_id"].is_unique
assert conflict_df["is_conflict"].sum() == 4

# Save CSV
output_path = metadata_dir / "conflicts.csv"

conflict_df.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig",
    lineterminator="\n"
)

# Print results
print("=" * 50)
print("CONFLICT MAPPING GENERATED SUCCESSFULLY")
print("=" * 50)

print(f"Total scenarios: {len(conflict_df)}")

print(
    f"Genuine conflicts: "
    f"{conflict_df['is_conflict'].sum()}"
)

print(
    f"Non-conflicting scenarios: "
    f"{(~conflict_df['is_conflict']).sum()}"
)

print(f"Saved to: {output_path}")

print("\nConflict Summary:\n")

print(
    conflict_df[
        [
            "conflict_id",
            "conflict_type",
            "is_conflict",
            "resolution_strategy"
        ]
    ].to_string(index=False)
)
