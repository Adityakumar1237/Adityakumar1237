from threat_engine import (
    calculate_threat_score,
    risk_level
)

filename = input(
    "Enter Filename: "
)

score, indicators = (
    calculate_threat_score(
        filename
    )
)

print("\nIndicators:\n")

for item in indicators:

    print(item)

print(
    f"\nThreat Score: {score}"
)

print(
    f"Risk Level: "
    f"{risk_level(score)}"
)