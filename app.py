import streamlit as st
import pandas as pd
import xmltodict
import requests
import json
from datetime import datetime
import io
import numpy as np
from pymongo import MongoClient
import os
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
from streamlit_option_menu import option_menu
import base64
import PyPDF2
import pdfplumber
import tabula

# --------------------------
# Configuration
# --------------------------
BACKEND_URL = "http://localhost:3000"  # Your Node.js backend URL

# MongoDB Connection (using existing collections)
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://hariharannmit2022_db_user:RHCNPTwk18EXngir@cluster0.oxxao8x.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
client = MongoClient(MONGO_URI)
db = client['test']  # Use your existing database
auditing_collection = db['auditings']  # Your existing auditing collection
correct_collection = db['correct_records']  # New collection for correct data
error_collection = db['error_records']  # New collection for error data

# Page Configuration
st.set_page_config(
    page_title="Data Processing Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Responsive UI Design
st.markdown("""
<style>
    /* Import professional fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Source+Sans+Pro:wght@300;400;600;700&display=swap');
    
    /* Attractive color palette with gradients */
    :root {
        --primary: #2563eb;
        --primary-light: #3b82f6;
        --primary-dark: #1d4ed8;
        --secondary: #64748b;
        --success: #059669;
        --warning: #d97706;
        --error: #dc2626;
        --info: #0891b2;
        --gray-50: #f8fafc;
        --gray-100: #f1f5f9;
        --gray-200: #e2e8f0;
        --gray-300: #cbd5e1;
        --gray-400: #94a3b8;
        --gray-500: #64748b;
        --gray-600: #475569;
        --gray-700: #334155;
        --gray-800: #1e293b;
        --gray-900: #0f172a;
        --white: #ffffff;
        --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
        --shadow: 0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1);
        --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
        --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
        --shadow-xl: 0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1);
        --gradient-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --gradient-success: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        --gradient-warning: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        --gradient-error: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
        --gradient-bg: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Global typography */
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* Attractive header with gradient */
    .main-header {
        background: var(--gradient-primary);
        border: none;
        border-radius: 0 0 20px 20px;
        padding: 3rem 2rem;
        margin: -1rem -1rem 2rem -1rem;
        box-shadow: var(--shadow-xl);
        text-align: center;
        position: relative;
        z-index: 1;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(45deg, transparent 30%, rgba(255,255,255,0.1) 50%, transparent 70%);
        animation: shimmer 3s infinite;
    }
    
    @keyframes shimmer {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    .main-header h1 {
        font-family: 'Source Sans Pro', sans-serif;
        font-size: 2.25rem;
        font-weight: 800;
        color: white;
        margin: 0 0 0.5rem 0;
        letter-spacing: -0.025em;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        position: relative;
        z-index: 2;
    }
    
    .main-header p {
        font-size: 1.125rem;
        color: rgba(255,255,255,0.9);
        margin: 0;
        font-weight: 400;
        position: relative;
        z-index: 2;
    }
    
    /* Attractive cards with gradients */
    .metric-card {
        background: var(--white);
        border: none;
        border-radius: 16px;
        padding: 2rem;
        box-shadow: var(--shadow-lg);
        margin-bottom: 1.5rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: var(--gradient-primary);
    }
    
    .metric-card:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: var(--shadow-xl);
    }
    
    .metric-card:nth-child(1)::before { background: var(--gradient-primary); }
    .metric-card:nth-child(2)::before { background: var(--gradient-success); }
    .metric-card:nth-child(3)::before { background: var(--gradient-warning); }
    .metric-card:nth-child(4)::before { background: var(--gradient-error); }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 800;
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        line-height: 1;
    }
    
    .metric-label {
        font-size: 0.875rem;
        color: var(--gray-600);
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    
    /* Attractive status indicators with gradients */
    .status-success {
        background: var(--gradient-success);
        color: var(--white);
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-size: 0.875rem;
        font-weight: 600;
        display: inline-block;
        box-shadow: var(--shadow-md);
        border: 2px solid rgba(255,255,255,0.2);
    }
    
    .status-error {
        background: var(--gradient-error);
        color: var(--white);
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-size: 0.875rem;
        font-weight: 600;
        display: inline-block;
        box-shadow: var(--shadow-md);
        border: 2px solid rgba(255,255,255,0.2);
    }
    
    .status-warning {
        background: var(--gradient-warning);
        color: var(--white);
        padding: 0.5rem 1rem;
        border-radius: 25px;
        font-size: 0.875rem;
        font-weight: 600;
        display: inline-block;
        box-shadow: var(--shadow-md);
        border: 2px solid rgba(255,255,255,0.2);
    }
    
    /* Attractive buttons with gradients */
    .stButton > button {
        background: var(--gradient-primary);
        color: var(--white);
        border: none;
        border-radius: 25px;
        padding: 0.875rem 2rem;
        font-weight: 600;
        font-size: 0.875rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: var(--shadow-lg);
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left 0.5s;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.05);
        box-shadow: var(--shadow-xl);
    }
    
    .stButton > button:hover::before {
        left: 100%;
    }
    
    /* Attractive file uploader */
    .stFileUploader > div > div {
        border: 3px dashed var(--primary);
        border-radius: 20px;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
        padding: 3rem 2rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .stFileUploader > div > div::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: var(--gradient-primary);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .stFileUploader > div > div:hover {
        border-color: var(--primary-dark);
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        box-shadow: var(--shadow-lg);
        transform: scale(1.02);
    }
    
    .stFileUploader > div > div:hover::before {
        opacity: 0.05;
    }
    
    /* Attractive progress bars */
    .stProgress > div > div > div > div {
        background: var(--gradient-primary);
        border-radius: 10px;
        box-shadow: var(--shadow-md);
    }
    
    /* Attractive sidebar */
    .sidebar .sidebar-content {
        background: var(--gradient-bg);
        border-right: 1px solid var(--gray-200);
    }
    
    /* Attractive tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: var(--gray-100);
        border-radius: 15px;
        padding: 0.5rem;
        box-shadow: var(--shadow-sm);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 10px;
        padding: 0.875rem 1.5rem;
        border: none;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        font-weight: 600;
        color: var(--gray-600);
    }
    
    .stTabs [aria-selected="true"] {
        background: var(--gradient-primary);
        color: var(--white);
        box-shadow: var(--shadow-md);
        transform: translateY(-2px);
    }
    
    /* Professional expanders */
    .streamlit-expanderHeader {
        background: var(--white);
        border: 1px solid var(--gray-200);
        border-radius: 8px;
        font-weight: 500;
        color: var(--gray-700);
    }
    
    /* Professional data tables */
    .dataframe {
        border: 1px solid var(--gray-200);
        border-radius: 8px;
        overflow: hidden;
        box-shadow: var(--shadow-sm);
    }
    
    /* Professional message boxes */
    .stSuccess {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-radius: 8px;
        color: var(--success);
    }
    
    .stError {
        background: #fef2f2;
        border: 1px solid #fecaca;
        border-radius: 8px;
        color: var(--error);
    }
    
    .stWarning {
        background: #fffbeb;
        border: 1px solid #fed7aa;
        border-radius: 8px;
        color: var(--warning);
    }
    
    .stInfo {
        background: #f0f9ff;
        border: 1px solid #bae6fd;
        border-radius: 8px;
        color: var(--info);
    }
    
    /* Attractive section cards */
    .section-card {
        background: var(--white);
        border: none;
        border-radius: 20px;
        padding: 2.5rem;
        margin-bottom: 2rem;
        box-shadow: var(--shadow-lg);
        position: relative;
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .section-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 6px;
        background: var(--gradient-primary);
    }
    
    .section-card:hover {
        transform: translateY(-5px);
        box-shadow: var(--shadow-xl);
    }
    
    .section-title {
        font-family: 'Source Sans Pro', sans-serif;
        font-size: 1.75rem;
        font-weight: 700;
        background: var(--gradient-primary);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.75rem;
        letter-spacing: -0.025em;
    }
    
    .section-subtitle {
        font-size: 1.125rem;
        color: var(--gray-600);
        margin-bottom: 0;
        font-weight: 500;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .main-header {
            padding: 1.5rem 1rem;
        }
        
        .main-header h1 {
            font-size: 1.5rem;
        }
        
        .main-header p {
            font-size: 0.875rem;
        }
        
        .metric-card {
            padding: 1rem;
        }
        
        .metric-value {
            font-size: 1.5rem;
        }
        
        .section-card {
            padding: 1.5rem;
        }
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--gray-100);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--gray-300);
        border-radius: 3px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--gray-400);
    }
    
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Remove default Streamlit padding */
    .main .block-container {
        padding-top: 0;
        padding-left: 1rem;
        padding-right: 1rem;
        max-width: 100%;
    }
    
    /* Full width header */
    .stApp > header {
        background-color: transparent;
    }
    
    .stApp {
        margin-top: 0;
    }
</style>
""", unsafe_allow_html=True)

# Main Header
st.markdown("""
<div class="main-header">
    <h1>DataForge Pro</h1>
    <p>Intelligent Data Processing & Analytics Platform</p>
</div>
""", unsafe_allow_html=True)

# --------------------------
# Enhanced Visualization Functions
# --------------------------
def create_metric_card(title, value, delta=None, delta_color="normal"):
    """Create a beautiful metric card"""
    if delta:
        st.metric(
            label=title,
            value=value,
            delta=delta,
            delta_color=delta_color
        )
    else:
        st.metric(label=title, value=value)

def create_pie_chart(data, title, colors=None):
    """Create an enhanced pie chart"""
    if not colors:
        colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe']
    
    fig = go.Figure(data=[go.Pie(
        labels=data['labels'],
        values=data['values'],
        hole=0.3,
        marker_colors=colors,
        textinfo='label+percent',
        textfont_size=12,
        hovertemplate='<b>%{label}</b><br>Value: %{value}<br>Percentage: %{percent}<extra></extra>'
    )])
    
    fig.update_layout(
        title=dict(
            text=title,
            x=0.5,
            font=dict(size=16, color='#2c3e50')
        ),
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.01
        ),
        height=400,
        margin=dict(l=0, r=0, t=40, b=0)
    )
    
    return fig

def create_bar_chart(data, title, x_col, y_col, color_col=None):
    """Create an enhanced bar chart"""
    if color_col:
        fig = px.bar(
            data, 
            x=x_col, 
            y=y_col, 
            color=color_col,
            title=title,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
    else:
        fig = px.bar(
            data, 
            x=x_col, 
            y=y_col,
            title=title,
            color_discrete_sequence=['#667eea']
        )
    
    fig.update_layout(
        title=dict(
            text=title,
            x=0.5,
            font=dict(size=16, color='#2c3e50')
        ),
        height=400,
        margin=dict(l=0, r=0, t=40, b=0),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

def create_timeline_chart(data, title):
    """Create a timeline chart for processing history"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=data['dates'],
        y=data['values'],
        mode='lines+markers',
        name='Processing Activity',
        line=dict(color='#667eea', width=3),
        marker=dict(size=8, color='#764ba2'),
        hovertemplate='<b>%{x}</b><br>Value: %{y}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text=title,
            x=0.5,
            font=dict(size=16, color='#2c3e50')
        ),
        height=400,
        margin=dict(l=0, r=0, t=40, b=0),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
        yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)')
    )
    
    return fig

def create_gauge_chart(value, max_value, title, color='#667eea'):
    """Create a gauge chart for success rate"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = value,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': title},
        delta = {'reference': max_value * 0.8},
        gauge = {
            'axis': {'range': [None, max_value]},
            'bar': {'color': color},
            'steps': [
                {'range': [0, max_value * 0.5], 'color': "lightgray"},
                {'range': [max_value * 0.5, max_value * 0.8], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_value * 0.9
            }
        }
    ))
    
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=40, b=0))
    return fig

# --------------------------
# Function: Process PDF Files (No Tesseract Required)
# --------------------------
def process_pdf_file(file):
    """Process PDF file and extract data as DataFrame using multiple methods"""
    try:
        file.seek(0)  # Reset file pointer
        file_content = file.getvalue()
        
        # Save PDF to temporary file
        temp_pdf = f"temp_pdf_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        with open(temp_pdf, 'wb') as f:
            f.write(file_content)
        
        df = None
        method_used = ""
        
        # Method 1: Try tabula-py for table extraction
        try:
            with st.spinner("🔍 Extracting tables using tabula-py..."):
                tables = tabula.read_pdf(temp_pdf, pages='all', multiple_tables=True)
                
            if tables and len(tables) > 0:
                # Combine all tables if multiple found
                if len(tables) > 1:
                    df = pd.concat(tables, ignore_index=True)
                else:
                    df = tables[0]
                method_used = f"tabula-py (extracted {len(tables)} table(s))"
                
        except Exception as e:
            st.warning(f"Tabula extraction failed: {e}")
        
        # Method 2: Try pdfplumber for text extraction
        if df is None or df.empty:
            try:
                with st.spinner("🔍 Extracting text using pdfplumber..."):
                    with pdfplumber.open(temp_pdf) as pdf:
                        all_text = []
                        for page in pdf.pages:
                            text = page.extract_text()
                            if text:
                                all_text.append(text)
                        
                        if all_text:
                            # Try to parse text as structured data
                            combined_text = "\n".join(all_text)
                            
                            # Look for patterns that might indicate tabular data
                            lines = combined_text.split('\n')
                            data_rows = []
                            
                            for line in lines:
                                # Skip empty lines
                                if not line.strip():
                                    continue
                                
                                # Try to split by common delimiters
                                if '\t' in line:
                                    row = line.split('\t')
                                elif '  ' in line and len(line.split('  ')) > 2:
                                    row = [col.strip() for col in line.split('  ') if col.strip()]
                                elif ',' in line and len(line.split(',')) > 2:
                                    row = [col.strip() for col in line.split(',')]
                                else:
                                    # Single column
                                    row = [line.strip()]
                                
                                if len(row) > 1:  # Only add rows with multiple columns
                                    data_rows.append(row)
                            
                            if data_rows:
                                # Create DataFrame
                                max_cols = max(len(row) for row in data_rows)
                                
                                # Pad rows to have same number of columns
                                padded_rows = []
                                for row in data_rows:
                                    padded_row = row + [''] * (max_cols - len(row))
                                    padded_rows.append(padded_row)
                                
                                df = pd.DataFrame(padded_rows)
                                method_used = "pdfplumber (text parsing)"
                                
            except Exception as e:
                st.warning(f"PDFPlumber extraction failed: {e}")
        
        # Method 3: Try PyPDF2 for basic text extraction
        if df is None or df.empty:
            try:
                with st.spinner("🔍 Extracting text using PyPDF2..."):
                    with io.BytesIO(file_content) as pdf_buffer:
                        pdf_reader = PyPDF2.PdfReader(pdf_buffer)
                        text = ""
                        
                        for page in pdf_reader.pages:
                            text += page.extract_text() + "\n"
                        
                        if text.strip():
                            # Create a simple DataFrame with the extracted text
                            lines = text.split('\n')
                            # Filter out empty lines and very short lines
                            filtered_lines = [line.strip() for line in lines if line.strip() and len(line.strip()) > 3]
                            
                            if filtered_lines:
                                df = pd.DataFrame({'Extracted_Text': filtered_lines})
                                method_used = "PyPDF2 (text extraction)"
                                
            except Exception as e:
                st.warning(f"PyPDF2 extraction failed: {e}")
        
        if df is not None and not df.empty:
            # Clean up the DataFrame
            df = df.dropna(how='all')  # Remove completely empty rows
            df = df.loc[:, (df != '').any(axis=0)]  # Remove completely empty columns
            
            # Remove columns with all None values or mostly None values
            df = df.loc[:, ~df.isnull().all()]  # Remove columns that are all NaN
            
            # Find the RiskCategory column and keep only columns up to that point
            risk_category_col = None
            for col in df.columns:
                if 'risk' in str(col).lower() or 'category' in str(col).lower():
                    risk_category_col = col
                    break
            
            if risk_category_col is not None:
                # Get the index of RiskCategory column
                risk_category_idx = df.columns.get_loc(risk_category_col)
                # Keep only columns up to and including RiskCategory
                df = df.iloc[:, :risk_category_idx + 1]
                st.info(f"📊 Kept columns up to '{risk_category_col}' (column {risk_category_idx + 1})")
            else:
                # If RiskCategory not found, look for common patterns and clean up
                # Remove columns that are mostly None, empty strings, or contain only "None"
                columns_to_keep = []
                for col in df.columns:
                    col_values = df[col].astype(str).str.lower()
                    none_count = (col_values == 'none').sum() + df[col].isnull().sum()
                    empty_count = (col_values == '').sum()
                    
                    # Keep column if less than 80% are None/empty
                    if (none_count + empty_count) < len(df) * 0.8:
                        columns_to_keep.append(col)
                    else:
                        st.info(f"🗑️ Removing column '{col}' (mostly None/empty values)")
                
                if columns_to_keep:
                    df = df[columns_to_keep]
                    st.info(f"📊 Kept {len(columns_to_keep)} columns after cleanup")
                else:
                    st.warning("⚠️ All columns were mostly empty, keeping original data")
            
            # Add row numbers
            df.insert(0, 'Row_Number', range(1, len(df) + 1))
            
            st.success(f"✅ PDF processed successfully using {method_used}")
            st.info(f"📋 Final data shape: {df.shape[0]} rows, {df.shape[1]} columns")
            
            # Clean up temporary file
            if os.path.exists(temp_pdf):
                os.remove(temp_pdf)
            
            return df, method_used
        else:
            st.error("❌ Could not extract data from PDF. The PDF might be image-based or have no extractable text.")
            return None, "Failed"
            
    except Exception as e:
        st.error(f"❌ Error during PDF processing: {e}")
        return None, "Failed"

# --------------------------
# Function: Convert Any File to CSV
# --------------------------
def convert_to_csv(file):
    """Convert any file format to CSV DataFrame"""
    try:
        file.seek(0)  # Reset file pointer
        
        if file.name.lower().endswith('.pdf'):
            # Handle PDF files
            df, method = process_pdf_file(file)
            if df is not None:
                csv_content = df.to_csv(index=False)
                return df, csv_content
            else:
                return None, ""
        
        elif file.name.endswith('.csv'):
            df = pd.read_csv(file)
        elif file.name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file)
        elif file.name.endswith('.json'):
            df = pd.read_json(file)
        elif file.name.endswith('.xml'):
            data_dict = xmltodict.parse(file.read())
            df = pd.json_normalize(data_dict)
        else:
            st.error(f"Unsupported file type: {file.name}")
            return None
        
        # Convert to CSV string
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        csv_content = csv_buffer.getvalue()
        
        return df, csv_content
    except Exception as e:
        st.error(f"Error converting file: {e}")
        return None, None

# --------------------------
# Function: Validate Data
# --------------------------
def validate_data(df):
    """Validate data for nulls, duplicates, and data types"""
    errors = []
    correct_rows = []
    error_rows = []
    
    # Create a copy for processing
    df_clean = df.copy()
    
    # Add row numbers for tracking
    df_clean['_row_number'] = range(1, len(df_clean) + 1)
    
    for index, row in df_clean.iterrows():
        row_errors = []
        is_valid = True
        
        # 1. Check for null values in critical columns
        for col in df_clean.columns:
            if col == '_row_number':
                continue
            if pd.isna(row[col]) or row[col] == '':
                row_errors.append(f"Null value in column '{col}'")
                is_valid = False
        
        # 2. Check for duplicate rows
        if df_clean.duplicated(subset=[col for col in df_clean.columns if col != '_row_number']).iloc[index]:
            row_errors.append("Duplicate row detected")
            is_valid = False
        
        # 3. Data type validation
        for col in df_clean.columns:
            if col == '_row_number':
                continue
            
            # Check if column should be numeric
            if col.lower() in ['amount', 'price', 'quantity', 'qty', 'balance', 'credit_limit', 'purchases']:
                try:
                    pd.to_numeric(row[col], errors='raise')
                except (ValueError, TypeError):
                    row_errors.append(f"Invalid numeric value in column '{col}': {row[col]}")
                    is_valid = False
            
            # Check if column should be date
            elif col.lower() in ['date', 'transaction_date', 'txn_time', 'created_at']:
                try:
                    pd.to_datetime(row[col], errors='raise')
                except (ValueError, TypeError):
                    row_errors.append(f"Invalid date value in column '{col}': {row[col]}")
                    is_valid = False
            
            # Check if column should be integer
            elif col.lower() in ['id', 'customer_id', 'record_id', 'row_num']:
                try:
                    int(float(row[col]))
                except (ValueError, TypeError):
                    row_errors.append(f"Invalid integer value in column '{col}': {row[col]}")
                    is_valid = False
        
        # Store row with validation results
        row_data = row.to_dict()
        row_data['_validation_errors'] = row_errors
        row_data['_is_valid'] = is_valid
        row_data['_file_name'] = file.name if 'file' in locals() else 'unknown'
        row_data['_processed_at'] = datetime.now()
        
        if is_valid:
            correct_rows.append(row_data)
        else:
            error_rows.append(row_data)
    
    return correct_rows, error_rows

# --------------------------
# Function: Create Auditing Record
# --------------------------
def create_auditing_record(file, file_size, checksum, processing_status, records_processed, records_successful, records_with_errors, processing_error=None):
    """Create auditing record in the same format as your backend"""
    try:
        import hashlib
        from bson import ObjectId
        
        # Generate GridFS ID (simplified - in real scenario you'd store file in GridFS)
        gridfs_id = ObjectId()
        
        # Create auditing record
        auditing_record = {
            "fileName": file.name,
            "fileType": file.name.split('.')[-1].lower(),
            "mimeType": file.type,
            "sizeBytes": file_size,
            "checksum": checksum,
            "gridfsId": gridfs_id,
            "uploadDateTime": datetime.now(),
            "uploadStatus": "success",
            "processingStatus": processing_status,
            "processingStartedAt": datetime.now(),
            "processingCompletedAt": datetime.now() if processing_status == "completed" else None,
            "processingError": processing_error,
            "recordsProcessed": records_processed,
            "recordsSuccessful": records_successful,
            "recordsWithErrors": records_with_errors,
            "dataType": "Unknown",  # You can enhance this based on file content
            "auditTrail": [
                {
                    "action": "file_uploaded",
                    "timestamp": datetime.now(),
                    "details": f"File {file.name} uploaded via Streamlit",
                    "status": "success",
                    "performedBy": "streamlit_app"
                },
                {
                    "action": "data_validation",
                    "timestamp": datetime.now(),
                    "details": f"Validated {records_processed} records ({records_successful} successful, {records_with_errors} with errors)",
                    "status": "success" if processing_status == "completed" else "failed",
                    "performedBy": "streamlit_app"
                }
            ],
            "createdAt": datetime.now(),
            "updatedAt": datetime.now()
        }
        
        # Check if file with same checksum already exists
        existing_record = auditing_collection.find_one({"checksum": checksum})
        
        if existing_record:
            # Update existing record instead of creating duplicate
            update_data = {
                "$set": {
                    "uploadDateTime": datetime.now(),
                    "processingStatus": processing_status,
                    "processingCompletedAt": datetime.now() if processing_status == "completed" else None,
                    "processingError": processing_error,
                    "recordsProcessed": records_processed,
                    "recordsSuccessful": records_successful,
                    "recordsWithErrors": records_with_errors,
                    "updatedAt": datetime.now()
                },
                "$push": {
                    "auditTrail": {
                        "action": "file_reprocessed",
                        "timestamp": datetime.now(),
                        "details": f"File {file.name} reprocessed - {records_processed} records ({records_successful} successful, {records_with_errors} with errors)",
                        "status": "success" if processing_status == "completed" else "failed",
                        "performedBy": "streamlit_app"
                    }
                }
            }
            
            result = auditing_collection.update_one(
                {"checksum": checksum}, 
                update_data
            )
            st.info(f"📝 Updated existing record for file: {file.name}")
            return existing_record["_id"]
        else:
            # Insert new record
            result = auditing_collection.insert_one(auditing_record)
            return result.inserted_id
        
    except Exception as e:
        st.error(f"Error creating auditing record: {e}")
        return None

# --------------------------
# Function: Store Data in MongoDB
# --------------------------
def store_validation_results(correct_rows, error_rows, file, file_size, checksum):
    """Store validation results in MongoDB collections"""
    try:
        records_processed = len(correct_rows) + len(error_rows)
        records_successful = len(correct_rows)
        records_with_errors = len(error_rows)
        
        # Create auditing record first
        auditing_id = create_auditing_record(
            file, file_size, checksum, 
            "completed" if records_processed > 0 else "failed",
            records_processed, records_successful, records_with_errors
        )
        
        if not auditing_id:
            st.error("Failed to create auditing record")
            return 0, 0, None
        
        # Store correct records
        if correct_rows:
            try:
                # Remove validation metadata before storing
                clean_correct = []
                for row in correct_rows:
                    clean_row = {k: v for k, v in row.items() if not k.startswith('_')}
                    clean_row['auditingId'] = auditing_id  # Link to auditing record
                    clean_correct.append(clean_row)
                
                correct_collection.insert_many(clean_correct)
            except Exception as e:
                st.warning(f"Warning: Could not store correct records: {e}")
        
        # Store error records with validation details
        if error_rows:
            try:
                for row in error_rows:
                    row['auditingId'] = auditing_id  # Link to auditing record
                error_collection.insert_many(error_rows)
            except Exception as e:
                st.warning(f"Warning: Could not store error records: {e}")
        
        return len(correct_rows), len(error_rows), auditing_id
    except Exception as e:
        st.error(f"Error storing data: {e}")
        return 0, 0, None

# --------------------------
# Function: Upload File to Backend
# --------------------------
def upload_file_to_backend(file):
    """Upload file to the Node.js backend which handles MongoDB Atlas storage"""
    try:
        # Check file size before upload
        file_size_mb = len(file.getvalue()) / (1024 * 1024)
        max_size_mb = 1024  # 1GB
        
        if file_size_mb > max_size_mb:
            st.error(f"File too large: {file_size_mb:.2f}MB. Maximum allowed: {max_size_mb}MB (1GB)")
            return None
        
        # Show file size info
        if file_size_mb > 100:
            st.info(f"📁 File size: {file_size_mb:.2f}MB (Large file - processing may take longer)")
        else:
            st.info(f"📁 File size: {file_size_mb:.2f}MB")
        
        # Prepare file for upload with timeout
        files = {'file': (file.name, file.getvalue(), file.type)}
        
        # Upload to backend with longer timeout for large files
        timeout = max(30, int(file_size_mb * 2))  # 2 seconds per MB, minimum 30 seconds
        response = requests.post(f"{BACKEND_URL}/upload", files=files, timeout=timeout)
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 413:
            st.error("❌ File too large for upload. Maximum size: 1GB")
            return None
        else:
            st.error(f"Upload failed: {response.text}")
            return None
    except requests.exceptions.Timeout:
        st.error("⏰ Upload timeout. File may be too large or server is slow.")
        return None
    except Exception as e:
        st.error(f"Error uploading file: {e}")
        return None

# --------------------------
# Function: Get Dashboard Metrics
# --------------------------
def get_dashboard_metrics():
    """Get metrics from the backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/dashboard/metrics")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to get metrics: {response.text}")
            return None
    except Exception as e:
        st.error(f"Error getting metrics: {e}")
        return None

# --------------------------
# Function: Get Files List
# --------------------------
def get_files_list():
    """Get list of uploaded files from backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/files")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to get files: {response.text}")
            return []
    except Exception as e:
        st.error(f"Error getting files: {e}")
        return []

# --------------------------
# Function: Read Files for Preview
# --------------------------
def read_file_for_preview(file):
    """Read file for preview purposes only"""
    try:
        if file.name.endswith('.csv'):
            df = pd.read_csv(file)
        elif file.name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(file)
        elif file.name.endswith('.json'):
            df = pd.read_json(file)
        elif file.name.endswith('.xml'):
            data_dict = xmltodict.parse(file.read())
            df = pd.json_normalize(data_dict)
        else:
            st.warning(f"Unsupported file type: {file.name}")
            return None
        return df
    except Exception as e:
        st.error(f"Error reading {file.name}: {e}")
        return None

# --------------------------
# Enhanced Sidebar
# --------------------------
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem; background: linear-gradient(45deg, #667eea, #764ba2); border-radius: 10px; margin-bottom: 2rem;">
        <h2 style="color: white; margin: 0;">🔗 System Status</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Backend Status
    try:
        response = requests.get(f"{BACKEND_URL}/dashboard/metrics", timeout=5)
        if response.status_code == 200:
            st.markdown('<div class="status-success">✅ Backend Connected</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-error">❌ Backend Error</div>', unsafe_allow_html=True)
    except:
        st.markdown('<div class="status-error">❌ Backend Offline</div>', unsafe_allow_html=True)
        st.info("Please start your Node.js backend server")
    
    st.markdown("---")
    
    # Quick Stats
    st.markdown("### 📊 Quick Stats")
    try:
        total_correct = correct_collection.count_documents({})
        total_errors = error_collection.count_documents({})
        total_auditing = auditing_collection.count_documents({})
        
        st.metric("📁 Files Processed", total_auditing)
        st.metric("✅ Valid Records", f"{total_correct:,}")
        st.metric("❌ Error Records", f"{total_errors:,}")
        
        if total_correct + total_errors > 0:
            success_rate = (total_correct / (total_correct + total_errors)) * 100
            st.metric("🎯 Success Rate", f"{success_rate:.1f}%")
    except:
        st.info("No data available")
    
    st.markdown("---")
    
    # Navigation
    st.markdown("### 🧭 Navigation")
    page = option_menu(
        menu_title=None,
        options=["📁 File Upload", "📊 Dashboard", "📋 Collections", "⚙️ Settings"],
        icons=["upload", "graph-up", "table", "gear"],
        menu_icon="cast",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "#fafafa"},
            "icon": {"color": "#667eea", "font-size": "16px"},
            "nav-link": {
                "font-size": "14px",
                "text-align": "left",
                "margin": "0px",
                "--hover-color": "#eee",
            },
            "nav-link-selected": {"background-color": "#667eea"},
        }
    )

# --------------------------
# Main Content Based on Navigation
# --------------------------

if page == "📁 File Upload":
    # File Upload Section
    st.markdown("""
    <div class="section-card">
        <h2 class="section-title">📁 File Upload & Processing</h2>
        <p class="section-subtitle">Upload any file format and get instant validation with professional visualizations</p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_files = st.file_uploader(
        "Choose files to upload",
        type=['csv', 'xlsx', 'xls', 'json', 'xml', 'pdf'],
        accept_multiple_files=True,
        help="Upload files up to 1GB each. Supported formats: CSV, Excel, JSON, XML, PDF. Files will be processed and stored in MongoDB Atlas."
    )

    # Process Uploaded Files
    if uploaded_files:
        for file in uploaded_files:
            st.subheader(f"📄 Processing: {file.name}")
            
            # Convert file to CSV and show preview
            with st.expander("📋 File Preview & Conversion", expanded=True):
                df, csv_content = convert_to_csv(file)
                if df is not None:
                    st.write(f"**File Info:** {len(df)} rows, {len(df.columns)} columns")
                    st.write("**Columns:**", list(df.columns))
                    
                    # Show special info for PDF files
                    if file.name.lower().endswith('.pdf'):
                        st.info("📄 **PDF File Detected** - Data extracted using multiple methods for best results")
                    
                    st.dataframe(df.head(10))
                    
                    # Show CSV preview
                    st.write("**Converted CSV Preview:**")
                    st.code(csv_content[:500] + "..." if len(csv_content) > 500 else csv_content)
            
            # Process and validate data
            if st.button(f"🔍 Validate & Process {file.name}", key=f"process_{file.name}"):
                if df is not None:
                    with st.spinner("Validating data..."):
                        # Calculate file checksum and size
                        import hashlib
                        file_content = file.getvalue()
                        file_size = len(file_content)
                        checksum = hashlib.sha256(file_content).hexdigest()
                        
                        # Validate data
                        correct_rows, error_rows = validate_data(df)
                        
                        # Store results with auditing record
                        try:
                            result = store_validation_results(
                                correct_rows, error_rows, file, file_size, checksum
                            )
                            if len(result) == 3:
                                correct_count, error_count, auditing_id = result
                            else:
                                st.error("Unexpected return value from store_validation_results")
                                correct_count, error_count, auditing_id = 0, 0, None
                        except Exception as e:
                            st.error(f"Error in store_validation_results: {e}")
                            correct_count, error_count, auditing_id = 0, 0, None
                        
                        # Display results
                        st.success(f"✅ Processing completed!")
                        
                        # Show metrics
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Total Rows", len(df))
                        with col2:
                            st.metric("Correct Rows", correct_count, delta=f"{correct_count/len(df)*100:.1f}%")
                        with col3:
                            st.metric("Error Rows", error_count, delta=f"{error_count/len(df)*100:.1f}%")
                        with col4:
                            success_rate = (correct_count / len(df)) * 100 if len(df) > 0 else 0
                            st.metric("Success Rate", f"{success_rate:.1f}%")
                        
                        # Show auditing record info
                        if auditing_id:
                            st.info(f"📋 Auditing Record ID: {str(auditing_id)}")
                        
                        # Show error details if any
                        if error_rows:
                            st.subheader("❌ Error Details")
                            error_df = pd.DataFrame(error_rows)
                            
                            # Show error summary
                            error_summary = []
                            for row in error_rows:
                                for error in row.get('_validation_errors', []):
                                    error_summary.append({
                                        'Row': row.get('_row_number', 'Unknown'),
                                        'Error': error,
                                        'File': file.name
                                    })
                            
                            if error_summary:
                                error_summary_df = pd.DataFrame(error_summary)
                                st.dataframe(error_summary_df)
                        
                        # Show sample correct data
                        if correct_rows:
                            st.subheader("✅ Sample Correct Data")
                            correct_df = pd.DataFrame(correct_rows[:5])  # Show first 5 correct rows
                            # Remove validation metadata columns
                            display_cols = [col for col in correct_df.columns if not col.startswith('_')]
                            st.dataframe(correct_df[display_cols])
                else:
                    st.error("Failed to convert file to CSV format")

elif page == "📊 Dashboard":
    # Enhanced Dashboard Section
    st.markdown("""
    <div class="section-card">
        <h2 class="section-title">📊 Data Validation Dashboard</h2>
        <p class="section-subtitle">Real-time insights and professional visualizations of your data processing pipeline</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🔄 Refresh Metrics", type="primary"):
        st.rerun()
    
    # Get metrics from validation collections
    try:
        total_correct = correct_collection.count_documents({})
        total_errors = error_collection.count_documents({})
        total_records = total_correct + total_errors
        total_auditing = auditing_collection.count_documents({})
        
        # Enhanced metrics display
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            create_metric_card("📁 Files Processed", f"{total_auditing:,}")
        with col2:
            create_metric_card("✅ Valid Records", f"{total_correct:,}", 
                             delta=f"{total_correct/total_records*100:.1f}%" if total_records > 0 else "0%",
                             delta_color="normal")
        with col3:
            create_metric_card("❌ Error Records", f"{total_errors:,}", 
                             delta=f"{total_errors/total_records*100:.1f}%" if total_records > 0 else "0%",
                             delta_color="inverse")
        with col4:
            success_rate = (total_correct / total_records * 100) if total_records > 0 else 0
            create_metric_card("🎯 Success Rate", f"{success_rate:.1f}%")
        
        # Enhanced visualizations
        if total_records > 0:
            col1, col2 = st.columns(2)
            
            with col1:
                # Enhanced pie chart
                pie_data = {
                    'labels': ['Correct Records', 'Error Records'],
                    'values': [total_correct, total_errors]
                }
                fig_pie = create_pie_chart(pie_data, "Data Quality Distribution")
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # Gauge chart for success rate
                fig_gauge = create_gauge_chart(success_rate, 100, "Success Rate", '#28a745' if success_rate > 80 else '#ffc107' if success_rate > 60 else '#dc3545')
                st.plotly_chart(fig_gauge, use_container_width=True)
            
            # Bar chart for data quality
            st.markdown("### 📈 Data Quality Trends")
            quality_df = pd.DataFrame({
                'Category': ['Correct Records', 'Error Records'],
                'Count': [total_correct, total_errors],
                'Percentage': [total_correct/total_records*100, total_errors/total_records*100]
            })
            fig_bar = create_bar_chart(quality_df, "Data Quality Overview", 'Category', 'Count')
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # Error analysis
        if total_errors > 0:
            st.markdown("### 🔍 Error Analysis")
            recent_errors = list(error_collection.find({}, {'_validation_errors': 1}).limit(50))
            error_types = {}
            for error_doc in recent_errors:
                for error in error_doc.get('_validation_errors', []):
                    error_types[error] = error_types.get(error, 0) + 1
            
            if error_types:
                error_df = pd.DataFrame(list(error_types.items()), columns=['Error Type', 'Count'])
                error_df = error_df.sort_values('Count', ascending=False)
                
                col1, col2 = st.columns([2, 1])
                with col1:
                    fig_errors = create_bar_chart(error_df, "Error Types Distribution", 'Error Type', 'Count')
                    st.plotly_chart(fig_errors, use_container_width=True)
                with col2:
                    st.dataframe(error_df, use_container_width=True)
        
        # Processing timeline
        if total_auditing > 0:
            st.markdown("### 📅 Processing Timeline")
            auditing_records = list(auditing_collection.find({}, {'uploadDateTime': 1, 'recordsProcessed': 1}).sort("uploadDateTime", 1))
            if auditing_records:
                timeline_data = {
                    'dates': [record['uploadDateTime'].strftime('%Y-%m-%d %H:%M') for record in auditing_records],
                    'values': [record.get('recordsProcessed', 0) for record in auditing_records]
                }
                fig_timeline = create_timeline_chart(timeline_data, "Processing Activity Over Time")
                st.plotly_chart(fig_timeline, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error getting metrics: {e}")
        st.info("Make sure MongoDB connection is working")

elif page == "📋 Collections":
    # Enhanced Collections Section
    st.markdown("""
    <div class="section-card">
        <h2 class="section-title">📋 Data Collections</h2>
        <p class="section-subtitle">Explore and manage your data collections with professional views and export options</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📋 Auditing Records", "✅ Correct Records", "❌ Error Records", "📊 Collection Stats"])

    with tab1:
        st.subheader("Auditing Records")
        try:
            auditing_count = auditing_collection.count_documents({})
            if auditing_count > 0:
                st.write(f"**Total Auditing Records:** {auditing_count:,}")
                
                # Show auditing records
                auditing_records = list(auditing_collection.find({}).sort("uploadDateTime", -1).limit(20))
                if auditing_records:
                    # Convert ObjectId to string for display
                    for record in auditing_records:
                        record['_id'] = str(record['_id'])
                        record['gridfsId'] = str(record['gridfsId'])
                        if 'auditTrail' in record:
                            record['auditTrail'] = f"{len(record['auditTrail'])} entries"
                    
                    auditing_df = pd.DataFrame(auditing_records)
                    st.dataframe(auditing_df, use_container_width=True)
                    
                    if st.button("📥 Download All Auditing Records"):
                        all_auditing = list(auditing_collection.find({}))
                        for record in all_auditing:
                            record['_id'] = str(record['_id'])
                            record['gridfsId'] = str(record['gridfsId'])
                        all_auditing_df = pd.DataFrame(all_auditing)
                        csv = all_auditing_df.to_csv(index=False)
                        st.download_button(
                            label="Download CSV",
                            data=csv,
                            file_name="auditing_records.csv",
                            mime="text/csv"
                        )
            else:
                st.info("No auditing records found. Upload and process some files first.")
        except Exception as e:
            st.error(f"Error accessing auditing records: {e}")

    with tab2:
        st.subheader("Correct Records")
        try:
            correct_count = correct_collection.count_documents({})
            if correct_count > 0:
                st.write(f"**Total Correct Records:** {correct_count:,}")
                
                # Search functionality
                st.markdown("### 🔍 Search & Filter")
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    search_term = st.text_input("Search in records:", placeholder="Enter search term...", key="correct_search")
                
                with col2:
                    limit_records = st.selectbox("Records to show:", [10, 25, 50, 100, "All"], index=0, key="correct_limit")
                
                with col3:
                    sort_order = st.selectbox("Sort by:", ["Newest First", "Oldest First"], key="correct_sort")
                
                # Advanced search options
                with st.expander("🔧 Advanced Search Options", expanded=False):
                    col_a, col_b = st.columns(2)
                    with col_a:
                        search_field = st.selectbox("Search in specific field:", 
                                                  ["All Fields", "Customer_ID", "Name", "Email", "Phone", "Address", "City", "State", "Country"], 
                                                  key="correct_field")
                    with col_b:
                        exact_match = st.checkbox("Exact match only", key="correct_exact")
                
                # Build query based on search
                query = {}
                if search_term:
                    if search_field == "All Fields":
                        # Search in all string fields
                        if exact_match:
                            query = {
                                "$or": [
                                    {field: search_term} 
                                    for field in ["Customer_ID", "Name", "Email", "Phone", "Address", "City", "State", "Country"]
                                ]
                            }
                        else:
                            query = {
                                "$or": [
                                    {field: {"$regex": search_term, "$options": "i"}} 
                                    for field in ["Customer_ID", "Name", "Email", "Phone", "Address", "City", "State", "Country"]
                                ]
                            }
                    else:
                        # Search in specific field
                        if exact_match:
                            query = {search_field: search_term}
                        else:
                            query = {search_field: {"$regex": search_term, "$options": "i"}}
                
                # Get records with search and limit
                if limit_records == "All":
                    limit_val = 0
                else:
                    limit_val = limit_records
                
                sort_direction = -1 if sort_order == "Newest First" else 1
                
                if limit_val > 0:
                    correct_records = list(correct_collection.find(query).sort("_id", sort_direction).limit(limit_val))
                else:
                    correct_records = list(correct_collection.find(query).sort("_id", sort_direction))
                
                if correct_records:
                    # Convert ObjectId to string for display
                    for record in correct_records:
                        if 'auditingId' in record:
                            record['auditingId'] = str(record['auditingId'])
                    
                    correct_df = pd.DataFrame(correct_records)
                    
                    # Show search results info
                    if search_term:
                        st.info(f"🔍 Found {len(correct_records)} records matching '{search_term}'")
                    
                    st.dataframe(correct_df, use_container_width=True)
                    
                    if st.button("📥 Download All Correct Records"):
                        all_correct = list(correct_collection.find({}))
                        for record in all_correct:
                            if 'auditingId' in record:
                                record['auditingId'] = str(record['auditingId'])
                        all_correct_df = pd.DataFrame(all_correct)
                        csv = all_correct_df.to_csv(index=False)
                        st.download_button(
                            label="Download CSV",
                            data=csv,
                            file_name="correct_records.csv",
                            mime="text/csv"
                        )
            else:
                st.info("No correct records found. Upload and process some files first.")
        except Exception as e:
            st.error(f"Error accessing correct records: {e}")

    with tab3:
        st.subheader("Error Records")
        try:
            error_count = error_collection.count_documents({})
            if error_count > 0:
                st.write(f"**Total Error Records:** {error_count:,}")
                
                # Search functionality
                st.markdown("### 🔍 Search & Filter")
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    search_term = st.text_input("Search in error records:", placeholder="Enter search term...", key="error_search")
                
                with col2:
                    limit_records = st.selectbox("Records to show:", [10, 25, 50, 100, "All"], index=0, key="error_limit")
                
                with col3:
                    sort_order = st.selectbox("Sort by:", ["Newest First", "Oldest First"], key="error_sort")
                
                # Advanced search options for error records
                with st.expander("🔧 Advanced Search Options", expanded=False):
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        search_field = st.selectbox("Search in specific field:", 
                                                  ["All Fields", "Customer_ID", "Name", "Email", "Phone", "Address", "City", "State", "Country", "Error Details"], 
                                                  key="error_field")
                    with col_b:
                        exact_match = st.checkbox("Exact match only", key="error_exact")
                    with col_c:
                        error_type = st.selectbox("Filter by error type:", 
                                                ["All Errors", "Missing Customer ID", "Invalid Amount", "Invalid Email", "Invalid Phone", "Missing Address"], 
                                                key="error_type")
                
                # Build query based on search
                query = {}
                if search_term:
                    if search_field == "All Fields":
                        # Search in all string fields including error details
                        if exact_match:
                            query = {
                                "$or": [
                                    {field: search_term} 
                                    for field in ["Customer_ID", "Name", "Email", "Phone", "Address", "City", "State", "Country"]
                                ] + [
                                    {"_validation_errors": search_term}
                                ]
                            }
                        else:
                            query = {
                                "$or": [
                                    {field: {"$regex": search_term, "$options": "i"}} 
                                    for field in ["Customer_ID", "Name", "Email", "Phone", "Address", "City", "State", "Country"]
                                ] + [
                                    {"_validation_errors": {"$regex": search_term, "$options": "i"}}
                                ]
                            }
                    elif search_field == "Error Details":
                        # Search only in error details
                        if exact_match:
                            query = {"_validation_errors": search_term}
                        else:
                            query = {"_validation_errors": {"$regex": search_term, "$options": "i"}}
                    else:
                        # Search in specific field
                        if exact_match:
                            query = {search_field: search_term}
                        else:
                            query = {search_field: {"$regex": search_term, "$options": "i"}}
                
                # Add error type filter
                if error_type != "All Errors":
                    error_type_query = {}
                    if error_type == "Missing Customer ID":
                        error_type_query = {"_validation_errors": {"$regex": "Missing customer ID", "$options": "i"}}
                    elif error_type == "Invalid Amount":
                        error_type_query = {"_validation_errors": {"$regex": "Invalid amount", "$options": "i"}}
                    elif error_type == "Invalid Email":
                        error_type_query = {"_validation_errors": {"$regex": "Invalid email", "$options": "i"}}
                    elif error_type == "Invalid Phone":
                        error_type_query = {"_validation_errors": {"$regex": "Invalid phone", "$options": "i"}}
                    elif error_type == "Missing Address":
                        error_type_query = {"_validation_errors": {"$regex": "Missing address", "$options": "i"}}
                    
                    if query:
                        query = {"$and": [query, error_type_query]}
                    else:
                        query = error_type_query
                
                # Get records with search and limit
                if limit_records == "All":
                    limit_val = 0
                else:
                    limit_val = limit_records
                
                sort_direction = -1 if sort_order == "Newest First" else 1
                
                if limit_val > 0:
                    error_records = list(error_collection.find(query).sort("_id", sort_direction).limit(limit_val))
                else:
                    error_records = list(error_collection.find(query).sort("_id", sort_direction))
                
                if error_records:
                    # Convert ObjectId to string for display
                    for record in error_records:
                        if 'auditingId' in record:
                            record['auditingId'] = str(record['auditingId'])
                    
                    error_df = pd.DataFrame(error_records)
                    
                    # Show search results info
                    if search_term:
                        st.info(f"🔍 Found {len(error_records)} error records matching '{search_term}'")
                    
                    st.dataframe(error_df, use_container_width=True)
                    
                    if st.button("📥 Download All Error Records"):
                        all_errors = list(error_collection.find({}))
                        all_errors_df = pd.DataFrame(all_errors)
                        csv = all_errors_df.to_csv(index=False)
                        st.download_button(
                            label="Download CSV",
                            data=csv,
                            file_name="error_records.csv",
                            mime="text/csv"
                        )
            else:
                st.info("No error records found. All processed data is valid!")
        except Exception as e:
            st.error(f"Error accessing error records: {e}")

    with tab4:
        st.subheader("Collection Statistics")
        try:
            # Collection stats
            correct_count = correct_collection.count_documents({})
            error_count = error_collection.count_documents({})
            total_count = correct_count + error_count
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Correct Collection", f"{correct_count:,} records")
            with col2:
                st.metric("Error Collection", f"{error_count:,} records")
            with col3:
                st.metric("Total Records", f"{total_count:,} records")
            
            # Data quality metrics
            if total_count > 0:
                st.subheader("📊 Data Quality Metrics")
                quality_metrics = {
                    'Metric': ['Success Rate', 'Error Rate', 'Data Completeness'],
                    'Value': [
                        f"{(correct_count/total_count)*100:.2f}%",
                        f"{(error_count/total_count)*100:.2f}%",
                        f"{(correct_count/total_count)*100:.2f}%" if total_count > 0 else "0%"
                    ]
                }
                metrics_df = pd.DataFrame(quality_metrics)
                st.dataframe(metrics_df, use_container_width=True)
            
            # Clear collections button
            st.subheader("🗑️ Collection Management")
            if st.button("Clear All Collections", type="secondary"):
                if st.checkbox("I understand this will delete all data"):
                    correct_collection.delete_many({})
                    error_collection.delete_many({})
                    st.success("All collections cleared!")
                    st.rerun()
            
        except Exception as e:
            st.error(f"Error getting collection stats: {e}")

elif page == "⚙️ Settings":
    # Settings Section
    st.markdown("""
    <div style="background: white; padding: 2rem; border-radius: 15px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); margin-bottom: 2rem;">
        <h2 style="color: #2c3e50; margin-bottom: 1rem;">⚙️ System Settings</h2>
        <p style="color: #7f8c8d; margin-bottom: 0;">Configure your data processing pipeline and system preferences</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔗 Connection Settings")
        st.info(f"**MongoDB URI:** {MONGO_URI[:50]}...")
        st.info(f"**Backend URL:** {BACKEND_URL}")
        
        st.markdown("### 📊 Validation Rules")
        st.checkbox("Check for null values", value=True, disabled=True)
        st.checkbox("Check for duplicates", value=True, disabled=True)
        st.checkbox("Validate data types", value=True, disabled=True)
        st.checkbox("Check required fields", value=True, disabled=True)
    
    with col2:
        st.markdown("### 🎨 Display Settings")
        theme = st.selectbox("Theme", ["Light", "Dark", "Auto"], index=0)
        chart_style = st.selectbox("Chart Style", ["Plotly", "Matplotlib", "Seaborn"], index=0)
        refresh_interval = st.slider("Auto-refresh interval (seconds)", 10, 300, 60)
        
        st.markdown("### 🗑️ Data Management")
        if st.button("Clear All Collections", type="secondary"):
            if st.checkbox("I understand this will delete all data"):
                correct_collection.delete_many({})
                error_collection.delete_many({})
                auditing_collection.delete_many({})
                st.success("All collections cleared!")
                st.rerun()
        
        st.markdown("### 📈 Export Settings")
        export_format = st.selectbox("Default export format", ["CSV", "JSON", "Excel"], index=0)
        include_metadata = st.checkbox("Include metadata in exports", value=True)

# --------------------------
# Footer
# --------------------------
# st.markdown("---")
# st.markdown("**🔗 System Information:**")
# st.code(f"""
# 📊 Data Validation System
# ├── File Conversion: Any format → CSV
# ├── Data Validation: Nulls, Duplicates, Data Types
# ├── Storage: MongoDB Atlas Collections
# │   ├── test.auditings (file metadata & processing status)
# │   ├── test.correct_records (valid data)
# │   └── test.error_records (invalid data with errors)
# └── Features: Real-time validation, Error tracking, Data export

# 🔗 MongoDB Collections:
# ├── test.auditings (matches your existing backend format)
# ├── test.correct_records (validated data)
# └── test.error_records (data with validation errors)
# """)
