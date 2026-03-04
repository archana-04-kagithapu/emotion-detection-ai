import streamlit as st
import pandas as pd
from modules.database import init_db, get_user_history
from modules.auth import render_auth_page
from modules.text_analysis import render_text_page
from modules.audio_analysis import render_audio_page
from modules.video_analysis import render_video_page

# Page Config
st.set_page_config(
    page_title="Mental Health Analysis AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
    }
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize DB
init_db()

# Session State Init
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

import plotly.express as px
import plotly.graph_objects as go
import numpy as np

def render_dashboard():
    st.title(f"Welcome back, {st.session_state['username']}!")
    st.markdown("### 📊 Your Mental Health Overview")
    
    history_df = get_user_history(st.session_state['user_id'])
    
    if history_df is not None and not history_df.empty:
        # Metrics
        total_checks = len(history_df)
        last_check = history_df.iloc[0]['created_at']
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Analyses", total_checks)
        c2.metric("Last Activity", last_check.split(' ')[0])
        
        st.divider()
        
        # --- Visualizations ---
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Emotion Distribution")
            # Parse emotion from prediction_summary
            # Simple heuristic: treat 'prediction_summary' as the label for pie chart
            # For complex JSON strings in old history, this might need cleaning, 
            # but for new simple strings it works.
            # Convert text counts to df
            top_emotions = history_df['prediction_summary'].value_counts().reset_index()
            top_emotions.columns = ['Emotion', 'Count']
            
            fig_pie = px.pie(top_emotions, names='Emotion', values='Count', hole=0.4, 
                             color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            st.subheader("Usage by Type")
            fig_bar = px.bar(history_df['input_type'].value_counts(), 
                             orientation='h', labels={'value': 'Count', 'index': 'Type'})
            st.plotly_chart(fig_bar, use_container_width=True)

        # Activity Timeline
        st.subheader("Activity Timeline")
        # Ensure date format
        history_df['date'] = pd.to_datetime(history_df['created_at'])
        history_df_daily = history_df.groupby(history_df['date'].dt.date).size().reset_index(name='counts')
        fig_line = px.area(history_df_daily, x='date', y='counts', title="Daily Check-ins")
        st.plotly_chart(fig_line, use_container_width=True)

        # Recent Activity Table
        with st.expander("Detailed History Log"):
            st.dataframe(
                history_df[['created_at', 'input_type', 'prediction_summary']],
                use_container_width=True
            )

    else:
        st.info("No analysis history found. Start by selecting a tool from the sidebar!")

def main():
    if not st.session_state['logged_in']:
        render_auth_page()
    else:
        # Sidebar Navigation
        with st.sidebar:
            st.title("🧠 AI Analyst")
            st.divider()
            page = st.radio("Navigate", ["Dashboard", "Text Analysis", "Audio Analysis", "Video Analysis"])
            
            st.divider()
            if st.button("Logout"):
                st.session_state['logged_in'] = False
                st.rerun()

        # Routing
        if page == "Dashboard":
            render_dashboard()
        elif page == "Text Analysis":
            render_text_page()
        elif page == "Audio Analysis":
            render_audio_page()
        elif page == "Video Analysis":
            render_video_page()

if __name__ == "__main__":
    main()
