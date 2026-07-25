import pandas as pd
import matplotlib.pyplot as plt

FILE_NAME = "funnel_events_sample.csv"

df = pd.read_csv(FILE_NAME)

# Convert timestamp column into datetime format
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Remove duplicate events for the same user and stage
df = df.drop_duplicates(subset=["user_id", "step"])

FUNNEL = [
    "visited_site",
    "signup_started",
    "details_filled",
    "email_verified",
    "purchase_completed"
]

# Funnel Analysis

funnel_data = []

previous_users = None

for stage in FUNNEL:

    current_users = (
        df[df["step"] == stage]["user_id"]
        .nunique()
    )

    if previous_users is None:
        conversion_rate = 100.0
        users_lost = 0
    else:
        conversion_rate = round(
            (current_users / previous_users) * 100,
            2
        )

        users_lost = previous_users - current_users

    funnel_data.append({
        "Stage": stage.replace("_", " ").title(),
        "Users": current_users,
        "Conversion Rate (%)": conversion_rate,
        "Users Lost": users_lost
    })

    previous_users = current_users

result = pd.DataFrame(funnel_data)

# Save Funnel Report

result.to_csv("output.csv", index=False)

print("\n" + "=" * 60)
print("WEBSITE / APP USER FUNNEL ANALYSIS")
print("=" * 60)

print(result)

drop_df = result.iloc[1:]

largest_drop = drop_df.loc[
    drop_df["Users Lost"].idxmax()
]

print("\n" + "=" * 60)
print("BIGGEST DROP-OFF")
print("=" * 60)

print(f"Stage               : {largest_drop['Stage']}")
print(f"Users Lost          : {largest_drop['Users Lost']}")
print(f"Conversion Rate     : {largest_drop['Conversion Rate (%)']}%")

time_report = []

for i in range(len(FUNNEL) - 1):

    current_stage = FUNNEL[i]
    next_stage = FUNNEL[i + 1]

    first = df[df["step"] == current_stage][
        ["user_id", "timestamp"]
    ]

    second = df[df["step"] == next_stage][
        ["user_id", "timestamp"]
    ]

    merged = pd.merge(
        first,
        second,
        on="user_id",
        suffixes=("_current", "_next")
    )

    if len(merged) > 0:

        merged["Minutes"] = (
            merged["timestamp_next"] -
            merged["timestamp_current"]
        ).dt.total_seconds() / 60

        average_time = round(
            merged["Minutes"].mean(),
            2
        )

    else:
        average_time = None

    time_report.append({
        "From Stage": current_stage.replace("_", " ").title(),
        "To Stage": next_stage.replace("_", " ").title(),
        "Average Time (Minutes)": average_time
    })

time_df = pd.DataFrame(time_report)

time_df.to_csv(
    "average_time_between_steps.csv",
    index=False
)

print("\n" + "=" * 60)
print("AVERAGE TIME BETWEEN STAGES")
print("=" * 60)

print(time_df)

plt.figure(figsize=(9, 5))

bars = plt.bar(
    result["Stage"],
    result["Users"]
)

plt.title("Website/App User Funnel Analysis")

plt.xlabel("Funnel Stage")

plt.ylabel("Unique Users")

plt.grid(
    axis="y",
    linestyle="--",
    alpha=0.3
)

# Add labels above bars
for bar in bars:

    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height + 2,
        f"{int(height)}",
        ha="center",
        fontsize=10
    )

plt.tight_layout()

plt.savefig(
    "funnel_chart.png",
    dpi=300
)

plt.show()

print("\n" + "=" * 60)
print("RECOMMENDATION")
print("=" * 60)

print(
    f"""
The largest drop-off occurs at the '{largest_drop['Stage']}' stage.

Recommendation:
- Simplify the user form.
- Reduce mandatory input fields.
- Improve validation messages.
- Add a progress indicator.
- Enable autofill where possible.

Improving this stage is likely to increase the overall
conversion rate of the funnel.
"""
)

print("=" * 60)
print("Analysis completed successfully.")
print("=" * 60)

print("\nGenerated Files:")
print("✔ output.csv")
print("✔ average_time_between_steps.csv")
print("✔ funnel_chart.png")