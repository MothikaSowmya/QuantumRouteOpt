"""
Quantum-Inspired Fleet Optimization System for Smart Logistics
Main Streamlit Application Entry Point
"""

import streamlit as st
import sys
import os

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from dashboard.main_dashboard import main_dashboard
from dashboard.comparison_dashboard import comparison_dashboard

def main():
    """Main application entry point"""
    st.set_page_config(
        page_title="Quantum Fleet Optimizer",
        page_icon="🚛",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        background: linear-gradient(90deg, #e3f2fd, #bbdefb);
        border-radius: 10px;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1f77b4;
        margin-bottom: 1rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        padding-left: 12px;
        padding-right: 12px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main header
    st.markdown('<div class="main-header">🚛 Quantum Fleet Optimization System</div>', unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    st.sidebar.markdown("---")
    
    page = st.sidebar.selectbox(
        "Select Page",
        ["Fleet Optimization", "Algorithm Comparison"],
        help="Choose between optimizing routes or comparing algorithms"
    )
    
    # About section in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("### About")
    st.sidebar.info(
        "This system combines classical and quantum-inspired algorithms "
        "to optimize vehicle routing with environmental considerations."
    )
    
    st.sidebar.markdown("### Features")
    st.sidebar.markdown("""
    - 🗺️ Multi-vehicle route optimization
    - ⏰ Time window constraints
    - 📦 Vehicle capacity limits
    - 🌱 Environmental impact analysis
    - 🚀 Quantum-inspired algorithms
    - 📊 Performance comparison
    """)
    
    # Route to appropriate dashboard
    if page == "Fleet Optimization":
        main_dashboard()
    elif page == "Algorithm Comparison":
        comparison_dashboard()

if __name__ == "__main__":
    main()
