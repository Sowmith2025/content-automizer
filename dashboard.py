import streamlit as st
import json
import sys
import io
import os
from contextlib import redirect_stdout
# We need to act as if we are in the root directory for imports to work
sys.path.append(os.getcwd())

from memory.shared_memory import SharedMemory
from agents.trend_scout import TrendScout
from agents.content_writer import ContentWriter
from dotenv import load_dotenv

# Page Config
st.set_page_config(
    page_title="GenEZ | Autonomous Marketing Agent",
    page_icon="⚡",
    layout="wide"
)

# Initialize Session State
if "step" not in st.session_state:
    st.session_state.step = 1
if "memory" not in st.session_state:
    st.session_state.memory = SharedMemory()
if "logs" not in st.session_state:
    st.session_state.logs = []

# Load Env
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    # Fallback to Streamlit Secrets (for Cloud Deployment)
    if "GOOGLE_API_KEY" in st.secrets:
        api_key = st.secrets["GOOGLE_API_KEY"]
        os.environ["GOOGLE_API_KEY"] = api_key # Update env for other modules

if not api_key:
    st.error("🚨 GOOGLE_API_KEY not found. Please set it in .env or Streamlit Secrets.")

# Custom CSS - GenEZ Theme
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap');

    /* Global Variables */
    :root {
        --primary: #fe5f0b;
        --primary-dark: #d94e07;
        --background-dark: #000000;
        --surface-dark: #121212;
        --surface-highlight: #1e1e1e;
        --text-white: #ffffff;
        --text-gray: #9ca3af;
    }

    /* Main Container Override */
    .stApp {
        background-color: var(--background-dark);
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: var(--text-white);
    }
    
    /* Sidebar Override */
    [data-testid="stSidebar"] {
        background-color: var(--surface-dark);
        border-right: 1px solid #333;
    }

    /* Input Fields */
    .stTextInput input, .stTextArea textarea {
        background-color: var(--surface-highlight) !important;
        color: white !important;
        border: 1px solid #333 !important;
        border-radius: 12px !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 1px var(--primary) !important;
    }
    
    /* Buttons */
    .stButton>button {
        width: 100%;
        border-radius: 9999px !important; /* Full pill shape */
        height: 3.5em;
        background-color: var(--primary) !important;
        color: white !important;
        font-weight: 700 !important;
        border: none !important;
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: var(--primary-dark) !important;
        transform: translateY(-2px);
    }
    
    /* Headings */
    h1, h2, h3 {
        color: white !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 800 !important;
    }
    
    /* Custom Classes for HTML Injection */
    .card {
        background-color: var(--surface-dark);
        border: 1px solid #333;
        border-radius: 24px;
        padding: 24px;
        margin-bottom: 24px;
    }
    .pill {
        background-color: rgba(255, 255, 255, 0.05);
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: 600;
        color: var(--primary);
        display: inline-flex;
        align-items: center;
        gap: 4px;
    }
    .divider {
        height: 1px;
        background-color: #333;
        margin: 16px 0;
    }
</style>
""", unsafe_allow_html=True)

# title removed, replaced by custom header
st.markdown("""
<div style="
    display: flex; 
    justify-content: space-between; 
    align-items: center; 
    padding: 16px 24px; 
    background-color: rgba(18, 18, 18, 0.8); 
    border-bottom: 1px solid rgba(255,255,255,0.1);
    margin-bottom: 32px;
    border-radius: 16px;
">
    <div style="display: flex; align-items: center; gap: 12px;">
        <div style="
            width: 40px; 
            height: 40px; 
            border-radius: 50%; 
            background-color: rgba(254, 95, 11, 0.2); 
            display: flex; 
            align-items: center; 
            justify-content: center;
            color: #fe5f0b;
        ">
            <span class="material-symbols-outlined">smart_toy</span>
        </div>
        <h2 style="margin: 0; font-size: 20px; font-weight: 700;">GenEZ Agent</h2>
    </div>
    <div style="display: flex; align-items: center; gap: 16px;">
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 8px; height: 8px; border-radius: 50%; background-color: #317653;"></span>
            <span style="font-size: 14px; color: #9ca3af; font-weight: 500;">Agent Active</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Main Layout
# Header is already rendered above

# Step 1: Input / Landing Page
if st.session_state.step == 1:
    st.markdown("""
    <div style="text-align: center; margin-bottom: 48px;">
        <h1 style="font-size: 48px; font-weight: 800; margin-bottom: 16px;">
            <span style="background: linear-gradient(to right, #fe5f0b, #f7ab54, #fa97c2); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                Let's make it viral.
            </span>
        </h1>
        <p style="color: #9ca3af; font-size: 18px; max-width: 600px; margin: 0 auto;">
            Enter your product details below, and we'll research trends & generate chaotic content instantly.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("campaign_config"):
        c1, c2 = st.columns([1, 1], gap="large")
        
        with c1:
            st.markdown('<p style="color: #a3bdf1; font-size: 12px; font-weight: 700; text-transform: uppercase;">The Basics</p>', unsafe_allow_html=True)
            query = st.text_input("What are we selling?", "Sustainable Coffee", key="query", placeholder="e.g. Smart Toaster Pro")
            audience = st.text_input("Who is it for?", "Gen Z College Students", key="audience", placeholder="e.g. Gamers")
            content_type = st.radio("The Goal (Content Type)", ["Social Media (Video)", "Email Campaign"], key="content_type")
        
        with c2:
            st.markdown('<p style="color: #a3bdf1; font-size: 12px; font-weight: 700; text-transform: uppercase;">The Details</p>', unsafe_allow_html=True)
            description = st.text_area("Product Description", "Eco-friendly coffee beans sourced directly from farmers.", key="description", height=150)
            uvp = st.text_area("Unique Value Proposition (UVP)", "100% Compostable packaging and carbon neutral shipping.", key="uvp", height=100)

        st.markdown('<div style="height: 24px;"></div>', unsafe_allow_html=True)
        
        # Centered Submit Button
        b1, b2, b3 = st.columns([1, 2, 1])
        with b2:
            submitted = st.form_submit_button("🚀 Launch Campaign")
            
        if submitted:
            st.session_state.step = 2
            st.session_state.logs = [] # Clear logs
            st.rerun()

# Logic to run research (triggered after move to step 2)
if st.session_state.step == 2 and not st.session_state.memory.get("trend_report"):
     # Run Trend Scout
    with st.spinner("Scouting the web for trends..."):
        try:
            # Capture logs
            captured_output = io.StringIO()
            st.session_state.memory.set("search_query", st.session_state.query)
            st.session_state.memory.set("product_description", st.session_state.description)
            st.session_state.memory.set("uvp", st.session_state.uvp)
            st.session_state.memory.set("target_audience", st.session_state.audience)
            st.session_state.memory.set("content_type", st.session_state.content_type)
            
            scout = TrendScout(st.session_state.memory)
            
            # Redirect stdout to capture logs
            with redirect_stdout(captured_output):
                scout.run()
            
            st.session_state.logs.append(captured_output.getvalue())
            
            if st.session_state.memory.get("trend_report"):
                # Success, stay on step 2
                pass 
            else:
                st.error("Research Failed. Check logs.")
                st.session_state.step = 1 # Go back
                
        except Exception as e:
            st.error(f"Error: {e}") 
            
# Step 2: Research Review
if st.session_state.step >= 2:
    if st.button("← Back to Inputs"):
        st.session_state.step = 1
        st.rerun()
        
    col1, col2 = st.columns([1, 1], gap="large")
    
    with col1:
        st.subheader("📊 Trend Intelligence")
        
        report = st.session_state.memory.get("trend_report")
        if report:
            with st.expander("Raw Log Output", expanded=False):
                st.code("".join(st.session_state.logs))
                
            # Editable Report
            st.info("review & Edit the Trend Context before generating content.")
            
            meme_name = st.text_input("Meme / Vibe", report.get("meme_name", ""), key="meme_name")
            audio_trend = st.text_input("Audio Trend", report.get("audio_trend", ""), key="audio_trend")
            aesthetic = st.text_input("Visual Aesthetic", report.get("visual_aesthetic", ""), key="aesthetic")
            context = st.text_area("Context Summary", report.get("context_summary", ""), key="context")
            
            # Update Memory with User Edits
            if st.button("✅ Approve & Generate Content (Step 2)"):
                # Save edits back to memory
                updated_report = report.copy()
                updated_report["meme_name"] = meme_name
                updated_report["audio_trend"] = audio_trend
                updated_report["visual_aesthetic"] = aesthetic
                updated_report["context_summary"] = context
                st.session_state.memory.set("trend_report", updated_report)
                
                # Run Content Writer
                st.session_state.step = 3
                with st.spinner("Drafting viral content..."):
                    writer = ContentWriter(st.session_state.memory)
                    writer.run()
                st.rerun()

# Step 3: Final Output
if st.session_state.step >= 3:
    with col2:
        st.subheader("✨ Generated Assets")
        result = st.session_state.memory.get("final_output")
        
        if result:
            content_type = st.session_state.memory.get("content_type")
            
            st.markdown('<h2 style="margin-bottom: 24px;">Content Output</h2>', unsafe_allow_html=True)

            if content_type == "Email Campaign":
                # Email Card
                subject = result.get('subject_line', 'N/A')
                preheader = result.get('preheader', 'N/A')
                body = result.get('email_body', 'N/A').replace("\n", "<br>")
                cta = result.get('cta_button', 'N/A')
                
                html_card = f"""
                <div class="card">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 16px;">
                        <div style="display: flex; align-items: center; gap: 12px;">
                            <div style="width: 40px; height: 40px; border-radius: 50%; background-color: #317653; display: flex; align-items: center; justify-content: center; color: white;">
                                <span class="material-symbols-outlined">mail</span>
                            </div>
                            <div>
                                <h3 style="margin: 0; font-size: 18px; color: white;">Email Campaign</h3>
                                <p style="margin: 0; font-size: 12px; color: #a3bdf1;">Focus: Conversion</p>
                            </div>
                        </div>
                        <div class="pill">
                            <span class="material-symbols-outlined" style="font-size: 14px;">send</span> Ready to Send
                        </div>
                    </div>
                    <div style="background-color: #000; border: 1px solid #333; border-radius: 16px; overflow: hidden;">
                        <div style="padding: 12px 16px; border-bottom: 1px solid #333; background-color: var(--surface-highlight);">
                             <div style="font-size: 14px; color: white; margin-bottom: 4px;"><strong>Subject:</strong> {subject}</div>
                             <div style="font-size: 13px; color: #9ca3af;">{preheader}</div>
                        </div>
                        <div style="padding: 24px; color: #d1d5db; font-size: 15px; line-height: 1.6;">
                            {body}
                            <div style="margin-top: 24px;">
                                <button style="background-color: var(--primary); color: white; border: none; padding: 10px 24px; border-radius: 8px; font-weight: 700;">
                                    {cta}
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
                """
                st.markdown(html_card, unsafe_allow_html=True)
                
            else:
                # TikTok Card
                script = result.get("tiktok_script", {})
                hook = script.get('hook', 'N/A')
                caption = script.get('caption', 'N/A')
                ig_caption = result.get("instagram_caption", "N/A")
                
                # Build Timeline HTML
                timeline_html = ""
                timeline_data = script.get('timeline', [])
                
                if timeline_data:
                    for i, scene in enumerate(timeline_data):
                        timestamp = scene.get('timestamp', f"0:0{i}")
                        visual = scene.get('visual', 'N/A').replace("\n", "<br>")
                        audio = scene.get('audio', 'N/A').replace("\n", "<br>")
                        
                        timeline_html += f"""
<div style="display: flex; gap: 16px; align-items: flex-start; margin-bottom: 24px;">
<div style="flex-shrink: 0; width: 60px; text-align: right;">
<span style="background-color: rgba(255,255,255,0.1); color: #9ca3af; padding: 4px 8px; border-radius: 6px; font-size: 12px; font-weight: 600;">{timestamp}</span>
</div>
<div style="flex-grow: 1; background-color: #000; border: 1px solid #333; border-radius: 12px; padding: 16px; transition: border-color 0.2s;">
<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px;">
<div>
<p style="font-size: 10px; text-transform: uppercase; letter-spacing: 1px; color: #a3bdf1; margin-bottom: 4px; font-weight: 700;">Visual</p>
<p style="font-size: 14px; color: white;">{visual}</p>
</div>
<div>
<p style="font-size: 10px; text-transform: uppercase; letter-spacing: 1px; color: #a3bdf1; margin-bottom: 4px; font-weight: 700;">Audio</p>
<p style="font-size: 14px; color: white;">{audio}</p>
</div>
</div>
</div>
</div>
"""
                else:
                    # Fallback for old data format
                    body_text = script.get('body', 'N/A').replace("\n", "<br>")
                    timeline_html = f'<p style="color: #d1d5db; padding: 16px;">{body_text}</p>'

                
                html_card = f"""
<div class="card">
<div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 16px;">
<div style="display: flex; align-items: center; gap: 12px;">
<div style="width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(to top right, #fe5f0b, #f7ab54); display: flex; align-items: center; justify-content: center; color: white;">
<span class="material-symbols-outlined">music_note</span>
</div>
<div>
<h3 style="margin: 0; font-size: 18px; color: white;">TikTok Script</h3>
<p style="margin: 0; font-size: 12px; color: #a3bdf1;">Viral Potential: High</p>
</div>
</div>
<div class="pill">
<span class="material-symbols-outlined" style="font-size: 14px;">bolt</span> High Energy
</div>
</div>
<div style="background-color: var(--surface-highlight); border: 1px solid #333; border-radius: 16px; padding: 20px; margin-bottom: 24px;">
<p style="font-size: 10px; text-transform: uppercase; letter-spacing: 1px; color: #a3bdf1; margin-bottom: 8px; font-weight: 700;">The Hook (0-3s)</p>
<p style="font-size: 18px; font-weight: 800; color: white; margin: 0;">"{hook}"</p>
</div>
<div style="margin-bottom: 24px;">
{timeline_html}
</div>
<div style="background-color: #000; border: 1px solid #333; border-radius: 16px; padding: 16px;">
<p style="font-size: 10px; text-transform: uppercase; letter-spacing: 1px; color: #fa97c2; margin-bottom: 4px; font-weight: 700;">Instagram Caption</p>
<p style="font-size: 14px; color: #d1d5db;">{ig_caption}</p>
</div>
</div>
"""
                st.markdown(html_card, unsafe_allow_html=True)
            
            st.divider()
            
            if st.button("🔄 Remix / Regenerate"):
                 # Simple remix logic: just re-run the writer
                 with st.spinner("Remixing..."):
                    writer = ContentWriter(st.session_state.memory)
                    writer.run()
                 st.rerun()
