# Streamlit_run.py (FINAL, DEPLOYMENT VERSION)
import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_TABLE = "structured_content"

# --- Supabase Initialization Variables (Read from Modal Secret) ---
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# --- 1. Connection Initialization ---
@st.cache_resource
def init_connection(url, key):
    """Initializes and caches the Supabase client."""
    if not url or not key:
        return None
    return create_client(url, key)

# Check and initialize globally
if not SUPABASE_URL or not SUPABASE_KEY:
    st.warning("🚨 Supabase credentials not found. Ensure Modal secrets are configured.")
    st.stop()

# Initialize the global, cached client
supabase = init_connection(SUPABASE_URL, SUPABASE_KEY)

# --- 2. Data Fetching (Uses the Cached Connection) ---
@st.cache_data(ttl=600)
def fetch_breed_data():
    """Queries all dog breed records using the cached client."""
    if supabase is None:
        st.error("Supabase client failed to initialize.")
        return pd.DataFrame()

    try:
        response = supabase.table(SUPABASE_TABLE).select("*").order("extracted_at", desc=True).limit(50).execute()
        if not response or not response.data:
            st.warning("No data returned from Supabase.")
            return pd.DataFrame()
        return pd.DataFrame(response.data)
    except Exception as e:
        print(f"FATAL CRASH REASON: Failed to query Supabase (Timeout likely due to RLS or network). Error: {e}")
        st.error(f"Failed to fetch data from Supabase: {e}")
        return pd.DataFrame()

# --- 3. Main App ---
def main():
    st.set_page_config(layout="wide")
    st.title("🐶 LLM-Structured Dog Breed Dashboard")
    st.markdown("Data scraped from AKC and structured using GPT-4o.")

    df = fetch_breed_data()

    if df.empty:
        st.info("The database is currently empty or the connection failed. Please check RLS status.")
        return

    # --- Latest Record Display ---
    st.subheader("Latest Extracted Breed Details")
    latest_record = df.iloc[0].drop(['extracted_at', 'updated_at'], errors='ignore')
    st.dataframe(latest_record.to_frame().T, use_container_width=True, hide_index=True)
    st.divider()

    # --- Data Visualizations ---
    st.header("Breed Pipeline Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("1. Breeds by AKC Group")
        if 'group' in df.columns and not df['group'].empty:
            group_counts = df['group'].value_counts().head(8)
            fig_group = px.bar(
                x=group_counts.index,
                y=group_counts.values,
                labels={"x": "AKC Group", "y": "Number of Breeds"},
                title="Breeds by AKC Classification"
            )
            st.plotly_chart(fig_group)
        else:
            st.info("No group data available for visualization.")

    with col2:
        st.subheader("2. Hypoallergenic Distribution")
        if 'hypoallergenic' in df.columns:
            df['hypoallergenic'] = df['hypoallergenic'].astype(str)
            hypo_counts = df['hypoallergenic'].value_counts()

            fig_hypo = px.pie(
                names=hypo_counts.index,
                values=hypo_counts.values,
                title="Hypoallergenic Status"
            )
            st.plotly_chart(fig_hypo)
        else:
            st.info("No hypoallergenic data available.")

    st.divider()
    if st.checkbox("Show Raw Data Table"):
        st.dataframe(df, use_container_width=True)

if __name__ == "__main__":
    main()