import streamlit as st
import requests
from datetime import datetime
import pandas as pd

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Journal App", page_icon="📔", layout="wide")

st.title("📔 Personal Journal App")

tab1, tab2, tab3 = st.tabs(["📝 New Entry", "📖 View Entries", "📊 Weekly Summary"])

with tab1:
    st.header("Create New Journal Entry")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        entry_date = st.date_input("Date", value=datetime.now())
    
    with col2:
        st.write("")
    
    entry_content = st.text_area(
        "What's on your mind?", 
        height=200,
        placeholder="Write about your day, thoughts, feelings..."
    )
    
    if st.button("💾 Save Entry", type="primary"):
        if entry_content.strip():
            try:
                response = requests.post(
                    f"{API_URL}/entries",
                    json={
                        "entry_date": entry_date.strftime("%Y-%m-%d"),
                        "content": entry_content
                    }
                )
                if response.status_code == 200:
                    st.success("✅ Entry saved successfully!")
                    st.balloons()
                else:
                    st.error(f"❌ Error: {response.text}")
            except Exception as e:
                st.error(f"❌ Connection error: {str(e)}")
        else:
            st.warning("⚠️ Please write something before saving!")

with tab2:
    st.header("Your Journal Entries")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        entry_type_filter = st.selectbox(
            "Filter by type",
            ["All Entries", "Daily Entries", "Weekly Summaries"]
        )
    
    with col2:
        limit = st.number_input("Number of entries", min_value=5, max_value=100, value=20)
    
    if st.button("🔄 Refresh Entries"):
        st.rerun()
    
    try:
        params = {"limit": limit}
        if entry_type_filter == "Daily Entries":
            params["entry_type"] = "daily"
        elif entry_type_filter == "Weekly Summaries":
            params["entry_type"] = "weekly_summary"
        
        response = requests.get(f"{API_URL}/entries", params=params)
        
        if response.status_code == 200:
            entries = response.json()
            
            if entries:
                st.write(f"**Showing {len(entries)} entries**")
                
                for entry in entries:
                    with st.expander(
                        f"{'📅' if entry['entry_type'] == 'daily' else '📊'} {entry['entry_date']} - {entry['entry_type'].replace('_', ' ').title()}",
                        expanded=False
                    ):
                        if entry['entry_type'] == 'weekly_summary':
                            st.markdown(entry['content'])
                        else:
                            st.write(entry['content'])
                        st.caption(f"Created: {entry['created_at']}")
            else:
                st.info("📭 No entries found. Start writing your first entry!")
        else:
            st.error(f"❌ Error fetching entries: {response.text}")
    except Exception as e:
        st.error(f"❌ Connection error: {str(e)}")
        st.info("💡 Make sure the FastAPI server is running on http://localhost:8000")

with tab3:
    st.header("Generate Weekly Summary")
    
    st.write("Generate an AI-powered summary of your journal entries from the past week.")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.info("📌 This will analyze your daily entries from the last 7 days and create an insightful summary.")
    
    with col2:
        if st.button("✨ Generate Summary", type="primary"):
            with st.spinner("🤖 Analyzing your entries..."):
                try:
                    response = requests.post(f"{API_URL}/generate-summary")
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.success("✅ Summary generated successfully!")
                        
                        st.subheader(f"Week: {result['week_start']} to {result['week_end']}")
                        
                        st.markdown("---")
                        st.markdown(result['summary'])
                        st.markdown("---")
                        
                        if result['summary_saved']:
                            st.success("💾 Summary has been saved to your journal!")
                        
                        st.balloons()
                    else:
                        st.error(f"❌ Error: {response.text}")
                except Exception as e:
                    st.error(f"❌ Connection error: {str(e)}")
                    st.info("💡 Make sure the FastAPI server is running and your OpenAI API key is set.")
    
    st.markdown("---")
    st.subheader("📊 Recent Weekly Summaries")
    
    try:
        response = requests.get(f"{API_URL}/summaries", params={"limit": 5})
        
        if response.status_code == 200:
            summaries = response.json()
            
            if summaries:
                for summary in summaries:
                    with st.expander(f"📊 {summary['entry_date']}", expanded=False):
                        st.markdown(summary['content'])
                        st.caption(f"Created: {summary['created_at']}")
            else:
                st.info("📭 No summaries yet. Generate your first weekly summary!")
        else:
            st.error(f"❌ Error fetching summaries: {response.text}")
    except Exception as e:
        st.error(f"❌ Connection error: {str(e)}")

st.sidebar.title("ℹ️ About")
st.sidebar.info(
    """
    **Journal App** helps you:
    - 📝 Write daily journal entries
    - 📖 View and organize your entries
    - 📊 Generate AI-powered weekly summaries
    - 🧠 Gain insights from your reflections
    
    **Tech Stack:**
    - FastAPI backend
    - Streamlit frontend
    - LangGraph workflow
    - OpenAI GPT-4o-mini
    """
)

st.sidebar.markdown("---")
st.sidebar.caption("Made with ❤️ using LangGraph & Streamlit")
