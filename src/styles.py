"""macOS-inspired Liquid Glass theme system with subtle botanical green refraction and 3D page transitions."""

import html
import streamlit as st

from src.icons import svg_icon


def _theme_tokens(theme_mode: str) -> dict:
    """Return calm subtle-green studio backdrop, Deep Forest-Slate sidebar, and see-through Liquid Glass tokens."""
    if theme_mode == "Dark Liquid Glass":
        return {
            # Calm deep pine-obsidian canvas with gentle botanical green light
            "bg_base": "#08110d",
            "bg_image": (
                "radial-gradient(ellipse 72% 52% at 18% 12%, rgba(52, 211, 153, 0.14), transparent 68%),"
                "radial-gradient(ellipse 68% 48% at 86% 86%, rgba(16, 185, 129, 0.12), transparent 70%),"
                "radial-gradient(rgba(255, 255, 255, 0.045) 1px, transparent 1px),"
                "linear-gradient(160deg, #07100c 0%, #0b1712 52%, #08120e 100%)"
            ),
            "bg_size": "100% 100%, 100% 100%, 26px 26px, 100% 100%",
            # Distinct Deep Charcoal-Pine Liquid Glass Sidebar
            "sb_bg": (
                "linear-gradient(165deg, rgba(16, 36, 29, 0.88) 0%, "
                "rgba(10, 24, 19, 0.86) 55%, rgba(14, 30, 24, 0.88) 100%)"
            ),
            "sb_border": "rgba(167, 243, 208, 0.18)",
            "sb_text": "#f1f9f5",
            "sb_muted": "#c6dfd2",
            "sb_subtle": "#8cb19f",
            "sb_btn_bg": "rgba(255, 255, 255, 0.055)",
            "sb_btn_hover": "rgba(167, 243, 208, 0.13)",
            "sb_btn_active_bg": "linear-gradient(135deg, rgba(52, 211, 153, 0.28), rgba(255, 255, 255, 0.12))",
            "sb_btn_active_border": "rgba(167, 243, 208, 0.45)",
            "sb_input_bg": "rgba(255, 255, 255, 0.075)",
            # See-through Liquid Glass cards (absorb the subtle green tint behind them)
            "glass_bg": (
                "linear-gradient(135deg, rgba(255, 255, 255, 0.085) 0%, "
                "rgba(255, 255, 255, 0.03) 45%, rgba(52, 211, 153, 0.035) 75%, rgba(255, 255, 255, 0.065) 100%)"
            ),
            "glass_bg_clear": (
                "linear-gradient(135deg, rgba(255, 255, 255, 0.11) 0%, "
                "rgba(255, 255, 255, 0.035) 52%, rgba(52, 211, 153, 0.05) 100%)"
            ),
            "glass_border": "rgba(255, 255, 255, 0.19)",
            "glass_border_soft": "rgba(255, 255, 255, 0.12)",
            "glass_shadow": (
                "0 14px 36px rgba(0, 0, 0, 0.36), "
                "inset 0 1.5px 1px rgba(255, 255, 255, 0.22), "
                "inset 0 -1px 1px rgba(16, 185, 129, 0.08)"
            ),
            "glass_shadow_soft": (
                "0 8px 22px rgba(0, 0, 0, 0.26), "
                "inset 0 1px 0 rgba(255, 255, 255, 0.18)"
            ),
            "text": "#f4faf7",
            "text_muted": "#c9ded4",
            "text_subtle": "#8ea99d",
            "btn_bg": "rgba(255, 255, 255, 0.055)",
            "btn_hover": "rgba(255, 255, 255, 0.12)",
            "badge_bg": "rgba(255, 255, 255, 0.08)",
            "badge_border": "rgba(255, 255, 255, 0.20)",
            "badge_accent_bg": "rgba(52, 211, 153, 0.18)",
            "badge_accent_border": "rgba(110, 231, 183, 0.38)",
            "badge_text": "#ecfdf5",
            "blur": "14px",
            "sat": "185%",
            "bright": "1.06",
            "tone_info_bg": "rgba(255, 255, 255, 0.05)",
            "tone_info_border": "rgba(255, 255, 255, 0.18)",
            "tone_success_bg": "rgba(16, 185, 129, 0.10)",
            "tone_success_border": "rgba(110, 231, 183, 0.30)",
            "tone_warn_bg": "rgba(245, 158, 11, 0.10)",
            "tone_warn_border": "rgba(252, 211, 77, 0.30)",
            "table_bg": "rgba(255, 255, 255, 0.035)",
        }

    # Default: Light Liquid Glass — calm sage-mist canvas + Deep Botanical Forest-Slate Sidebar
    return {
        "bg_base": "#e6efe9",
        "bg_image": (
            "radial-gradient(ellipse 74% 55% at 14% 10%, rgba(134, 239, 172, 0.24), transparent 68%),"
            "radial-gradient(ellipse 70% 50% at 88% 88%, rgba(110, 231, 183, 0.22), transparent 70%),"
            "radial-gradient(rgba(15, 41, 31, 0.055) 1px, transparent 1px),"
            "linear-gradient(160deg, #edf3ef 0%, #e4eee7 52%, #ebf2ed 100%)"
        ),
        "bg_size": "100% 100%, 100% 100%, 24px 24px, 100% 100%",
        # Distinct Deep Botanical Forest-Slate Liquid Glass Sidebar
        "sb_bg": (
            "linear-gradient(165deg, rgba(21, 52, 41, 0.90) 0%, "
            "rgba(15, 38, 30, 0.88) 55%, rgba(20, 48, 38, 0.90) 100%)"
        ),
        "sb_border": "rgba(255, 255, 255, 0.18)",
        "sb_text": "#f3faf6",
        "sb_muted": "#d2e6dc",
        "sb_subtle": "#9abdae",
        "sb_btn_bg": "rgba(255, 255, 255, 0.065)",
        "sb_btn_hover": "rgba(255, 255, 255, 0.14)",
        "sb_btn_active_bg": "linear-gradient(135deg, rgba(255, 255, 255, 0.26), rgba(110, 231, 183, 0.22))",
        "sb_btn_active_border": "rgba(255, 255, 255, 0.44)",
        "sb_input_bg": "rgba(255, 255, 255, 0.10)",
        # Highly translucent see-through Liquid Glass cards that pick up the subtle green canvas behind them
        "glass_bg": (
            "linear-gradient(135deg, rgba(255, 255, 255, 0.34) 0%, "
            "rgba(255, 255, 255, 0.12) 45%, rgba(16, 185, 129, 0.04) 75%, rgba(255, 255, 255, 0.22) 100%)"
        ),
        "glass_bg_clear": (
            "linear-gradient(135deg, rgba(255, 255, 255, 0.42) 0%, "
            "rgba(255, 255, 255, 0.16) 52%, rgba(16, 185, 129, 0.05) 100%)"
        ),
        "glass_border": "rgba(255, 255, 255, 0.78)",
        "glass_border_soft": "rgba(15, 41, 31, 0.09)",
        "glass_shadow": (
            "0 12px 30px rgba(15, 41, 31, 0.08), "
            "inset 0 1.5px 1px rgba(255, 255, 255, 0.88), "
            "inset 0 -1px 1px rgba(16, 185, 129, 0.07)"
        ),
        "glass_shadow_soft": (
            "0 7px 20px rgba(15, 41, 31, 0.06), "
            "inset 0 1px 0 rgba(255, 255, 255, 0.82)"
        ),
        "text": "#0f241c",
        "text_muted": "#2e4b3f",
        "text_subtle": "#547266",
        "btn_bg": "rgba(255, 255, 255, 0.26)",
        "btn_hover": "rgba(255, 255, 255, 0.50)",
        "badge_bg": "rgba(255, 255, 255, 0.30)",
        "badge_border": "rgba(255, 255, 255, 0.72)",
        "badge_accent_bg": "rgba(16, 185, 129, 0.13)",
        "badge_accent_border": "rgba(16, 185, 129, 0.32)",
        "badge_text": "#065f46",
        "blur": "14px",
        "sat": "185%",
        "bright": "1.03",
        "tone_info_bg": "rgba(255, 255, 255, 0.24)",
        "tone_info_border": "rgba(255, 255, 255, 0.68)",
        "tone_success_bg": "rgba(16, 185, 129, 0.08)",
        "tone_success_border": "rgba(16, 185, 129, 0.26)",
        "tone_warn_bg": "rgba(245, 158, 11, 0.09)",
        "tone_warn_border": "rgba(217, 119, 6, 0.26)",
        "table_bg": "rgba(255, 255, 255, 0.20)",
    }


def inject_glass_theme(theme_mode: str = "Light Liquid Glass", anim_tick: int = 0) -> None:
    """Inject calm subtle-green Liquid Glass CSS, forest-slate sidebar, and alternating 3D swap animations."""
    t = _theme_tokens(theme_mode)
    st.session_state["_active_theme_mode"] = theme_mode
    anim_name = "liquidSwap3D_A" if anim_tick % 2 == 0 else "liquidSwap3D_B"

    css = f"""
    <style>
        /* Alternating 3D spatial swap keyframes (end at transform:none so Plotly hover stays pixel-accurate) */
        @keyframes liquidSwap3D_A {{
            0% {{
                opacity: 0;
                transform: perspective(1200px) rotateX(5.5deg) rotateY(-3.2deg) translateY(20px) scale(0.975);
                filter: blur(4px);
            }}
            60% {{
                opacity: 1;
                transform: perspective(1200px) rotateX(-0.8deg) rotateY(0.5deg) translateY(-2px) scale(1.003);
                filter: blur(0px);
            }}
            100% {{
                opacity: 1;
                transform: none;
                filter: none;
            }}
        }}
        @keyframes liquidSwap3D_B {{
            0% {{
                opacity: 0;
                transform: perspective(1200px) rotateX(5.5deg) rotateY(-3.2deg) translateY(20px) scale(0.975);
                filter: blur(4px);
            }}
            60% {{
                opacity: 1;
                transform: perspective(1200px) rotateX(-0.8deg) rotateY(0.5deg) translateY(-2px) scale(1.003);
                filter: blur(0px);
            }}
            100% {{
                opacity: 1;
                transform: none;
                filter: none;
            }}
        }}

        /* Calm subtle-green canvas so every Liquid Glass card naturally inherits green refraction */
        .stApp {{
            background-color: {t["bg_base"]};
            background-image: {t["bg_image"]};
            background-size: {t["bg_size"]};
            background-attachment: fixed;
            color: {t["text"]};
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Segoe UI", Roboto, sans-serif;
        }}

        header[data-testid="stHeader"] {{
            background: transparent !important;
        }}

        .stApp .block-container {{
            padding-top: 1.45rem;
            padding-bottom: 2.5rem;
            max-width: 1380px;
        }}
        .stApp [data-testid="stMainBlockContainer"] h1,
        .stApp [data-testid="stMainBlockContainer"] h2,
        .stApp [data-testid="stMainBlockContainer"] h3,
        .stApp [data-testid="stMainBlockContainer"] h4,
        .stApp [data-testid="stMainBlockContainer"] p,
        .stApp [data-testid="stMainBlockContainer"] label,
        .stApp [data-testid="stMainBlockContainer"] li {{
            color: {t["text"]};
        }}

        /* ------------------------------------------------------------------
           Distinct Deep Botanical Forest-Slate Liquid Glass Sidebar
           ------------------------------------------------------------------ */
        section[data-testid="stSidebar"] {{
            background: {t["sb_bg"]} !important;
            backdrop-filter: blur(18px) saturate(165%);
            -webkit-backdrop-filter: blur(18px) saturate(165%);
            border-right: 1px solid {t["sb_border"]};
            box-shadow: 10px 0 32px rgba(8, 22, 17, 0.16), inset -1px 0 0 rgba(255, 255, 255, 0.08);
        }}
        section[data-testid="stSidebar"] > div {{
            background: transparent !important;
        }}
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] div[data-testid="stWidgetLabel"] p {{
            color: {t["sb_text"]} !important;
        }}
        section[data-testid="stSidebar"] hr {{
            border-color: {t["sb_border"]} !important;
            margin: 0.78rem 0;
        }}

        /* Sidebar brand tile */
        .glass-brand {{
            background: rgba(255, 255, 255, 0.09);
            border: 1px solid rgba(255, 255, 255, 0.20);
            border-radius: 18px;
            padding: 13px 14px;
            margin-bottom: 12px;
            box-shadow: 0 8px 22px rgba(0, 0, 0, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.24);
            backdrop-filter: blur(12px) saturate(160%);
            -webkit-backdrop-filter: blur(12px) saturate(160%);
        }}
        .glass-brand-row {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .glass-brand-icon {{
            width: 36px;
            height: 36px;
            border-radius: 11px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            background: linear-gradient(135deg, rgba(110, 231, 183, 0.36), rgba(255, 255, 255, 0.16));
            border: 1px solid rgba(255, 255, 255, 0.32);
            color: #ffffff;
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.40);
        }}
        .glass-brand-icon svg {{
            color: #ffffff !important;
            stroke: #ffffff !important;
        }}
        .glass-brand-title {{
            font-size: 0.99rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {t["sb_text"]} !important;
            margin: 0;
            line-height: 1.2;
        }}
        .glass-brand-sub {{
            font-size: 0.74rem;
            color: {t["sb_subtle"]} !important;
            margin: 2px 0 0 0;
        }}
        .sidebar-section-label {{
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.09em;
            text-transform: uppercase;
            color: {t["sb_subtle"]} !important;
            margin: 9px 2px 5px 2px;
        }}

        /* Sidebar Navigation & ARIMA Mode Buttons */
        section[data-testid="stSidebar"] .stButton > button {{
            border-radius: 13px !important;
            padding: 0.44rem 0.72rem !important;
            min-height: 38px !important;
            font-size: 0.84rem !important;
            font-weight: 560 !important;
            justify-content: flex-start !important;
            margin-bottom: 2px !important;
            transition: all 0.18s cubic-bezier(0.22, 1, 0.36, 1) !important;
        }}
        section[data-testid="stSidebar"] .stButton > button > div {{
            justify-content: flex-start !important;
            width: 100% !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
            background: {t["sb_btn_bg"]} !important;
            border: 1px solid rgba(255, 255, 255, 0.10) !important;
            color: {t["sb_muted"]} !important;
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] span,
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p,
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] svg {{
            color: {t["sb_muted"]} !important;
            fill: {t["sb_muted"]} !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
            background: {t["sb_btn_hover"]} !important;
            border-color: rgba(255, 255, 255, 0.24) !important;
            color: {t["sb_text"]} !important;
            transform: translateX(3px);
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover span,
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover svg {{
            color: {t["sb_text"]} !important;
            fill: {t["sb_text"]} !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
            background: {t["sb_btn_active_bg"]} !important;
            border: 1px solid {t["sb_btn_active_border"]} !important;
            color: #ffffff !important;
            font-weight: 660 !important;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.42) !important;
            backdrop-filter: blur(12px);
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] span,
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] svg {{
            color: #ffffff !important;
            fill: #ffffff !important;
        }}

        /* Sidebar selectboxes (frosted dark glass inputs) */
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
            background: {t["sb_input_bg"]} !important;
            border: 1px solid rgba(255, 255, 255, 0.20) !important;
            border-radius: 12px !important;
            color: {t["sb_text"]} !important;
            backdrop-filter: blur(10px);
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] span,
        section[data-testid="stSidebar"] div[data-baseweb="select"] input,
        section[data-testid="stSidebar"] div[data-baseweb="select"] svg {{
            color: {t["sb_text"]} !important;
            fill: {t["sb_text"]} !important;
        }}

        /* ------------------------------------------------------------------
           Main Area: See-Through Liquid Glass Cards + 3D Swap Animation
           ------------------------------------------------------------------ */
        .glass-icon {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            vertical-align: middle;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {t["glass_bg"]} !important;
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border: 1px solid {t["glass_border"]} !important;
            border-radius: 22px !important;
            box-shadow: {t["glass_shadow"]};
            padding: 16px 19px !important;
            animation: {anim_name} 0.56s cubic-bezier(0.22, 1, 0.36, 1) both;
            animation-delay: 0.08s;
            transform-origin: center top;
            will-change: transform, opacity;
        }}

        .glass-hero {{
            background: {t["glass_bg_clear"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border: 1px solid {t["glass_border"]};
            border-radius: 24px;
            padding: 20px 24px;
            margin-bottom: 16px;
            box-shadow: {t["glass_shadow"]};
            animation: {anim_name} 0.48s cubic-bezier(0.22, 1, 0.36, 1) both;
            transform-origin: center top;
            will-change: transform, opacity;
        }}
        .glass-hero-title {{
            font-size: 1.60rem;
            font-weight: 740;
            letter-spacing: -0.025em;
            line-height: 1.2;
            color: {t["text"]};
            margin: 0 0 6px 0;
        }}
        .glass-hero-sub {{
            font-size: 0.92rem;
            color: {t["text_muted"]};
            margin: 0 0 12px 0;
        }}
        .glass-badge-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }}
        .glass-badge {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            background: {t["badge_accent_bg"]};
            border: 1px solid {t["badge_accent_border"]};
            color: {t["badge_text"]};
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.36);
            backdrop-filter: blur(8px);
        }}
        .glass-badge-neutral {{
            background: {t["badge_bg"]};
            border: 1px solid {t["badge_border"]};
            color: {t["text_muted"]};
        }}

        /* Pure Liquid Glass KPI cards (no colored top bar) with 3D swap & hover tilt */
        .glass-kpi {{
            background: {t["glass_bg"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border: 1px solid {t["glass_border"]};
            border-radius: 20px;
            padding: 16px 18px;
            box-shadow: {t["glass_shadow"]};
            height: 100%;
            animation: {anim_name} 0.52s cubic-bezier(0.22, 1, 0.36, 1) both;
            animation-delay: 0.04s;
            transform-origin: center top;
            transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease;
        }}
        .glass-kpi:hover {{
            transform: perspective(900px) translateY(-4px) rotateX(2deg) rotateY(-1deg);
            box-shadow: 0 18px 40px rgba(15, 41, 31, 0.14), inset 0 1.5px 1px rgba(255, 255, 255, 0.92);
        }}
        .glass-kpi-label {{
            font-size: 0.72rem;
            font-weight: 650;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {t["text_subtle"]};
            margin-bottom: 6px;
        }}
        .glass-kpi-value {{
            font-size: 1.44rem;
            font-weight: 740;
            letter-spacing: -0.02em;
            color: {t["text"]};
            font-variant-numeric: tabular-nums;
            line-height: 1.15;
        }}
        .glass-kpi-sub {{
            font-size: 0.78rem;
            color: {t["text_muted"]};
            margin-top: 5px;
        }}

        /* Liquid Glass callout cards */
        .glass-callout {{
            border-radius: 18px;
            padding: 14px 18px;
            margin: 10px 0;
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            box-shadow: {t["glass_shadow_soft"]};
        }}
        .glass-callout-info {{
            background: {t["tone_info_bg"]};
            border: 1px solid {t["tone_info_border"]};
        }}
        .glass-callout-success {{
            background: {t["tone_success_bg"]};
            border: 1px solid {t["tone_success_border"]};
        }}
        .glass-callout-warn {{
            background: {t["tone_warn_bg"]};
            border: 1px solid {t["tone_warn_border"]};
        }}
        .glass-callout-title {{
            font-size: 0.89rem;
            font-weight: 700;
            color: {t["text"]};
            margin: 0 0 4px 0;
            display: flex;
            align-items: center;
            gap: 7px;
        }}
        .glass-callout-body {{
            font-size: 0.84rem;
            line-height: 1.5;
            color: {t["text_muted"]};
            margin: 0;
        }}

        /* Main-area download buttons */
        .stDownloadButton > button {{
            background: {t["btn_bg"]} !important;
            border: 1px solid {t["glass_border"]} !important;
            border-radius: 14px !important;
            color: {t["text"]} !important;
            font-weight: 600 !important;
            backdrop-filter: blur(12px) saturate({t["sat"]});
            -webkit-backdrop-filter: blur(12px) saturate({t["sat"]});
            box-shadow: {t["glass_shadow_soft"]} !important;
            transition: transform 0.16s ease, background 0.16s ease !important;
        }}
        .stDownloadButton > button:hover {{
            background: {t["btn_hover"]} !important;
            transform: translateY(-2px);
        }}

        div[data-testid="stDataFrame"] {{
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid {t["glass_border"]};
            background: {t["table_bg"]};
        }}

        .card-title {{
            font-size: 1.00rem;
            font-weight: 700;
            letter-spacing: -0.015em;
            color: {t["text"]};
            margin: 0 0 2px 0;
        }}
        .card-sub {{
            font-size: 0.80rem;
            color: {t["text_subtle"]};
            margin: 0 0 10px 0;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_hero_header(title: str, subtitle: str, badges: list[tuple] | None = None) -> None:
    """Render a Liquid Glass hero header with custom SVG pill badges."""
    badge_html = ""
    if badges:
        items = []
        for badge in badges:
            if len(badge) == 3:
                icon_name, label, is_accent = badge
                icon_markup = svg_icon(icon_name, size=14)
            else:
                label, is_accent = badge
                icon_markup = ""
            cls = "glass-badge" if is_accent else "glass-badge glass-badge-neutral"
            items.append(f"<span class='{cls}'>{icon_markup}<span>{html.escape(label)}</span></span>")
        badge_html = f"<div class='glass-badge-row'>{''.join(items)}</div>"

    st.markdown(
        f"""
        <div class="glass-hero">
            <div class="glass-hero-title">{html.escape(title)}</div>
            <div class="glass-hero-sub">{html.escape(subtitle)}</div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, subtext: str = "", accent: str = "") -> None:
    """Render a pure Liquid Glass KPI metric card with no colored top line."""
    sub_html = f"<div class='glass-kpi-sub'>{html.escape(subtext)}</div>" if subtext else ""
    st.markdown(
        f"""
        <div class="glass-kpi">
            <div class="glass-kpi-label">{html.escape(label)}</div>
            <div class="glass-kpi-value">{html.escape(value)}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_card_header(title: str, subtitle: str = "") -> None:
    """Render a clean title + subtle caption inside a Liquid Glass card."""
    sub_html = f"<div class='card-sub'>{html.escape(subtitle)}</div>" if subtitle else ""
    st.markdown(
        f"<div class='card-title'>{html.escape(title)}</div>{sub_html}",
        unsafe_allow_html=True,
    )


def render_callout(title: str, body_html: str, tone: str = "info") -> None:
    """Render a Liquid Glass callout box with a custom SVG icon (tone: 'info', 'success', or 'warn')."""
    cls, icon_name = {
        "info": ("glass-callout glass-callout-info", "info_circle"),
        "success": ("glass-callout glass-callout-success", "check_circle"),
        "warn": ("glass-callout glass-callout-warn", "alert_circle"),
    }.get(tone, ("glass-callout glass-callout-info", "info_circle"))
    icon_markup = svg_icon(icon_name, size=16)
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="glass-callout-title">{icon_markup}<span>{html.escape(title)}</span></div>
            <div class="glass-callout-body">{body_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
