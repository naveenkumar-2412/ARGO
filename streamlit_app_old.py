import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import sys
import asyncio
import subprocess
import json
from typing import Dict, Any, Optional
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Import project modules
try:
    from config.settings import *
    from scripts.stage2_rag.ask_argo_router import get_query_type
    from scripts.stage2_rag.ask_argo_sql import get_ai_answer_sql
    from scripts.stage2_rag.ask_argo_rag import get_ai_answer_rag
    from scripts.stage1_ingestion.check_schema import check_actual_schema
    from sqlalchemy import create_engine
    import google.generativeai as genai
except ImportError as e:
    st.error(f"Import error: {e}")

# Configure Streamlit page
st.set_page_config(
    page_title="🌊 Argo Data Explorer",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .status-good {
        color: #28a745;
    }
    .status-warning {
        color: #ffc107;
    }
    .status-error {
        color: #dc3545;
    }
</style>
""", unsafe_allow_html=True)

class ArgoDataExplorerUI:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.data_dir = self.project_root / "data"
        self.netcdf_dir = self.data_dir / "netcdf_files"
        self.vector_db_dir = self.project_root / "vector_db"
        
        # Initialize session state
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'db_engine' not in st.session_state:
            st.session_state.db_engine = None
            
    def initialize_connections(self):
        """Initialize database and API connections."""
        try:
            if st.session_state.db_engine is None:
                db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
                st.session_state.db_engine = create_engine(db_url)
                
            if "YOUR_GOOGLE_API_KEY" not in GOOGLE_API_KEY:
                genai.configure(api_key=GOOGLE_API_KEY)
                
            return True
        except Exception as e:
            st.error(f"Connection error: {e}")
            return False
    
    def render_header(self):
        """Render the main header."""
        st.markdown('<h1 class="main-header">🌊 Argo Data Explorer</h1>', unsafe_allow_html=True)
        st.markdown("**Explore oceanographic data with AI-powered analysis**")
        st.divider()
    
    def render_sidebar(self):
        """Render the sidebar with navigation and status."""
        with st.sidebar:
            st.header("🎛️ Control Panel")
            
            # Navigation
            page = st.radio(
                "Choose a section:",
                ["🏠 Dashboard", "📊 Data Analysis", "🤖 AI Chat", "⚙️ Data Management", "📈 Visualization"],
                key="navigation"
            )
            
            st.divider()
            
            # System Status
            st.subheader("📊 System Status")
            self.render_system_status()
            
            return page
    
    def render_system_status(self):
        """Render system status indicators."""
        # Check file system
        netcdf_count = len(list(self.netcdf_dir.glob("*.nc"))) if self.netcdf_dir.exists() else 0
        vector_db_exists = self.vector_db_dir.exists()
        
        # Database connection
        db_connected = False
        try:
            if st.session_state.db_engine:
                with st.session_state.db_engine.connect() as conn:
                    conn.execute("SELECT 1")
                db_connected = True
        except:
            pass
        
        # Status indicators
        st.markdown("**📁 Data Files:**")
        st.markdown(f"NetCDF Files: {netcdf_count}")
        
        st.markdown("**🗄️ Databases:**")
        st.markdown(f"PostgreSQL: {'✅' if db_connected else '❌'}")
        st.markdown(f"Vector DB: {'✅' if vector_db_exists else '❌'}")
        
        st.markdown("**🔧 Services:**")
        st.markdown("API Key: ✅" if "YOUR_GOOGLE_API_KEY" not in GOOGLE_API_KEY else "API Key: ❌")
    
    def render_dashboard(self):
        """Render the main dashboard."""
        st.header("🏠 Dashboard")
        
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            netcdf_count = len(list(self.netcdf_dir.glob("*.nc"))) if self.netcdf_dir.exists() else 0
            st.metric("NetCDF Files", netcdf_count, help="Number of available data files")
        
        with col2:
            try:
                if st.session_state.db_engine:
                    result = st.session_state.db_engine.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}")
                    record_count = result.scalar()
                    st.metric("Database Records", f"{record_count:,}", help="Total records in database")
                else:
                    st.metric("Database Records", "Not connected")
            except:
                st.metric("Database Records", "Error")
        
        with col3:
            vector_count = "Unknown"
            try:
                import chromadb
                client = chromadb.PersistentClient(path=str(self.vector_db_dir))
                collection = client.get_or_create_collection("argo_metadata")
                vector_count = collection.count()
            except:
                pass
            st.metric("Vector Embeddings", vector_count, help="Number of semantic embeddings")
        
        with col4:
            st.metric("AI Models", "Active" if "YOUR_GOOGLE_API_KEY" not in GOOGLE_API_KEY else "Inactive")
        
        st.divider()
        
        # Quick Actions
        st.subheader("🚀 Quick Actions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔍 Check Database Schema", use_container_width=True):
                with st.spinner("Checking database schema..."):
                    try:
                        import io
                        from contextlib import redirect_stdout
                        
                        f = io.StringIO()
                        with redirect_stdout(f):
                            check_actual_schema()
                        output = f.getvalue()
                        
                        st.success("Schema checked successfully!")
                        st.code(output, language="text")
                    except Exception as e:
                        st.error(f"Error checking schema: {e}")
        
        with col2:
            if st.button("📚 Populate Vector DB", use_container_width=True):
                with st.spinner("Populating vector database..."):
                    try:
                        from scripts.stage1_ingestion.populate_vector_db import populate_db
                        import io
                        from contextlib import redirect_stdout
                        
                        f = io.StringIO()
                        with redirect_stdout(f):
                            populate_db()
                        output = f.getvalue()
                        
                        st.success("Vector database populated!")
                        st.code(output, language="text")
                    except Exception as e:
                        st.error(f"Error populating vector DB: {e}")
        
        with col3:
            if st.button("📋 List Data Files", use_container_width=True):
                if self.netcdf_dir.exists():
                    files = list(self.netcdf_dir.glob("*.nc"))
                    if files:
                        st.success(f"Found {len(files)} NetCDF files:")
                        for f in files[:10]:  # Show first 10
                            st.text(f"• {f.name}")
                        if len(files) > 10:
                            st.text(f"... and {len(files) - 10} more files")
                    else:
                        st.warning("No NetCDF files found")
                else:
                    st.error("Data directory not found")
    
    def render_ai_chat(self):
        """Render the AI chat interface."""
        st.header("🤖 AI Chat Assistant")
        st.markdown("Ask questions about your Argo oceanographic data!")
        
        # Chat input
        question = st.text_input(
            "Ask a question:",
            placeholder="e.g., What is the average temperature in the Indian Ocean?",
            key="chat_input"
        )
        
        col1, col2, col3 = st.columns([1, 1, 3])
        
        with col1:
            force_sql = st.button("🔍 Force SQL Query", help="Force SQL-based analysis")
        
        with col2:
            force_rag = st.button("🧠 Force RAG Query", help="Force RAG-based analysis")
        
        if question and (st.button("Send", key="send_btn") or force_sql or force_rag):
            with st.spinner("Processing your question..."):
                try:
                    # Determine query method
                    if force_sql:
                        query_type = "SIMPLE"
                        method = "SQL (Forced)"
                    elif force_rag:
                        query_type = "VAGUE"
                        method = "RAG (Forced)"
                    else:
                        query_type = get_query_type(question)
                        method = f"{query_type} (Auto-detected)"
                    
                    # Get answer
                    if query_type == "SIMPLE" or force_sql:
                        answer = get_ai_answer_sql(question, st.session_state.db_engine)
                    else:
                        answer = get_ai_answer_rag(question, st.session_state.db_engine)
                    
                    # Add to chat history
                    st.session_state.chat_history.append({
                        "question": question,
                        "answer": answer,
                        "method": method
                    })
                    
                    # Display result
                    st.success(f"Analysis Method: {method}")
                    st.markdown("**Answer:**")
                    st.markdown(answer)
                    
                except Exception as e:
                    st.error(f"Error processing question: {e}")
        
        # Chat History
        if st.session_state.chat_history:
            st.divider()
            st.subheader("💬 Chat History")
            
            for i, chat in enumerate(reversed(st.session_state.chat_history[-10:])):  # Show last 10
                with st.expander(f"Q: {chat['question'][:50]}..." if len(chat['question']) > 50 else f"Q: {chat['question']}"):
                    st.markdown(f"**Method:** {chat['method']}")
                    st.markdown(f"**Answer:** {chat['answer']}")
            
            if st.button("🗑️ Clear Chat History"):
                st.session_state.chat_history = []
                st.experimental_rerun()
    
    def render_data_analysis(self):
        """Render data analysis interface."""
        st.header("📊 Data Analysis")
        
        if not st.session_state.db_engine:
            st.error("Database connection required for data analysis")
            return
        
        try:
            # Sample data query
            query = f"SELECT * FROM {TABLE_NAME} LIMIT 1000"
            df = pd.read_sql(query, st.session_state.db_engine)
            
            if df.empty:
                st.warning("No data found in database")
                return
            
            st.success(f"Loaded {len(df)} records for analysis")
            
            # Data overview
            st.subheader("📋 Data Overview")
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Records", len(df))
                st.metric("Columns", len(df.columns))
            
            with col2:
                if 'TEMP' in df.columns:
                    st.metric("Avg Temperature", f"{df['TEMP'].mean():.2f}°C")
                if 'PSAL' in df.columns:
                    st.metric("Avg Salinity", f"{df['PSAL'].mean():.2f}")
            
            # Column selector
            st.subheader("🔍 Column Analysis")
            numeric_columns = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
            
            if numeric_columns:
                selected_col = st.selectbox("Select column to analyze:", numeric_columns)
                
                if selected_col:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Histogram
                        fig = px.histogram(df, x=selected_col, title=f"Distribution of {selected_col}")
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        # Box plot
                        fig = px.box(df, y=selected_col, title=f"Box Plot of {selected_col}")
                        st.plotly_chart(fig, use_container_width=True)
            
            # Raw data view
            st.subheader("📊 Raw Data Sample")
            st.dataframe(df.head(100), use_container_width=True)
            
        except Exception as e:
            st.error(f"Error loading data: {e}")
    
    def render_visualization(self):
        """Render visualization interface."""
        st.header("📈 Data Visualization")
        
        if not st.session_state.db_engine:
            st.error("Database connection required for visualization")
            return
        
        try:
            # Load data
            query = f"SELECT * FROM {TABLE_NAME} WHERE \"TEMP\" IS NOT NULL AND \"PSAL\" IS NOT NULL LIMIT 5000"
            df = pd.read_sql(query, st.session_state.db_engine)
            
            if df.empty:
                st.warning("No data available for visualization")
                return
            
            # Visualization options
            viz_type = st.selectbox(
                "Choose visualization:",
                ["Temperature vs Depth", "Salinity vs Temperature", "Geographic Distribution", "Time Series"]
            )
            
            if viz_type == "Temperature vs Depth":
                if 'TEMP' in df.columns and 'PRES' in df.columns:
                    fig = px.scatter(df.sample(1000), x='TEMP', y='PRES', 
                                   title='Temperature vs Pressure (Depth)',
                                   labels={'PRES': 'Pressure (depth proxy)', 'TEMP': 'Temperature (°C)'})
                    fig.update_yaxis(autorange="reversed")  # Depth increases downward
                    st.plotly_chart(fig, use_container_width=True)
            
            elif viz_type == "Salinity vs Temperature":
                if 'TEMP' in df.columns and 'PSAL' in df.columns:
                    fig = px.scatter(df.sample(1000), x='TEMP', y='PSAL',
                                   title='Temperature vs Salinity',
                                   labels={'TEMP': 'Temperature (°C)', 'PSAL': 'Salinity'})
                    st.plotly_chart(fig, use_container_width=True)
            
            elif viz_type == "Geographic Distribution":
                if 'LATITUDE' in df.columns and 'LONGITUDE' in df.columns:
                    fig = px.scatter_mapbox(df.sample(500), lat='LATITUDE', lon='LONGITUDE',
                                          hover_data=['TEMP', 'PSAL'],
                                          mapbox_style="open-street-map",
                                          title='Geographic Distribution of Measurements')
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("Geographic coordinates not available")
            
            elif viz_type == "Time Series":
                if 'JULD' in df.columns and 'TEMP' in df.columns:
                    # Group by date and calculate mean
                    df_ts = df.groupby('JULD')['TEMP'].mean().reset_index()
                    fig = px.line(df_ts, x='JULD', y='TEMP',
                                title='Temperature Time Series')
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("Time series data not available")
            
        except Exception as e:
            st.error(f"Error creating visualization: {e}")
    
    def render_data_management(self):
        """Render data management interface."""
        st.header("⚙️ Data Management")
        
        # File upload section
        st.subheader("📤 Upload NetCDF Files")
        uploaded_files = st.file_uploader(
            "Choose NetCDF files",
            accept_multiple_files=True,
            type=['nc']
        )
        
        if uploaded_files:
            for file in uploaded_files:
                st.write(f"📁 {file.name} ({file.size} bytes)")
            
            if st.button("💾 Save Uploaded Files"):
                try:
                    for file in uploaded_files:
                        file_path = self.netcdf_dir / file.name
                        with open(file_path, 'wb') as f:
                            f.write(file.getvalue())
                    st.success(f"Uploaded {len(uploaded_files)} files successfully!")
                except Exception as e:
                    st.error(f"Error uploading files: {e}")
        
        st.divider()
        
        # Database operations
        st.subheader("🗄️ Database Operations")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Reload Data to DB", use_container_width=True):
                with st.spinner("Loading NetCDF data to database..."):
                    try:
                        from scripts.stage1_ingestion.load_to_db import parse_netcdf
                        import glob
                        
                        netcdf_files = glob.glob(str(self.netcdf_dir / "*.nc"))
                        all_profiles = []
                        
                        for filepath in netcdf_files[:5]:  # Limit for demo
                            df = parse_netcdf(filepath)
                            if df is not None:
                                all_profiles.append(df)
                        
                        if all_profiles:
                            master_df = pd.concat(all_profiles, ignore_index=True)
                            master_df.to_sql(
                                TABLE_NAME,
                                con=st.session_state.db_engine,
                                if_exists='replace',
                                index=False,
                                chunksize=1000
                            )
                            st.success(f"Loaded {len(master_df)} records to database!")
                        else:
                            st.warning("No data could be processed")
                    except Exception as e:
                        st.error(f"Error loading data: {e}")
        
        with col2:
            if st.button("📚 Refresh Vector DB", use_container_width=True):
                with st.spinner("Refreshing vector database..."):
                    try:
                        from scripts.stage1_ingestion.populate_vector_db import populate_db
                        import io
                        from contextlib import redirect_stdout
                        
                        f = io.StringIO()
                        with redirect_stdout(f):
                            populate_db()
                        
                        st.success("Vector database refreshed!")
                    except Exception as e:
                        st.error(f"Error refreshing vector DB: {e}")
        
        with col3:
            if st.button("🧹 Clear Chat History", use_container_width=True):
                st.session_state.chat_history = []
                st.success("Chat history cleared!")
    
    def run(self):
        """Main application runner."""
        self.render_header()
        
        # Initialize connections
        if not self.initialize_connections():
            st.error("Failed to initialize connections. Please check your configuration.")
            return
        
        # Sidebar navigation
        page = self.render_sidebar()
        
        # Main content based on page selection
        if page == "🏠 Dashboard":
            self.render_dashboard()
        elif page == "📊 Data Analysis":
            self.render_data_analysis()
        elif page == "🤖 AI Chat":
            self.render_ai_chat()
        elif page == "📈 Visualization":
            self.render_visualization()
        elif page == "⚙️ Data Management":
            self.render_data_management()

def main():
    """Main function."""
    app = ArgoDataExplorerUI()
    app.run()

if __name__ == "__main__":
    main()