"""Hermes Brain 对话可视化 - Streamlit UI（工业白风格）"""
import streamlit as st
import streamlit.components.v1 as components
import requests
import time
import html as html_mod
from datetime import datetime

st.set_page_config(page_title="Hermes Brain 协调监控", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    :root {
        /* ===== 工业白配色体系（浅色主题） ===== */
        --bg-base: #FFFFFF;
        --bg-container: #F6F8FA;
        --bg-card: #FFFFFF;
        --bg-elevated: #FAFBFC;
        --bg-hover: #EEF0F3;
        --bg-input: #F6F8FA;
        --border: #D0D7DE;
        --border-focus: #AFB8C1;
        --text-primary: #1F2328;
        --text-secondary: #656D76;
        --text-helper: #8C959F;
        --text-disabled: #AFB8C1;
        --crrc-red: #D50030;
        --blue: #0969DA;
        --green: #1A7F37;
        --orange: #BC4C00;
        --purple: #8250DF;
        --amber: #9A6700;
        --red-status: #CF222E;
        --amber-status: #9A6700;
        --green-status: #1A7F37;
        --blue-status: #0969DA;
    }

    /* ===== 全局重置 ===== */
    .stApp {
        background-color: var(--bg-base) !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary) !important;
        padding-top: 0 !important;
    }
    .stApp > header { background-color: transparent !important; }
    .block-container {
        padding-top: 0 !important;
        padding-bottom: 0 !important;
        margin-top: 0 !important;
    }
    .stDeployButton { display: none !important; }
    #MainMenu, footer { visibility: hidden !important; height: 0 !important; }

    /* ===== 隐藏Streamlit默认元素 ===== */
    .stDeployButton { display: none !important; }
    div[data-testid="stToolbar"] { display: none !important; }
    div[data-testid="stDecoration"] { display: none !important; }
    header[data-testid="stHeader"] { display: none !important; }
    div[data-testid="stHeader"] { display: none !important; }
    section[data-testid="stSidebar"] { display: none !important; }

    /* ===== 顶部标题栏 ===== */
    .header-bar {
        background: linear-gradient(180deg, #F6F8FA 0%, #FFFFFF 100%);
        border-bottom: 2px solid var(--crrc-red);
        padding: 12px 24px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .header-left {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .header-logo {
        width: 38px; height: 38px;
        background: var(--crrc-red);
        border-radius: 8px;
        display: flex; align-items: center; justify-content: center;
        font-size: 18px;
        box-shadow: 0 2px 8px rgba(213,0,48,0.2);
    }
    .header-title {
        color: var(--text-primary) !important;
        font-size: 17px !important;
        font-weight: 700 !important;
        letter-spacing: 0.3px;
        margin: 0 !important;
    }
    .header-subtitle {
        color: var(--text-secondary) !important;
        font-size: 12px !important;
        margin: 2px 0 0 0 !important;
    }
    .header-right {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    /* ===== 状态指示灯 ===== */
    .status-indicator {
        display: flex;
        align-items: center;
        gap: 7px;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.5px;
        font-family: 'JetBrains Mono', monospace;
    }
    .status-connected {
        background: rgba(26,127,55,0.08);
        border: 1px solid rgba(26,127,55,0.2);
        color: var(--green-status);
    }
    .status-disconnected {
        background: rgba(207,34,46,0.08);
        border: 1px solid rgba(207,34,46,0.2);
        color: var(--red-status);
    }
    .status-dot {
        width: 7px; height: 7px;
        border-radius: 50%;
        display: inline-block;
        animation: pulse 2s infinite;
    }
    .status-connected .status-dot {
        background: var(--green-status);
        box-shadow: 0 0 5px var(--green-status);
    }
    .status-disconnected .status-dot {
        background: var(--red-status);
        box-shadow: 0 0 5px var(--red-status);
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }

    /* ===== Tab栏 ===== */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg-container);
        border-bottom: 1px solid var(--border);
        padding: 0 8px;
        gap: 0;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: var(--text-secondary) !important;
        border-bottom: 2px solid transparent !important;
        border-radius: 0 !important;
        padding: 11px 20px !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        letter-spacing: 0.2px;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--text-primary) !important;
        background: var(--bg-hover) !important;
    }
    .stTabs [aria-selected="true"] {
        color: var(--text-primary) !important;
        border-bottom: 2px solid var(--crrc-red) !important;
        background: transparent !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {
        display: none !important;
    }

    /* ===== 对话面板 ===== */
    .chat-panel {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 8px;
        overflow: hidden;
    }
    .chat-panel-header {
        background: var(--bg-container);
        border-bottom: 1px solid var(--border);
        padding: 10px 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .chat-panel-title {
        font-size: 12px !important;
        font-weight: 600 !important;
        color: var(--text-secondary) !important;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin: 0 !important;
    }
    .chat-panel-count {
        font-size: 11px !important;
        color: var(--text-helper) !important;
        background: var(--bg-card);
        padding: 2px 8px;
        border-radius: 4px;
        border: 1px solid var(--border);
        font-family: 'JetBrains Mono', monospace;
    }
    /* 对话消息区域 - 从上到下排列 */
    .chat-messages {
        height: 480px;
        overflow-y: auto;
        padding: 16px;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        align-items: stretch;
    }

    /* ===== 消息行 ===== */
    .msg-row {
        display: flex;
        margin-bottom: 14px;
        align-items: flex-start;
        gap: 10px;
    }
    .msg-row.user { flex-direction: row-reverse; }

    /* 头像 */
    .avatar {
        width: 32px; height: 32px;
        border-radius: 8px;
        display: flex; align-items: center; justify-content: center;
        font-size: 15px;
        flex-shrink: 0;
    }
    .avatar.codex {
        background: linear-gradient(135deg, #DBEAFE, #BFDBFE);
        border: 1px solid rgba(9,105,218,0.2);
    }
    .avatar.hermes {
        background: var(--bg-container);
        border: 1px solid var(--border);
    }

    /* 消息气泡 */
    .bubble {
        max-width: 72%;
        padding: 11px 14px;
        border-radius: 8px;
        font-size: 13px;
        line-height: 1.6;
    }
    .bubble.user {
        background: linear-gradient(135deg, #DBEAFE, #E8F0FE);
        border: 1px solid rgba(9,105,218,0.15);
        color: var(--text-primary);
        border-top-right-radius: 2px;
    }
    .bubble.hermes {
        background: var(--bg-container);
        border: 1px solid var(--border);
        color: var(--text-primary);
        border-top-left-radius: 2px;
    }
    .bubble-label {
        font-size: 11px;
        font-weight: 700;
        margin-bottom: 4px;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }
    .bubble.user .bubble-label { color: var(--blue); }
    .bubble.hermes .bubble-label { color: var(--green); }
    .bubble-time {
        font-size: 10px;
        color: var(--text-disabled);
        margin-top: 5px;
        font-family: 'JetBrains Mono', monospace;
    }

    /* 空状态 */
    .empty-state {
        text-align: center;
        padding: 80px 20px;
        color: var(--text-helper);
    }
    .empty-state-icon {
        font-size: 48px;
        margin-bottom: 14px;
        opacity: 0.5;
    }
    .empty-state-title {
        font-size: 15px !important;
        color: var(--text-secondary) !important;
        font-weight: 600 !important;
        margin-bottom: 6px !important;
    }
    .empty-state-desc {
        font-size: 13px !important;
        color: var(--text-helper) !important;
        line-height: 1.6;
    }

    /* ===== 按钮 ===== */
    .stButton > button {
        background: var(--bg-card) !important;
        color: var(--text-secondary) !important;
        border: 1px solid var(--border) !important;
        border-radius: 6px !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        padding: 8px 16px !important;
        transition: all 0.15s ease !important;
    }
    .stButton > button:hover {
        background: var(--bg-hover) !important;
        border-color: var(--border-focus) !important;
        color: var(--text-primary) !important;
    }

    /* ===== 日志面板 ===== */
    .log-panel {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 8px;
        overflow: hidden;
    }
    .log-panel-header {
        background: var(--bg-container);
        border-bottom: 1px solid var(--border);
        padding: 10px 16px;
    }
    .log-box {
        background: var(--bg-card);
        border: none;
        border-radius: 0;
        padding: 12px 16px;
        max-height: 520px;
        overflow-y: auto;
        font-family: 'JetBrains Mono', monospace;
        font-size: 12px;
        line-height: 1.8;
    }
    .log-item {
        padding: 3px 0;
        border-bottom: 1px solid rgba(208,215,222,0.4);
    }
    .log-time { color: var(--text-disabled); font-family: 'JetBrains Mono', monospace; }
    .log-codex { color: var(--blue); font-weight: 500; }
    .log-hermes { color: var(--green); font-weight: 500; }
    .log-sys { color: var(--amber); font-weight: 500; }
    .log-action { color: var(--text-primary); font-weight: 500; }

    /* ===== 统计指标卡 ===== */
    .metric-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 16px 20px;
        text-align: center;
    }
    .metric-value {
        font-size: 28px !important;
        font-weight: 700 !important;
        color: var(--text-primary) !important;
        font-family: 'JetBrains Mono', monospace;
        margin-bottom: 4px !important;
    }
    .metric-label {
        font-size: 11px !important;
        color: var(--text-helper) !important;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }
    .metric-card.blue .metric-value { color: var(--blue) !important; }
    .metric-card.green .metric-value { color: var(--green) !important; }
    .metric-card.red .metric-value { color: var(--red-status) !important; }

    /* ===== 分割线 ===== */
    hr {
        border: none !important;
        border-top: 1px solid var(--border) !important;
        margin: 0 !important;
    }

    /* ===== 滚动条 ===== */
    ::-webkit-scrollbar { width: 5px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--border-focus); }
</style>
""", unsafe_allow_html=True)

BRIDGE_URL = "http://127.0.0.1:8643"

def poll_bridge():
    try:
        r = requests.get(f"{BRIDGE_URL}/api/conversation", timeout=1)
        if r.status_code == 200:
            return r.json().get("messages", [])
    except:
        pass
    return []

def check_bridge():
    try:
        requests.get(f"{BRIDGE_URL}/api/health", timeout=1)
        return True
    except:
        return False

# ===== 顶部标题栏 =====
bridge_ok = check_bridge()
status_class = "status-connected" if bridge_ok else "status-disconnected"
status_text = "BRIDGE ONLINE" if bridge_ok else "BRIDGE OFFLINE"

st.markdown(f"""
<div class="header-bar">
    <div class="header-left">
        <div class="header-logo">🧠</div>
        <div>
            <div class="header-title">Hermes Brain 协调监控</div>
            <div class="header-subtitle">Codex ↔ Hermes 对话实时可视化</div>
        </div>
    </div>
    <div class="header-right">
        <div class="status-indicator {status_class}">
            <span class="status-dot"></span>
            {status_text}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

if not bridge_ok:
    st.markdown("""
    <div style="margin-top: 24px; padding: 16px 20px; background: rgba(207,34,46,0.05); border: 1px solid rgba(207,34,46,0.2); border-radius: 8px;">
        <div style="display: flex; align-items: center; gap: 10px;">
            <span style="color: #CF222E; font-size: 16px;">⚠</span>
            <div>
                <div style="color: #1F2328; font-weight: 600; font-size: 14px;">Bridge 服务未运行</div>
                <div style="color: #656D76; font-size: 12px; margin-top: 3px;">请先执行: <code style="background: #F6F8FA; padding: 2px 6px; border-radius: 3px; border: 1px solid #D0D7DE; font-family: JetBrains Mono, monospace;">python bridge.py</code></div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ===== 自动刷新区域（局部刷新，不影响favicon）=====
@st.fragment(run_every=2)
def auto_refresh_content():
    messages = poll_bridge()
    msg_count = len(messages)
    codex_count = sum(1 for m in messages if m.get("role") == "user")
    hermes_count = sum(1 for m in messages if m.get("role") == "hermes")

    try:
        r = requests.get(f"{BRIDGE_URL}/api/logs", timeout=1)
        logs = r.json().get("logs", []) if r.status_code == 200 else []
    except:
        logs = []

    # ===== 统计指标卡 =====
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.markdown(f"""<div class="metric-card blue"><div class="metric-value">{msg_count}</div><div class="metric-label">总消息数</div></div>""", unsafe_allow_html=True)
    with col_m2:
        st.markdown(f"""<div class="metric-card"><div class="metric-value">{codex_count}</div><div class="metric-label">Codex 消息</div></div>""", unsafe_allow_html=True)
    with col_m3:
        st.markdown(f"""<div class="metric-card green"><div class="metric-value">{hermes_count}</div><div class="metric-label">Hermes 消息</div></div>""", unsafe_allow_html=True)
    with col_m4:
        st.markdown(f"""<div class="metric-card"><div class="metric-value">{len(logs)}</div><div class="metric-label">活动日志</div></div>""", unsafe_allow_html=True)

    # ===== Tab区域 =====
    tab_chat, tab_log = st.tabs(["💬 对话记录", "📜 活动日志"])

    with tab_chat:
        # 构建完整的对话面板HTML，用components.html()渲染（绕过Streamlit markdown解析bug）
        msg_html_parts = []
        if not messages:
            msg_html_parts.append("""
            <div style="text-align:center; padding:80px 20px; color:#8C959F;">
                <div style="font-size:48px; margin-bottom:14px; opacity:0.5;">🤝</div>
                <div style="font-size:15px; color:#656D76; font-weight:600;">等待对话</div>
                <div style="font-size:13px; margin-top:6px;">当 Codex 调用 Hermes Brain 技能时<br>对话将自动显示在这里</div>
            </div>
            """)
        else:
            for msg in messages:
                role = msg.get("role", "user")
                content = html_mod.escape(msg.get("content", ""))
                ts = html_mod.escape(msg.get("timestamp", ""))
                avatar_icon = "🤖" if role == "user" else "🧠"
                avatar_bg = "linear-gradient(135deg, #DBEAFE, #BFDBFE)" if role == "user" else "#F6F8FA"
                avatar_border = "rgba(9,105,218,0.2)" if role == "user" else "#D0D7DE"
                label = "Codex" if role == "user" else "Hermes"
                label_color = "#0969DA" if role == "user" else "#1A7F37"
                bubble_bg = "linear-gradient(135deg, #DBEAFE, #E8F0FE)" if role == "user" else "#F6F8FA"
                bubble_border = "rgba(9,105,218,0.15)" if role == "user" else "#D0D7DE"
                row_style = "flex-direction:row-reverse;" if role == "user" else ""
                br_style = "border-top-right-radius:2px;" if role == "user" else "border-top-left-radius:2px;"
                msg_html_parts.append(f"""
                <div style="display:flex; margin-bottom:14px; align-items:flex-start; gap:10px; {row_style}">
                    <div style="width:32px; height:32px; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:15px; flex-shrink:0; background:{avatar_bg}; border:1px solid {avatar_border};">{avatar_icon}</div>
                    <div style="max-width:72%; padding:11px 14px; border-radius:8px; font-size:13px; line-height:1.6; background:{bubble_bg}; border:1px solid {bubble_border}; color:#1F2328; {br_style}">
                        <div style="font-size:11px; font-weight:700; margin-bottom:4px; letter-spacing:0.5px; text-transform:uppercase; color:{label_color};">{label}</div>
                        <div>{content}</div>
                        <div style="font-size:10px; color:#AFB8C1; margin-top:5px; font-family:'JetBrains Mono',monospace;">{ts}</div>
                    </div>
                </div>
                """)

        chat_inner = "\n".join(msg_html_parts)
        chat_full_html = f"""<!DOCTYPE html>
    <html><head><style>
    body {{ margin:0; padding:16px; font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif; background:#FFFFFF; }}
    </style></head><body>{chat_inner}</body></html>"""

        st.markdown(f'<div class="chat-panel"><div class="chat-panel-header"><div class="chat-panel-title">📡 实时对话</div><div class="chat-panel-count">{msg_count} 条</div></div></div>', unsafe_allow_html=True)
        components.html(chat_full_html, height=500, scrolling=True)

        # 操作按钮
        col_clear, col_spacer, col_send = st.columns([1, 4, 1])
        with col_clear:
            if st.button("🗑️ 清空对话", use_container_width=True):
                try:
                    requests.post(f"{BRIDGE_URL}/api/clear", timeout=2)
                except:
                    pass
                st.rerun()
        with col_send:
            if st.button("📤 模拟对话", use_container_width=True):
                requests.post(f"{BRIDGE_URL}/api/chat", json={"role": "user", "content": "测试: 分析项目架构"})
                requests.post(f"{BRIDGE_URL}/api/chat", json={"role": "hermes", "content": "好的，让我先了解项目结构..."})
                st.rerun()

    with tab_log:
        # 构建完整的日志面板HTML（单块渲染）
        log_html = '<div class="log-panel"><div class="log-panel-header"><div class="chat-panel-title">📋 系统活动日志</div></div><div class="log-box">'
        if logs:
            for log in logs:
                agent = log.get('agent', 'SYSTEM')
                cls = "log-sys" if agent == "SYSTEM" else f"log-{agent.lower()}"
                time_str = log.get("time", "")
                action_str = log.get("action", "")
                msg_str = log.get("msg", "")
                log_html += (
                    f'<div class="log-item"><span class="log-time">[{time_str}]</span> '
                    f'<span class="{cls}">{agent}</span> → '
                    f'<span class="log-action">{action_str}</span>: {msg_str}</div>'
                )
        else:
            log_html += '<div style="text-align:center; padding:60px 0; color:#8C959F;"><div style="font-size:36px; margin-bottom:12px; opacity:0.4;">📋</div><div>暂无活动记录</div></div>'
        log_html += '</div></div>'
        st.markdown(log_html, unsafe_allow_html=True)


auto_refresh_content()
