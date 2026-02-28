import streamlit as st
import asyncio
import os
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part

load_dotenv()

# ─────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────
st.set_page_config(
    page_title="IT Service Desk",
    page_icon="🖥️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────
# Custom CSS - Green IT Theme
# ─────────────────────────────────────────
def load_css(dark_mode):
    if dark_mode:
        bg_main = "#1a1a1a"
        bg_secondary = "#2d2d2d"
        bg_card = "#333333"
        text_primary = "#00ff88"
        text_secondary = "#cccccc"
        border_color = "#00cc66"
        user_bubble = "#004d26"
        bot_bubble = "#1a3a2a"
        input_bg = "#2d2d2d"
    else:
        bg_main = "#f0fff4"
        bg_secondary = "#ffffff"
        bg_card = "#ffffff"
        text_primary = "#1a5c38"
        text_secondary = "#333333"
        border_color = "#00cc66"
        user_bubble = "#d4edda"
        bot_bubble = "#f8fff8"
        input_bg = "#ffffff"

    st.markdown(f"""
    <style>
        /* Main Background */
        .stApp {{
            background-color: {bg_main};
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: {bg_secondary};
            border-right: 2px solid {border_color};
        }}

        /* Header */
        .main-header {{
            background: linear-gradient(135deg, #1a5c38, #00cc66);
            padding: 20px 30px;
            border-radius: 12px;
            margin-bottom: 20px;
            color: white;
            text-align: center;
            box-shadow: 0 4px 15px rgba(0,204,102,0.3);
        }}

        .main-header h1 {{
            margin: 0;
            font-size: 28px;
            font-weight: 700;
            letter-spacing: 1px;
        }}

        .main-header p {{
            margin: 5px 0 0 0;
            font-size: 14px;
            opacity: 0.9;
        }}
        /* Chat Container */
        .chat-container {{
            background-color: {bg_secondary};
            border: 1px solid {border_color};
            border-radius: 12px;
            padding: 20px;
            height: 520px;
            overflow-y: auto;
            margin-bottom: 0px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            scroll-behavior: smooth;
        }}
                /* Fixed Input Area */
        .input-area {{
            position: sticky;
            bottom: 0;
            background-color: {bg_main};
            padding: 15px 0 10px 0;
            border-top: 2px solid {border_color};
            margin-top: 10px;
            z-index: 999;
        }}

        /* Larger Input */
        .stTextInput > div > div > input {{
            background-color: {input_bg};
            border: 2px solid {border_color};
            border-radius: 25px;
            padding: 15px 25px;
            font-size: 15px;
            color: {text_secondary};
            height: 55px;
        }}

        .stTextInput > div > div > input:focus {{
            border-color: #00ff88;
            box-shadow: 0 0 0 3px rgba(0,204,102,0.2);
        }}

        /* Send Button */
        .stFormSubmitButton > button {{
            height: 55px;
            border-radius: 25px;
            font-size: 15px;
            padding: 0 25px;
        }}

        /* User Message Bubble */
        .user-message {{
            background-color: {user_bubble};
            border: 1px solid {border_color};
            border-radius: 18px 18px 4px 18px;
            padding: 12px 16px;
            margin: 8px 0 8px 20%;
            color: {text_secondary};
            font-size: 14px;
            line-height: 1.5;
        }}

        /* Bot Message Bubble */
        .bot-message {{
            background-color: {bot_bubble};
            border: 1px solid {border_color}44;
            border-radius: 18px 18px 18px 4px;
            padding: 12px 16px;
            margin: 8px 20% 8px 0;
            color: {text_secondary};
            font-size: 14px;
            line-height: 1.5;
        }}

        /* Message Labels */
        .msg-label-user {{
            text-align: right;
            font-size: 11px;
            color: {border_color};
            font-weight: 600;
            margin-bottom: 2px;
            padding-right: 8px;
        }}

        .msg-label-bot {{
            text-align: left;
            font-size: 11px;
            color: {border_color};
            font-weight: 600;
            margin-bottom: 2px;
            padding-left: 8px;
        }}

        /* Quick Action Buttons */
        .stButton > button {{
            background: linear-gradient(135deg, #1a5c38, #00cc66);
            color: white;
            border: none;
            border-radius: 8px;
            padding: 10px 16px;
            font-weight: 600;
            width: 100%;
            transition: all 0.3s ease;
            margin-bottom: 8px;
        }}

        .stButton > button:hover {{
            background: linear-gradient(135deg, #00cc66, #1a5c38);
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,204,102,0.4);
        }}

        /* Incident Card */
        .incident-card {{
            background-color: {bg_card};
            border-left: 4px solid {border_color};
            border-radius: 8px;
            padding: 12px 16px;
            margin: 8px 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}

        .incident-card.critical {{
            border-left-color: #ff4444;
        }}

        .incident-card.high {{
            border-left-color: #ff8800;
        }}

        .incident-card.moderate {{
            border-left-color: #ffcc00;
        }}

        .incident-card.low {{
            border-left-color: #00cc66;
        }}

        /* Status Badge */
        .badge {{
            display: inline-block;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
            margin: 2px;
        }}

        .badge-critical {{ background:#ff4444; color:white; }}
        .badge-high {{ background:#ff8800; color:white; }}
        .badge-moderate {{ background:#ffcc00; color:black; }}
        .badge-low {{ background:#00cc66; color:white; }}
        .badge-new {{ background:#0088ff; color:white; }}
        .badge-progress {{ background:#8800ff; color:white; }}

        /* Sidebar Title */
        .sidebar-title {{
            color: {text_primary};
            font-size: 16px;
            font-weight: 700;
            padding: 10px 0;
            border-bottom: 2px solid {border_color};
            margin-bottom: 15px;
        }}

        /* Stats Cards */
        .stat-card {{
            background: linear-gradient(135deg, #1a5c38, #00cc66);
            border-radius: 10px;
            padding: 12px;
            text-align: center;
            color: white;
            margin: 5px 0;
        }}

        .stat-number {{
            font-size: 28px;
            font-weight: 700;
        }}

        .stat-label {{
            font-size: 11px;
            opacity: 0.9;
        }}

        /* Input Area */
        .stTextInput > div > div > input {{
            background-color: {input_bg};
            border: 2px solid {border_color};
            border-radius: 25px;
            padding: 12px 20px;
            font-size: 14px;
            color: {text_secondary};
        }}

        .stTextInput > div > div > input:focus {{
            border-color: #00ff88;
            box-shadow: 0 0 0 3px rgba(0,204,102,0.2);
        }}

        /* Hide Streamlit default elements */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        header {{visibility: hidden;}}
    </style>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────
# ADK Agent Setup
# ─────────────────────────────────────────
APP_NAME = "incident"
USER_ID = "support_engineer_1"
SESSION_ID = "session_001"

@st.cache_resource
def initialize_agent():
    """Initialize agent and session service once"""
    from agents.router_agent import create_router_agent
    session_service = InMemorySessionService()
    router_agent = create_router_agent()
    runner = Runner(
        agent=router_agent,
        app_name=APP_NAME,
        session_service=session_service
    )
    return runner, session_service

async def create_session_if_needed(session_service):
    """Create session if it doesn't exist"""
    try:
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
            session_id=SESSION_ID
        )
    except Exception:
        pass  # Session already exists

async def get_agent_response(runner, user_input: str) -> str:
    """Send message to agent and get response"""
    message = Content(
        role="user",
        parts=[Part(text=user_input)]
    )
    response_text = ""
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=SESSION_ID,
        new_message=message
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                response_text = event.content.parts[0].text
    return response_text


# ─────────────────────────────────────────
# Session State Initialization
# ─────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

if "incident_count" not in st.session_state:
    st.session_state.incident_count = 0

if "session_ready" not in st.session_state:
    st.session_state.session_ready = False


# ─────────────────────────────────────────
# Load CSS
# ─────────────────────────────────────────
load_css(st.session_state.dark_mode)


# ─────────────────────────────────────────
# Initialize Agent
# ─────────────────────────────────────────
runner, session_service = initialize_agent()

if not st.session_state.session_ready:
    asyncio.run(create_session_if_needed(session_service))
    st.session_state.session_ready = True


# ─────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">🖥️ IT Service Desk</div>',
                unsafe_allow_html=True)

    # Dark/Light Mode Toggle
    mode_label = "🌙 Dark Mode" if not st.session_state.dark_mode else "☀️ Light Mode"
    if st.button(mode_label):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()
 
 
    st.markdown("---")

    # Stats Panel
    st.markdown("**📊 Session Stats**")
    total_msgs = len([m for m in st.session_state.messages
                      if m["role"] == "user"])

    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-number">{total_msgs}</div>
        <div class="stat-label">Messages Sent</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Legend
    st.markdown("**🎯 Priority Legend**")
    st.markdown("""
    <span class="badge badge-critical">🔴 Critical</span>
    <span class="badge badge-high">🟠 High</span>
    <span class="badge badge-moderate">🟡 Moderate</span>
    <span class="badge badge-low">🟢 Low</span>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────

# Header
st.markdown("""
<div class="main-header">
    <h1>🖥️ IT Service Desk - Incident Management</h1>
    <p>Powered by Google ADK + ServiceNow + MCP</p>
</div>
""", unsafe_allow_html=True)

# Two column layout
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 💬 Chat Assistant")

    # ── Chat Messages Container ──
    chat_container = st.container(height=520)

    with chat_container:
        if not st.session_state.messages:
            st.markdown("""
            <div style="text-align:center; padding:40px; opacity:0.6;">
                <div style="font-size:48px;">🤖</div>
                <div style="font-size:16px; margin-top:10px;">
                    Hello! I'm your IT Service Desk Assistant.<br>
                    Type a message or use Quick Actions to get started.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    with st.chat_message("user", avatar="👤"):
                        st.markdown(msg["content"])
                else:
                    with st.chat_message("assistant", avatar="🤖"):
                        st.markdown(msg["content"])

    # ── Fixed Input Area ──
    with st.form(key="chat_form", clear_on_submit=True):
        input_col, btn_col = st.columns([6, 1])
        with input_col:
            user_input = st.text_input(
                label="message",
                placeholder="💬 Type your message here...",
                label_visibility="collapsed"
            )
        with btn_col:
            submit = st.form_submit_button("Send 🚀")

    if submit and user_input.strip():
        st.session_state.messages.append({
            "role": "user",
            "content": user_input.strip()
        })
        with st.spinner("🤖 Thinking..."):
            response = asyncio.run(
                get_agent_response(runner, user_input.strip())
            )
        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })
        st.rerun()


with col2:
    # ── Incident Details Panel ──
    st.markdown("### 📋 Incident Panel")

    # Show last created incident if any
    last_inc = None
    for msg in reversed(st.session_state.messages):
        if "INC" in msg.get("content", "") and msg["role"] == "assistant":
            last_inc = msg["content"]
            break

    if last_inc:
        st.markdown("""
        <div class="incident-card">
            <strong>🆕 Latest Activity</strong><br><br>
        """ + last_inc.replace("\n", "<br>") + """
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="incident-card">
            <strong>📭 No Recent Activity</strong><br><br>
            Create or view incidents to see details here.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Tips Panel
    st.markdown("**💡 Quick Tips**")
    st.info("""
    **To create an incident say:**
    - "Create a new incident"
    - "My laptop is not working"
    - "I need to log an issue"

    **To view incidents say:**
    - "Show all incidents"
    - "What should I work on?"
    - "Prioritize my tickets"
    """)