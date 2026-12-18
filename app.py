from trend_analysis import calculate_momentum, load_combined_trends
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="The Aesthetic Index",
    page_icon="🎀",
    layout="wide"
)

# WEBSITE STYLING

st.markdown("""
<style>

.stApp {
    background-color: #FFF5F8;
    color: #171717;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
}

h1, h2, h3 {
    font-family: Georgia, serif !important;
    color: #171717 !important;
    font-weight: 400 !important;
}

p, label {
    color: #171717 !important;
}

.brand {
    background: #171717;
    color: white;
    text-align: center;
    padding: 15px;
    letter-spacing: 5px;
    font-size: 12px;
}

.hero {
    background: repeating-linear-gradient(
        90deg,
        #F8D7E4 0px,
        #F8D7E4 25px,
        #FCE9F0 25px,
        #FCE9F0 50px
    );
    text-align: center;
    padding: 65px 20px;
}

.hero-title {
    font-family: Georgia, serif;
    font-size: clamp(32px, 5vw, 60px);
    color: #171717;
    letter-spacing: 3px;
}

.hero-tagline {
    font-family: Georgia, serif;
    font-style: italic;
    font-size: 21px;
    margin-top: 15px;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #EBC4D3;
    padding: 20px;
    border-radius: 4px;
}

[data-testid="stMetricValue"] {
    font-family: Georgia, serif;
    color: #171717;
}

.stTabs [role="tablist"] {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
    gap: 30px !important;
    padding: 15px !important;
}

.stTabs [role="tab"] {
    font-family: Georgia, serif !important;
    letter-spacing: 2px !important;
    color: #171717 !important;
    padding: 10px !important;
}

.stTabs [aria-selected="true"] {
    background-color: #F8D7E4;
    color: #171717;
}

</style>
""", unsafe_allow_html=True)

# BRAND HEADER

st.markdown("""
<div class="brand">
    LISA BENNETT
</div>

<div class="hero">
    <div class="hero-title">THE AESTHETIC INDEX</div>
    <div class="hero-tagline">
        The science behind what's in style.
    </div>
</div>
""", unsafe_allow_html=True)

# LOAD DATA


# Load aesthetic names and categories
metadata = pd.read_csv(
    "aesthetics.csv",
    usecols=["Aesthetic", "Category"]
)

# Load real historical data
real_trends = load_combined_trends()

# Calculate current interest and growth
real_scores = calculate_momentum(
    real_trends,
    metadata["Aesthetic"].tolist()
)

# Rename calculated columns
real_scores = real_scores.rename(columns={
    "Recent Interest": "Popularity",
    "Growth (%)": "Growth"
})

# Merge categories with real research results
df = metadata.merge(
    real_scores,
    on="Aesthetic",
    how="left",
    validate="one_to_one"
)


st.caption(
    "Based on worldwide Google Trends data, December 2025–November 2026."
)

# REUSABLE IMAGE FUNCTION

def show_photo(name, width="stretch"):

    filename = name.lower().replace(" ", "_") + ".jpg"
    photo = Path("images") / filename

    if photo.exists():
        st.image(str(photo), width=width)


# WEBSITE NAVIGATION

home, trends, explore, battle, quiz, about = st.tabs([
    "HOME",
    "TREND REPORT",
    "EXPLORE",
    "BATTLE",
    "STYLE QUIZ",
    "ABOUT & METHOD"
])


# HOME PAGE

with home:

    st.header("The Aesthetic Edit")

    for start in range(0, len(df), 5):

        columns = st.columns(5)

        batch = df.iloc[start:start + 5]

        for column, (_, row) in zip(columns, batch.iterrows()):

            with column:

                show_photo(row["Aesthetic"])

                st.subheader(row["Aesthetic"])

                st.caption(f'Search Interest: {row["Popularity"]:.2f}/100')
                st.caption(f'Growth: {row["Growth"]:+}%')


# TREND REPORT PAGE

with trends:

    st.header("The Global Trend Report")
    
    # AUTOMATED FASHION INTELLIGENCE

    st.header("The Fashion Intelligence Brief")

    valid = df.dropna(subset=["Popularity", "Growth"])

    leader = valid.loc[valid["Popularity"].idxmax()]

    rising = valid.loc[valid["Growth"].idxmax()]

    cooling = valid.loc[valid["Growth"].idxmin()]

    col1, col2, col3 = st.columns(3)

    with col1:

        show_photo(leader["Aesthetic"])

        st.caption("SEARCH INTEREST LEADER")

        st.subheader(leader["Aesthetic"])

        st.metric(
            "Search Interest",
            f'{leader["Popularity"]:.2f}/100'
        )

        st.write(
            f'Recent growth: {leader["Growth"]:+.2f}%'
        )

    with col2:

        show_photo(rising["Aesthetic"])

        st.caption("FASTEST RISING")

        st.subheader(rising["Aesthetic"])

        st.metric(
            "Momentum",
            f'{rising["Growth"]:+.2f}%'
        )

        st.write(
            f'Search interest increased from '
            f'{rising["Previous Interest"]:.2f} '
            f'to {rising["Popularity"]:.2f}.'
        )

    with col3:

        show_photo(cooling["Aesthetic"])

        st.caption("FASTEST COOLING")

        st.subheader(cooling["Aesthetic"])

        st.metric(
            "Momentum",
            f'{cooling["Growth"]:+.2f}%'
        )

        st.write(
            f'Search interest changed from '
            f'{cooling["Previous Interest"]:.2f} '
            f'to {cooling["Popularity"]:.2f}.'
        )

    st.caption(
        "Search interest is an indicator of online attention, "
        "not a direct measure of consumer demand or sales."
    )

    st.divider()


    st.caption(
        "Source: Google Trends | Worldwide | Dec 2025 - Nov 2026"
    )

     # Load combined and normalised research data

    trend_df = real_trends
    
    # Identify aesthetics with sufficient data

    coverage = (trend_df.drop(columns=["Week"]) > 0).sum()

    reliable = coverage[coverage >= 26].index.tolist()

    # Transform data for visualisation

    long_df = trend_df.melt(
        id_vars="Week",
        var_name="Aesthetic",
        value_name="Search Interest"
    )

    # Interactive trend selection

    selected_trends = st.multiselect(
        "Choose aesthetics to compare",
        reliable,
        default=reliable[:4]
    )

    filtered = long_df[
        long_df["Aesthetic"].isin(selected_trends)
    ]

    # Historical trend chart

    fig = px.line(
        filtered,
        x="Week",
        y="Search Interest",
        color="Aesthetic",
        color_discrete_sequence=[
    "#171717",
    "#D58AA7",
    "#97687D",
    "#6F8191",
    "#AE7656",
    "#527D69",
    "#6D609A",
    "#B24E61",
    "#937F40",
    "#528A94"
]
    )

    fig.update_layout(
        paper_bgcolor="#FFF5F8",
        plot_bgcolor="#FFF5F8",
        font=dict(family="Georgia", color="#171717"),
        height=500,
        yaxis_range=[0, 100]
    )

    st.plotly_chart(fig)

    st.caption(
        "Scores represent relative search interest, "
        "not actual search counts or retail sales."
    )
    st.divider()

    st.header("The Momentum Index")

    st.write("Comparing the latest four complete weeks with the previous four.")

    momentum = calculate_momentum(trend_df, reliable)

    st.dataframe(momentum, hide_index=True)

    st.caption(
        "Rising: above 10% growth | "
        "Cooling: below -10% growth | "
        "Stable: between -10% and 10%"
    )
    
    # FASHION OPPORTUNITY MATRIX

    st.divider()

    st.header("The Fashion Opportunity Matrix")

    matrix = df.dropna(
        subset=["Popularity", "Growth"]
    ).copy()

    median_interest = matrix["Popularity"].median()

    def classify_opportunity(row):

        if row["Popularity"] >= median_interest:

            if row["Growth"] > 0:
                return "High Interest, Growing"
            else:
                return "High Interest, Cooling or Flat"

        else:

            if row["Growth"] > 0:
                return "Emerging Interest"
            else:
                return "Low Interest, Cooling or Flat"

    matrix["Signal"] = matrix.apply(
        classify_opportunity,
        axis=1
    )

    opportunity_fig = px.scatter(
        matrix,
        x="Popularity",
        y="Growth",
        color="Signal",
        hover_name="Aesthetic",
        hover_data=["Previous Interest"],
        labels={
            "Popularity": "Current Search Interest",
            "Growth": "Growth (%)"
        },
        color_discrete_map={
            "High Interest, Growing": "#578B78",
            "High Interest, Cooling or Flat": "#9582AA",
            "Emerging Interest": "#D58AA7",
            "Low Interest, Cooling or Flat": "#888888"
        }
    )

    opportunity_fig.update_traces(
        marker=dict(size=15)
    )

    opportunity_fig.add_vline(
        x=median_interest,
        line_dash="dash",
        line_color="#999999"
    )

    opportunity_fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="#999999"
    )

    opportunity_fig.update_layout(
        paper_bgcolor="#FFF5F8",
        plot_bgcolor="#FFF5F8",
        font=dict(family="Georgia", color="#171717"),
        height=550,
        legend_title_text="Trend Classification"
    )

    st.plotly_chart(opportunity_fig)

    st.caption(
        "Classifications use the median search interest "
        "among the ten aesthetics and zero percent growth "
        "as reference points."
    )

    # Data quality information

    with st.expander("Research data and limitations"):

        st.dataframe(trend_df)

        st.write("Number of weeks with measurable search interest:")

        st.dataframe(coverage.rename("Nonzero Weeks"))

        st.write(
            "Aesthetics with fewer than 26 nonzero weeks "
            "are excluded from this chart as an initial "
            "data quality rule."
        )



# AESTHETIC EXPLORER PAGE

with explore:

    st.header("Discover Your Aesthetic")

    selected = st.selectbox(
        "Choose an aesthetic",
        df["Aesthetic"]
    )

    result = df[df["Aesthetic"] == selected].iloc[0]

    left, right = st.columns([1, 2])

    with left:
        show_photo(selected, width=350)

    with right:

        st.subheader(selected)

        st.metric("Search Interest", f'{result["Popularity"]:.2f}/100')
        st.metric("Growth", f'{result["Growth"]}%')
        st.metric("Category", result["Category"])


# AESTHETIC BATTLE PAGE

with battle:

    st.header("The Aesthetic Battle")

    left, right = st.columns(2)

    with left:

        aesthetic1 = st.selectbox(
            "First aesthetic",
            df["Aesthetic"],
            key="battle1"
        )

        first = df[df["Aesthetic"] == aesthetic1].iloc[0]

        show_photo(aesthetic1, width=300)

        st.subheader(aesthetic1)
        st.metric("Search Interest", f'{first["Popularity"]:.2f}/100')
        st.metric("Growth", f'{first["Growth"]}%')

    with right:

        aesthetic2 = st.selectbox(
            "Second aesthetic",
            df["Aesthetic"],
            index=2,
            key="battle2"
        )

        second = df[df["Aesthetic"] == aesthetic2].iloc[0]

        show_photo(aesthetic2, width=300)

        st.subheader(aesthetic2)
        st.metric("Search Interest", f'{second["Popularity"]:.2f}/100')
        st.metric("Growth", f'{second["Growth"]}%')

    if first["Popularity"] > second["Popularity"]:
        popularity_winner = aesthetic1

    elif first["Popularity"] < second["Popularity"]:
        popularity_winner = aesthetic2

    else:
        popularity_winner = "Tie"

    if first["Growth"] > second["Growth"]:
        growth_winner = aesthetic1

    elif first["Growth"] < second["Growth"]:
        growth_winner = aesthetic2

    else:
        growth_winner = "Tie"

    st.success(f"Search Interest Winner: {popularity_winner}")

    st.info(f"Growth Winner: {growth_winner}")


# STYLE QUIZ PAGE

with quiz:

    st.header("What's Your Aesthetic?")

    st.write("Discover the fashion aesthetic that matches your personal style.")

    questions = {
        "Which colour palette do you prefer?": {
            "Cream, beige and camel": ["Old Money", "Quiet Luxury"],
            "Baby pink and soft white": ["Coquette", "Balletcore"],
            "Black and charcoal": ["Office Siren", "Mob Wife"],
            "Brown and deep burgundy": ["Dark Academia", "Clean Girl"],
            "Denim and playful colours": ["Y2K", "Streetwear"]
        },

        "What is your ideal outfit?": {
            "Tailored trousers and a blazer": ["Old Money", "Office Siren"],
            "A ribbon-detail cardigan and skirt": ["Coquette", "Balletcore"],
            "A statement coat and accessories": ["Mob Wife", "Streetwear"],
            "Cashmere and minimalist basics": ["Quiet Luxury", "Clean Girl"],
            "Vintage pieces and playful accessories": ["Dark Academia", "Y2K"]
        },

        "Which accessory would you choose?": {
            "A structured leather handbag": ["Quiet Luxury", "Old Money"],
            "Pearls and delicate bows": ["Coquette", "Balletcore"],
            "Statement gold jewellery": ["Mob Wife", "Y2K"],
            "Classic glasses and loafers": ["Office Siren", "Dark Academia"],
            "Minimal jewellery and sneakers": ["Clean Girl", "Streetwear"]
        },

        "What is your ideal weekend?": {
            "A luxury hotel or afternoon tea": ["Quiet Luxury", "Old Money"],
            "A dance class or pretty cafe": ["Balletcore", "Coquette"],
            "Shopping and exploring the city": ["Streetwear", "Y2K"],
            "Reading or visiting an art gallery": ["Dark Academia", "Clean Girl"],
                       "A glamorous dinner downtown": ["Mob Wife", "Office Siren"]
        },

        "Which fabrics and textures do you enjoy wearing?": {
            "Silky satin and delicate lace": ["Coquette", "Mob Wife"],
            "Classic tweed and wool": ["Old Money", "Dark Academia"],
            "Soft jersey and wrap knits": ["Balletcore", "Clean Girl"],
            "Structured suiting and fine fabrics": ["Office Siren", "Quiet Luxury"],
            "Denim and sporty textures": ["Y2K", "Streetwear"]
        }
    }
    

    with st.form("style_quiz"):

        answers = {}

        for question, options in questions.items():

            answers[question] = st.radio(
                question,
                list(options.keys()),
                index=None
            )

        submitted = st.form_submit_button("Reveal My Aesthetic")

    if submitted:

        if None in answers.values():

            st.warning("Please answer all questions.")

        else:

            scores = {
                aesthetic: 0
                for aesthetic in df["Aesthetic"]
            }

            for question, answer in answers.items():

                matched_aesthetics = questions[question][answer]

                for aesthetic in matched_aesthetics:

                    scores[aesthetic] += 1

            highest_score = max(scores.values())

            winners = [
                name for name, score in scores.items()
                if score == highest_score
            ]

            st.divider()
            st.header("Your Aesthetic Match")

            if len(winners) > 1:
                st.write("You have a blended style! These aesthetics share your highest score.")

            for winner in winners:

                st.subheader(winner)
                show_photo(winner, width=300)

            st.caption(
                "Just for fun! This quiz reflects your selected style preferences."
            )




# ABOUT PAGE


# ABOUT PAGE

with about:

    st.header("Behind The Index")

    st.markdown("""
    The Aesthetic Index is an independent fashion intelligence
    project founded by Lisa Bennett (Gurleen Kaur Panjeta) .

    It explores the relationship between fashion, culture
    and consumer search behaviour through interactive
    data analytics and visual storytelling.
    """)

    st.divider()

    st.header("Our Research Methodology")

    st.subheader("01. Data Collection")

    st.markdown("""
    - Source: [Google Trends](https://trends.google.com/)
    - Geography: Worldwide
    - Research period: December 1, 2025 – November 30, 2026
    - Frequency: Weekly
    - Fashion aesthetics analysed: 10
    - Search type: Web Search
    """)

    st.subheader("02. Data Preparation")

    st.write("""
    Three datasets were collected, cleaned and matched using
    their weekly dates. Broader search terms were used for
    Office Siren and Balletcore to improve data coverage.
    """)

    st.subheader("03. Normalisation")

    st.write("""
    Coquette was used as a common reference across all three
    datasets. Adjustment factors were calculated using average
    reference scores to bring the datasets onto approximately
    the same scale.
    """)

    st.subheader("04. Search Interest Index")

    st.write("""
    The combined data was rescaled from 0 to 100.
    Current search interest is calculated using the average
    of the latest four complete weeks.
    """)

    st.subheader("05. Momentum Analysis")

    st.write("""
    Recent search interest is compared with the preceding
    four complete weeks to calculate percentage growth.
    """)

    st.latex(
        r"\frac{Recent - Previous}{Previous}\times 100"
    )

    st.markdown("""
    - **Rising:** Growth above 10%
    - **Stable:** Growth between -10% and 10%
    - **Cooling:** Growth below -10%
    """)

    st.subheader("06. Research Limitations")

    st.markdown("""
    - Search interest does not represent actual fashion sales.
    - Low search volumes may result in zero values.
    - Growth from a low baseline may produce large percentages.
    - Anchor-based normalisation is an approximation.
    - Search phrase selection can influence the results.
    - Momentum thresholds are project-defined.
    - Fashion imagery is AI-generated for illustrative purposes.
    """)

    st.divider()

    st.subheader("Technology Behind The Index")

    st.write("Python | Pandas | Plotly | Streamlit")



# FOOTER

st.divider()

st.markdown("""
<div class="brand">
    THE AESTHETIC INDEX | BY LISA BENNETT
</div>
""", unsafe_allow_html=True)
