import streamlit as st
import os

def load_css():
    """Load custom CSS file"""
    css_path = os.path.join(os.path.dirname(__file__), 'static', 'styles.css')
    with open(css_path, 'r') as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

def load_js():
    """Load custom JavaScript file"""
    js_path = os.path.join(os.path.dirname(__file__), 'static', 'main.js')
    with open(js_path, 'r') as f:
        st.markdown(f'<script>{f.read()}</script>', unsafe_allow_html=True)

def load_template(template_name):
    """Load HTML template"""
    template_path = os.path.join(os.path.dirname(__file__), 'templates', template_name)
    with open(template_path, 'r') as f:
        return f.read()

def init_ui():
    """Initialize the UI components"""
    # Load CSS and JavaScript
    load_css()
    
    # Load base template
    base_template = load_template('base.html')
    st.markdown(base_template, unsafe_allow_html=True)
    
    # Load JavaScript
    load_js()

def render_navigation():
    """Render navigation buttons"""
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
    
    st.markdown("</div>", unsafe_allow_html=True)

def render_menu_button():
    """Render menu toggle button"""
    if st.button("☰", key='menu_toggle', help='Toggle navigation'):
        st.session_state.menu_open = not st.session_state.menu_open

def start_main_content():
    """Start main content section"""
    st.markdown(f"""<div class="main-content{' shifted' if st.session_state.menu_open else ''}">""", unsafe_allow_html=True)

def end_main_content():
    """End main content section"""
    st.markdown("</div>", unsafe_allow_html=True)