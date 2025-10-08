# 🌊 Argo Data Explorer

A comprehensive system for exploring and analyzing Argo oceanographic data with AI-powered insights, featuring both Model Context Protocol (MCP) server integration and an intuitive web interface.

## ✨ Features

### 🎯 Core Capabilities
- **Data Ingestion**: Automated processing of NetCDF oceanographic files
- **Dual Database System**: PostgreSQL for structured data + ChromaDB for vector search
- **AI-Powered Queries**: Intelligent routing between SQL and RAG (Retrieval-Augmented Generation)
- **Interactive Web UI**: Full-featured Streamlit dashboard
- **MCP Server**: Standards-compliant server for external integrations
- **Visual Analytics**: Interactive charts and geographic visualizations

### 🔧 System Components

#### 📁 Stage 1: Data Ingestion
- **`load_to_db.py`**: Load NetCDF files into PostgreSQL
- **`populate_vector_db.py`**: Extract metadata and populate vector database
- **`process_all_samples.py`**: Bulk processing of data files
- **`check_schema.py`**: Database schema verification

#### 🧠 Stage 2: AI Analysis  
- **`ask_argo_router.py`**: Smart query routing system
- **`ask_argo_sql.py`**: Direct SQL query generation and execution
- **`ask_argo_rag.py`**: RAG-based contextual analysis

#### 🌐 User Interfaces
- **`streamlit_app.py`**: Complete web-based dashboard
- **`mcp_server.py`**: MCP-compliant server for external tools
- **`launch.py`**: Unified launcher for all services

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- PostgreSQL database
- Google AI API key

### Installation

1. **Clone and setup environment**:
```bash
cd /Users/sharan/Downloads/argo_data_explorer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. **Configure settings**:
Edit `config/settings.py` with your database and API credentials:
```python
DB_USER = "your_db_user"
DB_PASS = "your_db_password"
DB_HOST = "localhost"
DB_PORT = "5432"  
DB_NAME = "argo_db"
TABLE_NAME = "argo_data"
GOOGLE_API_KEY = "your_google_ai_api_key"
```

3. **Initialize data** (if you have NetCDF files):
```bash
python scripts/stage1_ingestion/load_to_db.py
python scripts/stage1_ingestion/populate_vector_db.py
```

### 🎮 Usage Options

#### Option 1: Complete System (Recommended)
```bash
python launch.py start
```
This starts both the MCP server and web UI. Access the dashboard at http://localhost:8501

#### Option 2: Web UI Only
```bash
python launch.py ui
```

#### Option 3: MCP Server Only
```bash  
python launch.py mcp
```

#### Option 4: Traditional CLI
```bash
python scripts/stage2_rag/ask_argo_router.py
```

### 🧪 Testing
```bash
python launch.py test    # Test all connections
python launch.py status  # Show system status
```

## 🎛️ Web Dashboard Features

### 🏠 Dashboard
- System status monitoring
- Quick statistics and metrics  
- One-click database operations
- File management

### 🤖 AI Chat Assistant
- Natural language queries about your data
- Automatic routing between SQL and RAG methods
- Chat history and session management
- Force specific analysis methods

### 📊 Data Analysis
- Interactive data exploration
- Statistical summaries
- Column-wise analysis
- Real-time data preview

### 📈 Visualizations  
- Temperature vs Depth profiles
- Salinity-Temperature relationships
- Geographic distribution maps
- Time series analysis

### ⚙️ Data Management
- File upload interface
- Database reload operations
- Vector database management
- System maintenance tools

## 🔧 MCP Server Integration

The MCP server provides programmatic access to all system functions:

### Available Tools
- `check_database_schema`: Verify database structure
- `load_netcdf_data`: Process and load data files
- `populate_vector_database`: Update semantic search index
- `query_argo_data`: AI-powered data queries
- `classify_query`: Determine optimal query method
- `get_project_status`: System health check
- `extract_netcdf_metadata`: File metadata extraction

### Usage with MCP Clients
The server follows the Model Context Protocol standard and can be integrated with any MCP-compatible client.

## 📊 Architecture

```
┌─────────────────────────────────────────┐
│              Frontend Layer              │
├─────────────────┬───────────────────────┤
│  Streamlit UI   │    MCP Server         │
└─────────────────┴───────────────────────┘
┌─────────────────────────────────────────┐
│            Processing Layer              │
├─────────────────┬───────────────────────┤
│   AI Router     │    Query Engines      │
│                 ├───────────────────────┤
│                 │ SQL Gen │ RAG Engine  │
└─────────────────┴─────────┴─────────────┘
┌─────────────────────────────────────────┐
│             Data Layer                   │
├─────────────────┬───────────────────────┤
│   PostgreSQL    │     ChromaDB          │
│ (Structured)    │   (Vector/Semantic)   │
└─────────────────┴───────────────────────┘
┌─────────────────────────────────────────┐
│             Source Data                  │
│          NetCDF Files                    │
└─────────────────────────────────────────┘
```

## 🛠️ Technical Details

### Dependencies
- **Core**: pandas, numpy, xarray, netCDF4
- **Database**: sqlalchemy, psycopg2-binary, chromadb
- **AI/ML**: google-generativeai, sentence-transformers
- **Web**: streamlit, plotly, altair
- **MCP**: mcp, fastapi, uvicorn

### Query Intelligence
The system automatically determines the best approach for each query:
- **SIMPLE queries**: Direct SQL generation for specific data requests
- **VAGUE queries**: RAG-based analysis using vector similarity search

### Data Flow
1. NetCDF files → Data extraction → PostgreSQL (structured storage)
2. Metadata extraction → Embeddings → ChromaDB (semantic search)
3. User query → Classification → SQL/RAG → AI-generated response

## 📝 Configuration

### Database Setup
```sql
-- Create database
CREATE DATABASE argo_db;

-- The system automatically creates tables as needed
```

### Environment Variables (Optional)
```bash
export ARGO_DB_HOST=localhost
export ARGO_DB_PORT=5432
export ARGO_GOOGLE_API_KEY=your_key_here
```

## 🔍 Troubleshooting

### Common Issues

1. **Database Connection Failed**:
   - Verify PostgreSQL is running
   - Check credentials in `config/settings.py`
   - Ensure database exists

2. **API Key Issues**:
   - Verify Google AI API key is valid
   - Check API quotas and billing

3. **Import Errors**:
   - Ensure virtual environment is activated
   - Reinstall requirements: `pip install -r requirements.txt`

4. **No Data Available**:
   - Add NetCDF files to `data/netcdf_files/`
   - Run data loading scripts

### Getting Help
```bash
python launch.py test    # Diagnose system issues
python launch.py status  # Check service status
```

## 🤝 Contributing

This system is designed to be modular and extensible:
- Add new data sources by extending ingestion scripts
- Create additional visualizations in the Streamlit interface
- Extend MCP server with custom tools
- Add new AI models or query methods

## 📄 License

Open source - feel free to modify and distribute.

## 🙏 Acknowledgments

- Argo Program for oceanographic data standards
- Google AI for Gemini API
- ChromaDB team for vector database capabilities
- Streamlit team for the amazing web framework

---

**Ready to explore the oceans with AI? 🌊✨**

Run `python launch.py start` and dive in!