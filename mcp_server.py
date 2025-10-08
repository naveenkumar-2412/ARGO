#!/usr/bin/env python3
"""
Argo Data Explorer MCP Server

This MCP (Model Context Protocol) server provides tools to interact with the Argo oceanographic
data system, including data ingestion, database operations, vector search, and AI-powered queries.
"""

import asyncio
import os
import sys
import json
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import traceback
from sqlalchemy import create_engine

from mcp.server import Server
from mcp.types import (
    Resource, Tool, TextContent, ListResourcesResult, 
    ListToolsResult, CallToolResult
)
import mcp.server.stdio
from pydantic import BaseModel

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Import project modules
try:
    from config.settings import *
    from scripts.stage1_ingestion.load_to_db import parse_netcdf as load_netcdf_to_db
    from scripts.stage1_ingestion.populate_vector_db import extract_metadata, populate_db as populate_vector_db
    from scripts.stage1_ingestion.check_schema import check_actual_schema
    from scripts.stage2_rag.ask_argo_router import get_query_type
    from scripts.stage2_rag.ask_argo_sql import get_ai_answer_sql
    from scripts.stage2_rag.ask_argo_rag import get_ai_answer_rag
except ImportError as e:
    print(f"Warning: Could not import some project modules: {e}")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ArgoMCPServer:
    """Main MCP server class for Argo data explorer operations."""
    
    def __init__(self):
        self.server = Server("argo-data-explorer")
        self.data_dir = project_root / "data"
        self.vector_db_dir = project_root / "vector_db"
        self.netcdf_dir = self.data_dir / "netcdf_files"
        
        # Register tools and resources
        self._register_tools()
        self._register_resources()

    def _register_resources(self):
        """Register available resources."""
        @self.server.list_resources()
        async def list_resources() -> ListResourcesResult:
            resources = []
            
            # Add project files as resources
            resources.extend([
                Resource(
                    uri=f"file://{project_root}/config/settings.py",
                    name="Configuration Settings",
                    description="Database and API configuration settings",
                    mimeType="text/x-python"
                ),
                Resource(
                    uri=f"file://{project_root}/data",
                    name="Data Directory",
                    description="Contains NetCDF files and indices",
                    mimeType="application/octet-stream"
                ),
                Resource(
                    uri=f"file://{project_root}/vector_db",
                    name="Vector Database",
                    description="ChromaDB vector database for semantic search",
                    mimeType="application/octet-stream"
                )
            ])
            
            return ListResourcesResult(resources=resources)

    def _register_tools(self):
        """Register all available tools."""
        
        @self.server.list_tools()
        async def list_tools() -> ListToolsResult:
            return ListToolsResult(
                tools=[
                    # Data ingestion tools
                    Tool(
                        name="check_database_schema",
                        description="Check the current database schema and column names",
                        inputSchema={
                            "type": "object",
                            "properties": {},
                            "required": []
                        }
                    ),
                    Tool(
                        name="load_netcdf_data",
                        description="Load NetCDF files into PostgreSQL database",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "file_pattern": {
                                    "type": "string",
                                    "description": "File pattern to match (e.g., '*.nc')"
                                }
                            },
                            "required": []
                        }
                    ),
                    Tool(
                        name="populate_vector_database",
                        description="Populate ChromaDB vector database with metadata from NetCDF files",
                        inputSchema={
                            "type": "object",
                            "properties": {},
                            "required": []
                        }
                    ),
                    Tool(
                        name="list_netcdf_files",
                        description="List available NetCDF files in the data directory",
                        inputSchema={
                            "type": "object",
                            "properties": {},
                            "required": []
                        }
                    ),
                    # Query tools
                    Tool(
                        name="query_argo_data",
                        description="Query Argo data using AI-powered routing (SQL or RAG)",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "question": {
                                    "type": "string",
                                    "description": "The question about Argo data"
                                },
                                "force_method": {
                                    "type": "string",
                                    "description": "Force specific method: 'sql' or 'rag' (optional)",
                                    "enum": ["sql", "rag"]
                                }
                            },
                            "required": ["question"]
                        }
                    ),
                    Tool(
                        name="classify_query",
                        description="Classify a query as SIMPLE (SQL) or VAGUE (RAG)",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "question": {
                                    "type": "string",
                                    "description": "The question to classify"
                                }
                            },
                            "required": ["question"]
                        }
                    ),
                    # System tools
                    Tool(
                        name="get_project_status",
                        description="Get overall status of the Argo data explorer project",
                        inputSchema={
                            "type": "object",
                            "properties": {},
                            "required": []
                        }
                    ),
                    Tool(
                        name="extract_netcdf_metadata",
                        description="Extract metadata from a specific NetCDF file",
                        inputSchema={
                            "type": "object",
                            "properties": {
                                "filename": {
                                    "type": "string",
                                    "description": "Name of the NetCDF file"
                                }
                            },
                            "required": ["filename"]
                        }
                    )
                ]
            )

        # Tool implementations
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
            try:
                if name == "check_database_schema":
                    return await self._check_database_schema()
                
                elif name == "load_netcdf_data":
                    file_pattern = arguments.get("file_pattern", "*.nc")
                    return await self._load_netcdf_data(file_pattern)
                
                elif name == "populate_vector_database":
                    return await self._populate_vector_database()
                
                elif name == "list_netcdf_files":
                    return await self._list_netcdf_files()
                
                elif name == "query_argo_data":
                    question = arguments["question"]
                    force_method = arguments.get("force_method")
                    return await self._query_argo_data(question, force_method)
                
                elif name == "classify_query":
                    question = arguments["question"]
                    return await self._classify_query(question)
                
                elif name == "get_project_status":
                    return await self._get_project_status()
                
                elif name == "extract_netcdf_metadata":
                    filename = arguments["filename"]
                    return await self._extract_netcdf_metadata(filename)
                
                else:
                    return CallToolResult(
                        content=[TextContent(
                            type="text",
                            text=f"Unknown tool: {name}"
                        )]
                    )
                    
            except Exception as e:
                logger.error(f"Error calling tool {name}: {e}")
                logger.error(traceback.format_exc())
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text=f"Error: {str(e)}"
                    )]
                )

    # Tool implementation methods
    async def _check_database_schema(self) -> CallToolResult:
        """Check database schema."""
        try:
            # Import here to avoid issues if DB is not available
            import io
            from contextlib import redirect_stdout
            
            f = io.StringIO()
            with redirect_stdout(f):
                check_actual_schema()
            output = f.getvalue()
            
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Database Schema Check:\n{output}"
                )]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error checking database schema: {str(e)}"
                )]
            )

    async def _load_netcdf_data(self, file_pattern: str) -> CallToolResult:
        """Load NetCDF data into database."""
        try:
            import glob
            import pandas as pd
            from sqlalchemy import create_engine
            
            netcdf_files = glob.glob(str(self.netcdf_dir / file_pattern))
            if not netcdf_files:
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text=f"No files found matching pattern: {file_pattern}"
                    )]
                )
            
            all_profiles = []
            processed_count = 0
            
            for filepath in netcdf_files[:5]:  # Limit for demo
                df = load_netcdf_to_db(filepath)
                if df is not None:
                    all_profiles.append(df)
                    processed_count += 1
            
            if all_profiles:
                master_df = pd.concat(all_profiles, ignore_index=True)
                
                # Connect to database and load data
                db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
                engine = create_engine(db_url)
                
                master_df.to_sql(
                    TABLE_NAME,
                    con=engine,
                    if_exists='append',
                    index=False,
                    chunksize=1000
                )
                
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text=f"Successfully loaded {processed_count} files with {len(master_df)} records"
                    )]
                )
            else:
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text="No files could be processed"
                    )]
                )
                
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error loading NetCDF data: {str(e)}"
                )]
            )

    async def _populate_vector_database(self) -> CallToolResult:
        """Populate vector database."""
        try:
            import io
            from contextlib import redirect_stdout
            
            f = io.StringIO()
            with redirect_stdout(f):
                populate_vector_db()
            output = f.getvalue()
            
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Vector Database Population:\n{output}"
                )]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error populating vector database: {str(e)}"
                )]
            )

    async def _list_netcdf_files(self) -> CallToolResult:
        """List available NetCDF files."""
        try:
            if not self.netcdf_dir.exists():
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text="NetCDF directory does not exist"
                    )]
                )
            
            nc_files = list(self.netcdf_dir.glob("*.nc"))
            if not nc_files:
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text="No NetCDF files found"
                    )]
                )
            
            file_list = "\n".join([f"- {f.name}" for f in nc_files])
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Available NetCDF files ({len(nc_files)}):\n{file_list}"
                )]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error listing files: {str(e)}"
                )]
            )

    async def _query_argo_data(self, question: str, force_method: Optional[str] = None) -> CallToolResult:
        """Query Argo data using AI routing."""
        try:
            # Create database connection
            db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
            engine = create_engine(db_url)
            
            # Route the query based on force_method or AI classification
            if force_method:
                method = force_method
            else:
                method = get_query_type(question).lower()
            
            # Execute query using appropriate method
            if method == 'sql':
                answer, context = get_ai_answer_sql(question, engine)
            else:
                answer, context = get_ai_answer_rag(question, engine)
            
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Answer: {answer}\n\nContext: {context}"
                )]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error processing query: {str(e)}"
                )]
            )
        try:
            from sqlalchemy import create_engine
            import google.generativeai as genai
            
            # Configure API
            genai.configure(api_key=GOOGLE_API_KEY)
            db_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
            db_engine = create_engine(db_url)
            
            if force_method:
                query_type = force_method.upper()
            else:
                query_type = get_query_type(question)
            
            if query_type == 'SIMPLE' or force_method == 'sql':
                answer = get_ai_answer_sql(question, db_engine)
            else:
                answer = get_ai_answer_rag(question, db_engine)
            
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Query Type: {query_type}\n\nAnswer:\n{answer}"
                )]
            )
            
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error querying Argo data: {str(e)}"
                )]
            )

    async def _classify_query(self, question: str) -> CallToolResult:
        """Classify a query."""
        try:
            import google.generativeai as genai
            genai.configure(api_key=GOOGLE_API_KEY)
            
            query_type = get_query_type(question)
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Query Classification: {query_type}\n\nExplanation:\n- SIMPLE: Direct questions answerable with SQL\n- VAGUE: Complex questions requiring context from vector search"
                )]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error classifying query: {str(e)}"
                )]
            )

    async def _get_project_status(self) -> CallToolResult:
        """Get project status."""
        try:
            status = {
                "project_root": str(project_root),
                "data_directory": str(self.data_dir),
                "vector_db_directory": str(self.vector_db_dir),
                "netcdf_directory": str(self.netcdf_dir),
                "netcdf_files_count": len(list(self.netcdf_dir.glob("*.nc"))) if self.netcdf_dir.exists() else 0,
                "vector_db_exists": self.vector_db_dir.exists(),
                "data_dir_exists": self.data_dir.exists(),
            }
            
            status_text = "Argo Data Explorer Status:\n" + "\n".join(
                f"- {k}: {v}" for k, v in status.items()
            )
            
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=status_text
                )]
            )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error getting project status: {str(e)}"
                )]
            )

    async def _extract_netcdf_metadata(self, filename: str) -> CallToolResult:
        """Extract metadata from a NetCDF file."""
        try:
            filepath = self.netcdf_dir / filename
            if not filepath.exists():
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text=f"File not found: {filename}"
                    )]
                )
            
            metadata = extract_metadata(str(filepath))
            if metadata:
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text=f"Metadata for {filename}:\n\nDocument: {metadata['document']}\n\nMetadata: {json.dumps(metadata['metadata'], indent=2)}"
                    )]
                )
            else:
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text=f"Could not extract metadata from {filename}"
                    )]
                )
        except Exception as e:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Error extracting metadata: {str(e)}"
                )]
            )

    async def run(self):
        """Run the MCP server."""
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream, 
                write_stream, 
                self.server.create_initialization_options()
            )

async def main():
    """Main entry point."""
    server = ArgoMCPServer()
    await server.run()

if __name__ == "__main__":
    asyncio.run(main())