import streamlit as stimport streamlit as st

import pandas as pdimport pandas as pd

import plotly.express as pximport plotly.express as px

import plotly.graph_objects as goimport plotly.graph_objects as go

from sqlalchemy import create_engine, textfrom sqlalchemy import create_engine, text

from datetime import datetimefrom datetime import datetime

import numpy as npimport numpy as np

import osimport os

import sysimport sys



# Get the absolute path to the project root directory# Get the absolute path to the project root directory

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__)))project_root = os.path.abspath(os.path.join(os.path.dirname(__file__)))

if project_root not in sys.path:if project_root not in sys.path:

    sys.path.append(project_root)    sys.path.append(project_root)



from config.settings import *from config.settings import *

from frontend import init_ui, render_navigation, render_menu_button, start_main_content, end_main_contentfrom frontend import init_ui, render_navigation, render_menu_button, start_main_content, end_main_content



# Import database-only chat system# Import database-only chat system

try:try:

    from scripts.stage2_rag.database_only_chat import get_database_only_answer    from scripts.stage2_rag.database_only_chat import get_database_only_answer

    DATABASE_CHAT_AVAILABLE = True    DATABASE_CHAT_AVAILABLE = True

except ImportError as e:except ImportError as e:

    print(f"Database chat import failed: {e}")    print(f"Database chat import failed: {e}")

    DATABASE_CHAT_AVAILABLE = False    DATABASE_CHAT_AVAILABLE = False



# Page configuration# Page configuration

st.set_page_config(st.set_page_config(

    page_title="🌊 Argo Data Explorer",     page_title="🌊 Argo Data Explorer", 

    page_icon="🌊",    page_icon="🌊",

    layout="wide",    layout="wide",

    initial_sidebar_state="collapsed"    initial_sidebar_state="collapsed"

))



# Initialize session states# Initialize UI components

if 'chat_history' not in st.session_state:init_ui()

    st.session_state.chat_history = []    /* Reset and base styles */

if 'map_date_range' not in st.session_state:    * {

    st.session_state.map_date_range = None        margin: 0;

if 'selected_depth' not in st.session_state:        padding: 0;

    st.session_state.selected_depth = 0        box-sizing: border-box;

if 'menu_open' not in st.session_state:    }

    st.session_state.menu_open = False

if 'active_tab' not in st.session_state:    body {

    st.session_state.active_tab = "map"        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;

        background: #f8f9fa;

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

        position: fixed;

def create_argo_map(df):        top: 0;

    """Create an interactive map with Argo float data"""        left: 0;

    if df.empty:        right: 0;

        return None        background: linear-gradient(135deg, #1e3f66 0%, #2d5a88 100%);

                padding: 1rem;

    fig = go.Figure()        height: 60px;

            display: flex;

    fig.add_trace(go.Scattergeo(        align-items: center;

        lon=df['longitude'],        z-index: 1000;

        lat=df['latitude'],        box-shadow: 0 2px 4px rgba(0,0,0,0.1);

        mode='markers',    }

        marker=dict(

            size=8,    .menu-button {

            color=df['temperature'],        background: rgba(255, 255, 255, 0.15);

            colorscale='Viridis',        border: none;

            showscale=True,        color: white;

            colorbar=dict(title='Temperature (°C)'),        width: 40px;

            cmin=df['temperature'].min(),        height: 40px;

            cmax=df['temperature'].max()        border-radius: 50%;

        ),        display: flex;

        text=df.apply(lambda row: f"Float: {row['platform_number']}<br>" +         align-items: center;

                                 f"Temp: {row['temperature']:.2f}°C<br>" +        justify-content: center;

                                 f"Depth: {row['pressure']:.0f}m<br>" +        cursor: pointer;

                                 f"Date: {row['date_time'].strftime('%Y-%m-%d')}", axis=1),        margin-left: 1rem;

        hoverinfo='text'        transition: all 0.3s ease;

    ))    }

    

    fig.update_layout(    .menu-button:hover {

        geo=dict(        background: rgba(255, 255, 255, 0.25);

            showland=True,        transform: scale(1.05);

            showcountries=True,    }

            showocean=True,

            countrywidth=0.5,    .side-panel {

            landcolor='rgb(243, 243, 243)',        position: fixed;

            oceancolor='rgb(204, 229, 255)',        top: 60px;

            projection_scale=1.2        left: 0;

        ),        width: 250px;

        height=700,        height: calc(100vh - 60px);

        margin=dict(l=0, r=0, t=30, b=0)        background: white;

    )        box-shadow: 2px 0 10px rgba(0,0,0,0.1);

            transform: translateX(-100%);

    return fig        transition: transform 0.3s ease-out;

        padding: 1.5rem;

# Initialize UI components        z-index: 999;

init_ui()    }



# Render menu button and navigation    .side-panel.open {

render_menu_button()        transform: translateX(0);

with st.sidebar:    }

    render_navigation()

    .nav-list {

# Start main content        list-style: none;

start_main_content()        margin-top: 1rem;

        display: flex;

# Main content based on active tab        flex-direction: column;

if st.session_state.active_tab == "map":        gap: 0.75rem;

    try:    }

        engine = get_database_connection()

        if engine:    .nav-button {

            query = f"""        width: 100%;

            SELECT         padding: 1rem;

                "LATITUDE" as latitude,         border-radius: 8px;

                "LONGITUDE" as longitude,         background: #f8f9fa;

                "TEMP" as temperature,         border: 1px solid #e9ecef;

                "PRES" as pressure,         color: #495057;

                "PLATFORM_NUMBER" as platform_number,         font-size: 1rem;

                "JULD" as date_time        text-align: left;

            FROM "{TABLE_NAME}"        cursor: pointer;

            WHERE "PRES" BETWEEN 0 AND 100        transition: all 0.2s ease;

            ORDER BY "JULD" DESC        display: flex;

            LIMIT 1000        align-items: center;

            """        gap: 0.75rem;

            df = pd.read_sql(query, engine)    }

            

            if not df.empty:    .nav-button:hover {

                st.markdown("<div class='map-container'>", unsafe_allow_html=True)        background: #e9ecef;

                fig = create_argo_map(df)        transform: translateY(-1px);

                st.plotly_chart(fig, use_container_width=True)    }

                st.markdown("</div>", unsafe_allow_html=True)

                    .nav-button.active {

                col1, col2, col3 = st.columns(3)        background: #1e3f66;

                with col1:        color: white;

                    st.markdown("<div class='data-stats'>", unsafe_allow_html=True)        border-color: #1e3f66;

                    st.metric("Floats Shown", len(df['platform_number'].unique()))    }

                    st.markdown("</div>", unsafe_allow_html=True)

                with col2:    .main-content {

                    st.markdown("<div class='data-stats'>", unsafe_allow_html=True)        flex: 1;

                    st.metric("Avg Temperature", f"{df['temperature'].mean():.1f}°C")        margin-left: 0;

                    st.markdown("</div>", unsafe_allow_html=True)        margin-top: 0;

                with col3:        padding: 2rem;

                    st.markdown("<div class='data-stats'>", unsafe_allow_html=True)        padding-top: 70px;

                    st.metric("Depth Range", f"0-100m")        transition: margin-left 0.3s ease-out;

                    st.markdown("</div>", unsafe_allow_html=True)    }

            else:

                st.warning("No data available for visualization")    .main-content.shifted {

    except Exception as e:        margin-left: 250px;

        st.error(f"Error loading map data: {str(e)}")    }



elif st.session_state.active_tab == "chat":    /* Component Styles */

    st.header("🤖 Database Query Assistant")    .map-container {

    user_question = st.text_input(        background: white;

        "🤔 Ask about your oceanographic data:",        border-radius: 12px;

        placeholder="e.g., What is the temperature distribution at this depth?"        padding: 1.5rem;

    )        box-shadow: 0 2px 12px rgba(0,0,0,0.08);

            margin-bottom: 2rem;

    if user_question:    }

        try:

            if DATABASE_CHAT_AVAILABLE:    .stats-grid {

                answer, context = get_database_only_answer(user_question)        display: grid;

                st.success(answer)        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));

                st.info(context)        gap: 1rem;

            else:        margin-bottom: 2rem;

                st.warning("Database-only chat system is not available.")    }

        except Exception as e:

            st.error(f"Error processing query: {str(e)}")    .stat-card {

        background: white;

elif st.session_state.active_tab == "stats":        border-radius: 10px;

    st.header("📊 Database Statistics")        padding: 1.25rem;

    try:        box-shadow: 0 2px 8px rgba(0,0,0,0.06);

        engine = get_database_connection()        transition: transform 0.2s ease;

        if engine:    }

            stats_query = f"""

            SELECT     .stat-card:hover {

                COUNT(*) as total_records,        transform: translateY(-2px);

                COUNT(DISTINCT "PLATFORM_NUMBER") as unique_floats,    }

                MIN("TEMP") as min_temp,

                MAX("TEMP") as max_temp,    .chat-container {

                AVG("TEMP") as avg_temp        max-width: 800px;

            FROM "{TABLE_NAME}"        margin: 0 auto;

            """        background: white;

            stats_df = pd.read_sql(stats_query, engine)        border-radius: 12px;

                    padding: 1.5rem;

            col1, col2 = st.columns(2)        box-shadow: 0 2px 12px rgba(0,0,0,0.08);

            with col1:    }

                st.metric("Total Records", f"{stats_df['total_records'].iloc[0]:,}")

                st.metric("Unique Floats", f"{stats_df['unique_floats'].iloc[0]:,}")    .data-stats {

            with col2:        background: #1e3f66;

                st.metric("Temperature Range",         color: white;

                         f"{stats_df['min_temp'].iloc[0]:.1f}°C to {stats_df['max_temp'].iloc[0]:.1f}°C")        border-radius: 10px;

                st.metric("Average Temperature", f"{stats_df['avg_temp'].iloc[0]:.1f}°C")        padding: 1.25rem;

    except Exception as e:        box-shadow: 0 2px 8px rgba(0,0,0,0.1);

        st.error(f"Error loading statistics: {str(e)}")        transition: transform 0.2s ease;

    }

# End main content

end_main_content()    .data-stats:hover {
        transform: translateY(-2px);
    }

    .chat-message {
        background: white;
        border-radius: 10px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        border-left: 4px solid #1e3f66;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: #f1f1f1;
    }

    ::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #555;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
</head>
<body>
<div class="app-container">
""", unsafe_allow_html=True)

# Initialize session states
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'map_date_range' not in st.session_state:
    st.session_state.map_date_range = None
if 'selected_depth' not in st.session_state:
    st.session_state.selected_depth = 0
if 'menu_open' not in st.session_state:
    st.session_state.menu_open = False
if 'active_tab' not in st.session_state:
    st.session_state.active_tab = "map"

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
        
    fig = go.Figure()
    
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

# Header and Navigation Structure
st.markdown(f"""
    # Render menu button and navigation
render_menu_button()
with st.sidebar:
    render_navigation()

# Start main content
start_main_content()
        <button class='menu-button' id='menuBtn' onclick="handleMenuClick()">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="3" y1="12" x2="21" y2="12"></line>
                <line x1="3" y1="6" x2="21" y2="6"></line>
                <line x1="3" y1="18" x2="21" y2="18"></line>
            </svg>
        </button>
        <h1 style="color: white; margin-left: 1rem; font-size: 1.25rem;">🌊 Argo Data Explorer</h1>
    </div>
""", unsafe_allow_html=True)

# Side Navigation
st.markdown(f"""<div class="side-panel{'open' if st.session_state.menu_open else ''}">""", unsafe_allow_html=True)

# Navigation buttons
for item in ['map', 'chat', 'stats']:
    button_text = {
        'map': '🗺️ Map View',
        'chat': '🤖 Query Assistant',
        'stats': '📊 Statistics'
    }[item]
    
    if st.button(button_text, key=f'nav_{item}', use_container_width=True):
        st.session_state.active_tab = item

st.markdown("""</div>""", unsafe_allow_html=True)

# Menu toggle button
if st.button("☰", key='menu_toggle', help='Toggle navigation'):
    st.session_state.menu_open = not st.session_state.menu_open

# Enhanced JavaScript for interactivity
st.markdown("""
<script>
    function handleMenuClick() {
        document.getElementById('menu_button').click();
    }

    function handleNavClick(tab) {
        document.getElementById(tab + '_btn').click();
    }

    // Add smooth transitions for content shifts
    document.addEventListener('DOMContentLoaded', function() {
        const mainContent = document.querySelector('.main-content');
        const sidePanel = document.querySelector('.side-panel');
        
        // Add transition class for smooth animations
        setTimeout(() => {
            mainContent.style.transition = 'margin-left 0.3s ease-out';
            sidePanel.style.transition = 'transform 0.3s ease-out';
        }, 100);
    });
</script>
</body>
</html>
""", unsafe_allow_html=True)

# Main content container with enhanced HTML structure
main_content = st.container()
st.markdown(f"""
    <div class="main-content{' shifted' if st.session_state.menu_open else ''}">
        <div class="content-wrapper">
""", unsafe_allow_html=True)

with main_content:
    if st.session_state.active_tab == "map":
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
                    st.markdown("<div class='map-container'>", unsafe_allow_html=True)
                    fig = create_argo_map(df)
                    st.plotly_chart(fig, use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                    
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

    elif st.session_state.active_tab == "chat":
        st.header("🤖 Database Query Assistant")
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

    elif st.session_state.active_tab == "stats":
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

st.markdown("""</div>""", unsafe_allow_html=True)