import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter

# Set page configuration FIRST
st.set_page_config(page_title="AI & Data Job Market Explorer", page_icon="📊", layout="wide")

# Custom CSS for a premium, mobile-first look
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    .metric-card {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        color: #38bdf8;
        margin: 10px 0;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Apply global seaborn style for dark theme
sns.set_theme(style="darkgrid", rc={"axes.facecolor": "#0f172a", "figure.facecolor": "#0f172a", "axes.edgecolor": "#334155", "grid.color": "#334155", "text.color": "white", "axes.labelcolor": "white", "xtick.color": "white", "ytick.color": "white"})

@st.cache_data
def load_data():
    return pd.read_csv('ai_jobs_market_2025_2026.csv')

df = load_data()

st.title("🚀 Tech & AI Job Market Intelligence")
st.markdown("Explore skills in demand, salary distributions, and industry trends based on the 2025-2026 dataset.")

# --- SIDEBAR FILTERS ---
st.sidebar.header("Explore & Filter")
selected_country = st.sidebar.multiselect("🌍 Select Country", options=df['country'].unique(), default=[])
selected_exp = st.sidebar.multiselect("📈 Experience Level", options=df['experience_level'].unique(), default=[])
selected_category = st.sidebar.multiselect("💼 Job Category", options=df['job_category'].unique(), default=[])

# Apply filters
filtered_df = df.copy()
if selected_country:
    filtered_df = filtered_df[filtered_df['country'].isin(selected_country)]
if selected_exp:
    filtered_df = filtered_df[filtered_df['experience_level'].isin(selected_exp)]
if selected_category:
    filtered_df = filtered_df[filtered_df['job_category'].isin(selected_category)]

# Stop if no data
if filtered_df.empty:
    st.warning("No data matches your filters. Please adjust them.")
    st.stop()

# --- KPI METRICS ---
col1, col2, col3 = st.columns(3)
with col1:
    avg_salary = filtered_df['annual_salary_usd'].mean()
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Average Salary (USD)</div>
        <div class="metric-value">${avg_salary:,.0f}</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    total_jobs = len(filtered_df)
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Total Jobs Analyzed</div>
        <div class="metric-value">{total_jobs:,}</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    avg_growth = filtered_df['demand_growth_yoy_pct'].mean()
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Avg Demand Growth (YoY)</div>
        <div class="metric-value">+{avg_growth:.1f}%</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# --- VISUALIZATION 1: SALARY DISTRIBUTION ---
st.subheader("💰 Salary Distribution by Experience Level")
fig1, ax1 = plt.subplots(figsize=(12, 6))
# We use a boxplot because it tells a great data story for ranges and outliers
sns.boxplot(data=filtered_df, x='annual_salary_usd', y='experience_level', ax=ax1, palette="viridis", hue='experience_level', legend=False)
ax1.set_xlabel("Annual Salary (USD)", fontsize=12, color='white')
ax1.set_ylabel("Experience Level", fontsize=12, color='white')
ax1.tick_params(axis='y', colors='#e2e8f0', labelsize=11)
ax1.tick_params(axis='x', colors='white', labelsize=10)
ax1.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'${int(x/1000)}k'))

# Annotate median salary on each box
medians = filtered_df.groupby('experience_level')['annual_salary_usd'].median()
exp_order = [tick.get_text() for tick in ax1.get_yticklabels()]
for i, level in enumerate(exp_order):
    if level in medians.index:
        median_val = medians[level]
        ax1.text(median_val, i, f'  ${median_val/1000:.0f}k',
                 va='center', ha='left', color='#facc15', fontsize=9, fontweight='bold')

st.pyplot(fig1, transparent=True)


# --- VISUALIZATION 2: MOST IN-DEMAND SKILLS ---
st.subheader("🔥 Top 15 Most Demanded Skills")
# Process skills
all_skills = []
for skills_str in filtered_df['required_skills'].dropna():
    # Split by '|' as observed in the dataset
    skills = [s.strip() for s in skills_str.split('|')]
    all_skills.extend(skills)

skill_counts = Counter(all_skills)
top_skills = pd.DataFrame(skill_counts.most_common(15), columns=['Skill', 'Count'])

fig2, ax2 = plt.subplots(figsize=(12, 7))
sns.barplot(data=top_skills, x='Count', y='Skill', ax=ax2, palette="mako", hue='Skill', legend=False)
ax2.set_xlabel("Number of Job Postings", fontsize=12, color='white')
ax2.set_ylabel("Skill", fontsize=12, color='white')
ax2.tick_params(axis='y', colors='#e2e8f0', labelsize=11)
ax2.tick_params(axis='x', colors='white', labelsize=10)

# Add count values at the tip of each bar
for container in ax2.containers:
    ax2.bar_label(container, fmt='%d', label_type='edge', padding=5,
                  color='#facc15', fontsize=9, fontweight='bold')

st.pyplot(fig2, transparent=True)


# --- VISUALIZATION 3: INDUSTRY GROWTH HEATMAP ---
st.subheader("🏭 Industry vs Demand Growth")
st.markdown("Which industries are aggressively hiring? Visualizing the YoY growth percent.")

industry_growth = filtered_df.groupby('industry')['demand_growth_yoy_pct'].mean().sort_values(ascending=False).reset_index()

fig3, ax3 = plt.subplots(figsize=(12, 8))
sns.barplot(data=industry_growth, x='demand_growth_yoy_pct', y='industry', ax=ax3, palette="flare", hue='industry', legend=False)
ax3.set_xlabel("Average YoY Demand Growth (%)", fontsize=12, color='white')
ax3.set_ylabel("Industry", fontsize=12, color='white')
ax3.tick_params(axis='y', colors='#e2e8f0', labelsize=11)
ax3.tick_params(axis='x', colors='white', labelsize=10)

# Add % values at the tip of each bar
for container in ax3.containers:
    ax3.bar_label(container, fmt='%.1f%%', label_type='edge', padding=5,
                  color='#facc15', fontsize=9, fontweight='bold')

st.pyplot(fig3, transparent=True)

# --- VISUALIZATION 4: REMOTE WORK TRENDS ---
st.subheader("🏠 Remote Work Distribution")
remote_counts = filtered_df['remote_work'].value_counts()
fig4, ax4 = plt.subplots(figsize=(7, 7))
# Pie chart styled to look premium
colors = ['#38bdf8', '#818cf8', '#c084fc', '#f472b6']
wedges, texts, autotexts = ax4.pie(
    remote_counts,
    labels=remote_counts.index,
    autopct='%1.1f%%',
    colors=colors,
    startangle=140,
    wedgeprops={'edgecolor': '#0f172a', 'linewidth': 2},
    textprops={'fontsize': 13, 'fontweight': 'bold'}
)
# Make category labels dark and readable
for text in texts:
    text.set_color('#e2e8f0')
    text.set_fontsize(13)
    text.set_fontweight('bold')
# Make percentage labels yellow and bold
for autotext in autotexts:
    autotext.set_color('#facc15')
    autotext.set_fontsize(12)
    autotext.set_fontweight('bold')
# Add legend as secondary reference
ax4.legend(remote_counts.index, loc='lower center',
           bbox_to_anchor=(0.5, -0.08), ncol=3,
           fontsize=11, frameon=False, labelcolor='white')
st.pyplot(fig4, transparent=True)

st.markdown("---")
st.markdown("<p style='text-align: center; color: #94a3b8;'>Data source: AI Jobs Market 2025-2026 Kaggle Dataset. Built with Python & Streamlit.</p>", unsafe_allow_html=True)