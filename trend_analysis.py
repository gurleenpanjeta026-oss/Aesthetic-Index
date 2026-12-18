
import pandas as pd


def calculate_momentum(data, aesthetics):

    # Keep complete weeks only
    complete = data[
        (data["Week"] >= "2025-12-01") &
        (
            data["Week"] + pd.Timedelta(days=6)
            <= pd.Timestamp("2026-11-30")
        )
    ].sort_values("Week")

    results = []

    for aesthetic in aesthetics:

        # Average interest in the latest 4 complete weeks
        recent = complete[aesthetic].iloc[-4:].mean()

        # Average interest in the previous 4 weeks
        previous = complete[aesthetic].iloc[-8:-4].mean()

        # Calculate percentage growth
        if previous > 0:

            growth = ((recent - previous) / previous) * 100

        else:

            growth = None

        # Classify each trend
        if growth is None:
            status = "Insufficient baseline"

        elif growth > 10:
            status = "Rising"

        elif growth < -10:
            status = "Cooling"

        else:
            status = "Stable"

        results.append({
            "Aesthetic": aesthetic,
            "Recent Interest": round(recent, 2),
            "Previous Interest": round(previous, 2),
            "Growth (%)": round(growth, 2) if growth is not None else None,
            "Status": status
        })

    return pd.DataFrame(results)

# COMBINE GOOGLE TRENDS DATASETS

def load_combined_trends():

    batches = []

    # Read and clean all three files
    for number in range(1, 4):

        filename = f"trends_worldwide_batch{number}.csv"

        data = pd.read_csv(filename, skiprows=2)

        data.columns = data.columns.str.replace(
            ": (Worldwide)", "", regex=False
        )

        data["Week"] = pd.to_datetime(data["Week"])

        data = data.set_index("Week")

        batches.append(data)

    batch1, batch2, batch3 = batches

    # Match the same dates across all datasets
    weeks = batch1.index.intersection(
        batch2.index
    ).intersection(batch3.index)

    batch1 = batch1.loc[weeks]
    batch2 = batch2.loc[weeks]
    batch3 = batch3.loc[weeks]

    # Use Coquette as our common reference
    reference = "coquette aesthetic"

    factor2 = (
        batch1[reference].mean() /
        batch2[reference].mean()
    )

    factor3 = (
        batch1[reference].mean() /
        batch3[reference].mean()
    )

    # Combine adjusted datasets
    combined = pd.concat([

        batch1[[
            "old money aesthetic",
            "coquette aesthetic",
            "clean girl aesthetic",
            "quiet luxury aesthetic"
        ]],

        batch2[[
            "mob wife aesthetic",
            "dark academia aesthetic",
            "y2k aesthetic"
        ]] * factor2,

        batch3[[
            "streetwear aesthetic",
            "office siren",
            "balletcore"
        ]] * factor3

    ], axis=1)

    # Scale the combined data from 0 to 100
    combined = (
        combined / combined.max().max()
    ) * 100

    # Simplify column names
    combined.columns = [
        "Old Money",
        "Coquette",
        "Clean Girl",
        "Quiet Luxury",
        "Mob Wife",
        "Dark Academia",
        "Y2K",
        "Streetwear",
        "Office Siren",
        "Balletcore"
    ]

    return combined.reset_index()

