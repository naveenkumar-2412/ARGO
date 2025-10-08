import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine, text
from datetime import datetime
import numpy as np
import os
import sys

# Get the absolute path to the project root directory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__)))
if project_root not in sys.path:
    sys.path.append(project_root)

from config.settings import *

# Import database-only chat system
try:
    from scripts.stage2_rag.database_only_chat import get_database_only_answer
    DATABASE_CHAT_AVAILABLE = True
except ImportError as e:
    print(f"Database chat import failed: {e}")
    DATABASE_CHAT_AVAILABLE = False

# Page configuration
st.set_page_config(
    page_title="🌊 Argo Data Explorer", 
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for ocean theme
st.markdown("""
<style>
    .ocean-header {
        background: linear-gradient(180deg, #1e3f66 0%, #2d5a88 100%);
        padding: 1rem;
        margin: -1rem -1rem 1rem -1rem;
        height: 60px;
    }
    
    .main-content {
        padding: 1rem;
    }
    
    .map-container {
        background: rgba(49, 51, 63, 0.2);
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .data-stats {
        background: rgba(49, 51, 63, 0.4);
        border-radius: 8px;
        padding: 0.5rem;
        margin: 0.25rem 0;
    }
    
    .stTabs {
        margin-top: 1rem;
    }
    
    .chat-message {
        background: rgba(49, 51, 63, 0.6);
        color: #fafafa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'map_date_range' not in st.session_state:
    st.session_state.map_date_range = None
if 'selected_depth' not in st.session_state:
    st.session_state.selected_depth = 0

def get_database_connection():
    """Create database connection with error handling"""
    try:
        engine = create_engine(f'postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}')
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return engine
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        return None

def create_argo_map(df):
    """Create an interactive map with Argo float data"""
    if df.empty:
        return None
        
    # Create the base map
    fig = go.Figure()
    
    # Add scatter points for float locations
    fig.add_trace(go.Scattergeo(
        lon=df['longitude'],
        lat=df['latitude'],
        mode='markers',
        marker=dict(
            size=8,
            color=df['temperature'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title='Temperature (°C)'),
            cmin=df['temperature'].min(),
            cmax=df['temperature'].max()
        ),
        text=df.apply(lambda row: f"Float: {row['platform_number']}<br>" + 
                                 f"Temp: {row['temperature']:.2f}°C<br>" +
                                 f"Depth: {row['pressure']:.0f}m<br>" +
                                 f"Date: {row['date_time'].strftime('%Y-%m-%d')}", axis=1),
        hoverinfo='text'
    ))
    
    # Update layout
    fig.update_layout(
        geo=dict(
            showland=True,
            showcountries=True,
            showocean=True,
            countrywidth=0.5,
            landcolor='rgb(243, 243, 243)',
            oceancolor='rgb(204, 229, 255)',
            projection_scale=1.2
        ),
        height=700,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    
    return fig

# Add the clean ocean header
st.markdown("<div class='ocean-header'></div>", unsafe_allow_html=True)

# Main content area
st.markdown("<div class='main-content'>", unsafe_allow_html=True)

# Navigation tabs below header
tab1, tab2, tab3 = st.tabs(["🗺️ Map", "🤖 Chat", "📊 Stats"])

with tab1:
    # Load data for map
    try:
        engine = get_database_connection()
        if engine:
            query = f"""
            SELECT 
                "LATITUDE" as latitude, 
                "LONGITUDE" as longitude, 
                "TEMP" as temperature, 
                "PRES" as pressure, 
                "PLATFORM_NUMBER" as platform_number, 
                "JULD" as date_time
            FROM "{TABLE_NAME}"
            WHERE "PRES" BETWEEN 0 AND 100
            ORDER BY "JULD" DESC
            LIMIT 1000
            """
            df = pd.read_sql(query, engine)
            
            if not df.empty:
                # Create and display map
                with st.container():
                    st.markdown("<div class='map-container'>", unsafe_allow_html=True)
                    fig = create_argo_map(df)
                    st.plotly_chart(fig, use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                
                # Display quick stats below map
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown("<div class='data-stats'>", unsafe_allow_html=True)
                    st.metric("Floats Shown", len(df['platform_number'].unique()))
                    st.markdown("</div>", unsafe_allow_html=True)
                with col2:
                    st.markdown("<div class='data-stats'>", unsafe_allow_html=True)
                    st.metric("Avg Temperature", f"{df['temperature'].mean():.1f}°C")
                    st.markdown("</div>", unsafe_allow_html=True)
                with col3:
                    st.markdown("<div class='data-stats'>", unsafe_allow_html=True)
                    st.metric("Depth Range", f"0-100m")
                    st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.warning("No data available for visualization")
    except Exception as e:
        st.error(f"Error loading map data: {str(e)}")

with tab2:
    st.header("🤖 Database Query Assistant")
    
    # Chat interface
    user_question = st.text_input(
        "🤔 Ask about your oceanographic data:",
        placeholder="e.g., What is the temperature distribution at this depth?"
    )
    
    if user_question:
        try:
            if DATABASE_CHAT_AVAILABLE:
                answer, context = get_database_only_answer(user_question)
                st.success(answer)
                st.info(context)
            else:
                st.warning("Database-only chat system is not available.")
        except Exception as e:
            st.error(f"Error processing query: {str(e)}")

with tab3:
    st.header("📊 Database Statistics")
    
    try:
        engine = get_database_connection()
        if engine:
            stats_query = f"""
            SELECT 
                COUNT(*) as total_records,
                COUNT(DISTINCT "PLATFORM_NUMBER") as unique_floats,
                MIN("TEMP") as min_temp,
                MAX("TEMP") as max_temp,
                AVG("TEMP") as avg_temp
            FROM "{TABLE_NAME}"
            """
            stats_df = pd.read_sql(stats_query, engine)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Records", f"{stats_df['total_records'].iloc[0]:,}")
                st.metric("Unique Floats", f"{stats_df['unique_floats'].iloc[0]:,}")
            
            with col2:
                st.metric("Temperature Range", 
                         f"{stats_df['min_temp'].iloc[0]:.1f}°C to {stats_df['max_temp'].iloc[0]:.1f}°C")
                st.metric("Average Temperature", f"{stats_df['avg_temp'].iloc[0]:.1f}°C")
    except Exception as e:
        st.error(f"Error loading statistics: {str(e)}")

st.markdown("</div>", unsafe_allow_html=True)