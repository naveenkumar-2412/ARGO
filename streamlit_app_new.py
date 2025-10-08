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

# Custom CSS for ocean theme and floating menu
st.markdown("""
<style>
    .header-ocean {
        background: linear-gradient(180deg, #1e3f66 0%, #2d5a88 100%);
        padding: 0.5rem;
        margin: -1rem -1rem 0 -1rem;
        height: 4rem;
        position: relative;
    }
    .floating-menu {
        position: fixed;
        top: 1rem;
        left: 1rem;
        z-index: 1000;
        background: rgba(255, 255, 255, 0.9);
        border-radius: 50%;
        width: 3rem;
        height: 3rem;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        transition: all 0.3s ease;
    }
    .floating-menu:hover {
        background: white;
        box-shadow: 0 4px 8px rgba(0,0,0,0.3);
    }
    .map-container {
        background: rgba(49, 51, 63, 0.2);
        border-radius: 10px;
        padding: 1rem;
        margin: 0;
        height: calc(100vh - 4rem);
    }
    .data-stats {
        background: rgba(49, 51, 63, 0.4);
        border-radius: 8px;
        padding: 0.5rem;
        margin: 0.25rem 0;
    }
    .menu-content {
        position: fixed;
        top: 4rem;
        left: 0;
        width: 300px;
        height: calc(100vh - 4rem);
        background: white;
        box-shadow: 2px 0 5px rgba(0,0,0,0.1);
        z-index: 999;
        transform: translateX(-100%);
        transition: transform 0.3s ease;
    }
    .menu-content.show {
        transform: translateX(0);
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
        title='Argo Float Locations and Temperature Distribution',
        geo=dict(
            showland=True,
            showcountries=True,
            showocean=True,
            countrywidth=0.5,
            landcolor='rgb(243, 243, 243)',
            oceancolor='rgb(204, 229, 255)',
            projection_scale=1.2,
            projection_type='equirectangular',
            showcoastlines=True,
            coastlinecolor='rgb(128, 128, 128)',
            showframe=False
        ),
        height=700,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    
    return fig

@st.cache_data(ttl=300)
def get_database_stats():
    """Get basic database statistics"""
    try:
        engine = get_database_connection()
        if not engine:
            return None
            
        with engine.connect() as connection:
            query = f"""
            SELECT 
                COUNT(*) as total_records,
                COUNT(DISTINCT "PLATFORM_NUMBER") as unique_floats,
                COUNT(DISTINCT "CYCLE_NUMBER") as unique_cycles,
                MIN("PRES") as min_pressure,
                MAX("PRES") as max_pressure,
                MIN("TEMP") as min_temp,
                MAX("TEMP") as max_temp,
                AVG("TEMP") as avg_temp,
                MIN("PSAL") as min_salinity,
                MAX("PSAL") as max_salinity,
                AVG("PSAL") as avg_salinity
            FROM "{TABLE_NAME}"
            """
            result = connection.execute(text(query))
            stats = result.fetchone()
            
            return {
                'total_records': stats[0],
                'unique_floats': stats[1],
                'unique_cycles': stats[2],
                'min_pressure': stats[3],
                'max_pressure': stats[4],
                'min_temp': stats[5],
                'max_temp': stats[6],
                'avg_temp': round(stats[7], 2) if stats[7] else 0,
                'min_salinity': stats[8],
                'max_salinity': stats[9],
                'avg_salinity': round(stats[10], 2) if stats[10] else 0
            }
    except Exception as e:
        st.error(f"Error getting database stats: {e}")
        return None

# Sidebar for controls
st.sidebar.title("🌊 Data Controls")
st.sidebar.markdown("---")

# Date range selector
st.sidebar.subheader("📅 Time Range")
try:
    engine = get_database_connection()
    if engine:
        # Get min/max dates from database
        query = f"""
        SELECT MIN("JULD") as min_date, MAX("JULD") as max_date 
        FROM "{TABLE_NAME}"
        """
        date_range = pd.read_sql(query, engine)
        min_date = pd.to_datetime(date_range['min_date'].iloc[0])
        max_date = pd.to_datetime(date_range['max_date'].iloc[0])
        
        # Date selector
        selected_dates = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        if len(selected_dates) == 2:
            st.session_state.map_date_range = selected_dates
except Exception as e:
    st.sidebar.error(f"Error loading dates: {str(e)}")

# Depth selector
st.sidebar.subheader("🌊 Depth Level")
depth_options = [0, 10, 50, 100, 200, 500, 1000, 2000]
selected_depth = st.sidebar.selectbox(
    "Select Depth (meters)",
    depth_options,
    index=0
)
st.session_state.selected_depth = selected_depth

# Create the ocean header
st.markdown("<div class='header-ocean'></div>", unsafe_allow_html=True)

# Floating menu button
st.markdown("""
<div class='floating-menu' onclick='toggleMenu()'>☰</div>
<div class='menu-content' id='menuContent'>
    <div style='padding: 1rem;'>
        <h3>🌊 Argo Explorer</h3>
        <hr>
        <p>🗺️ Map</p>
        <p>🤖 Chat</p>
        <p>📊 Stats</p>
    </div>
</div>
<script>
function toggleMenu() {
    const menuContent = document.getElementById('menuContent');
    menuContent.classList.toggle('show');
}
</script>
""", unsafe_allow_html=True)

# Load data for map
    try:
        if st.session_state.map_date_range and len(st.session_state.map_date_range) == 2:
            query = f"""
            SELECT 
                "LATITUDE" as latitude, 
                "LONGITUDE" as longitude, 
                "TEMP" as temperature, 
                "PRES" as pressure, 
                "PLATFORM_NUMBER" as platform_number, 
                "JULD" as date_time
            FROM "{TABLE_NAME}"
            WHERE "JULD" BETWEEN %s AND %s
            AND ABS("PRES" - %s) <= 10
            ORDER BY "JULD" DESC
            LIMIT 1000
            """
            df = pd.read_sql(query, engine, params=[
                st.session_state.map_date_range[0],
                st.session_state.map_date_range[1],
                st.session_state.selected_depth
            ])
            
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
                    st.metric("Depth Level", f"{selected_depth}m")
                    st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.warning("No data available for selected parameters")
    except Exception as e:
        st.error(f"Error loading map data: {str(e)}")

with tab2:
    st.header("🤖 Database Query Assistant")
    
    # Chat interface
    user_question = st.text_input(
        "🤔 Ask about your oceanographic data:",
        placeholder="e.g., What is the temperature distribution at current depth?"
    )
    
    if user_question:
        try:
            if DATABASE_CHAT_AVAILABLE:
                answer, context = get_database_only_answer(user_question)
            else:
                df = pd.read_sql(f"""
                    SELECT "TEMP" as temperature, "PRES" as pressure 
                    FROM "{TABLE_NAME}" 
                    WHERE ABS("PRES" - {st.session_state.selected_depth}) <= 10
                """, engine)
                answer = f"At depth {st.session_state.selected_depth}m:\n" + \
                        f"Average temperature: {df['temperature'].mean():.2f}°C\n" + \
                        f"Temperature range: {df['temperature'].min():.2f}°C to {df['temperature'].max():.2f}°C"
                context = f"Based on {len(df)} measurements"
            
            st.success(answer)
            st.info(context)
            
        except Exception as e:
            st.error(f"Error processing query: {str(e)}")

with tab3:
    st.header("📊 Database Statistics")
    stats = get_database_stats()
    
    if stats:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Records", f"{stats['total_records']:,}")
            st.metric("Unique Floats", f"{stats['unique_floats']:,}")
        
        with col2:
            st.metric("Temperature Range", f"{stats['min_temp']:.1f}°C to {stats['max_temp']:.1f}°C")
            st.metric("Average Temperature", f"{stats['avg_temp']:.1f}°C")
            
        with col3:
            st.metric("Pressure Range", f"{stats['min_pressure']:.0f}m to {stats['max_pressure']:.0f}m")
            st.metric("Unique Cycles", f"{stats['unique_cycles']:,}")