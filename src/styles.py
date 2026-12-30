"""Authentic macOS Liquid Glass theme system: calm sage-mist refraction, tinted sidebar, segmented tabs, 3D swap."""

import html
import streamlit as st

from src.icons import svg_icon


def _theme_tokens(theme_mode: str) -> dict:
    """Return serene botanical-tinted macOS Liquid Glass tokens."""
    if theme_mode == "Dark Liquid Glass":
        return {
            "bg_base": "#09110e",
            "bg_image": (
                "radial-gradient(ellipse 75% 58% at 22% 10%, rgba(52, 211, 153, 0.13), transparent 68%),"
                "radial-gradient(ellipse 65% 50% at 88% 88%, rgba(16, 185, 129, 0.10), transparent 72%),"
                "linear-gradient(145deg, #08100d 0%, #0e1914 55%, #09120e 100%)"
            ),
            # macOS dark tinted pine-glass sidebar
            "sb_bg": "rgba(17, 31, 25, 0.74)",
            "sb_border": "rgba(255, 255, 255, 0.11)",
            "sb_text": "#f2faf6",
            "sb_muted": "#c2d8cd",
            "sb_subtle": "#8aa397",
            "sb_btn_bg": "transparent",
            "sb_btn_hover": "rgba(255, 255, 255, 0.08)",
            "sb_btn_active_bg": "rgba(255, 255, 255, 0.16)",
            "sb_btn_active_border": "rgba(255, 255, 255, 0.28)",
            "sb_btn_active_fg": "#ffffff",
            "sb_input_bg": "rgba(255, 255, 255, 0.065)",
            # Clear Liquid Glass cards (absorb the calm green tone behind them)
            "glass_bg": (
                "linear-gradient(145deg, rgba(255, 255, 255, 0.08) 0%, "
                "rgba(255, 255, 255, 0.025) 55%, rgba(52, 211, 153, 0.03) 100%)"
            ),
            "glass_border": "rgba(255, 255, 255, 0.16)",
            "glass_border_soft": "rgba(255, 255, 255, 0.10)",
            "glass_shadow": (
                "0 10px 28px rgba(0, 0, 0, 0.30), "
                "inset 0 1px 0 rgba(255, 255, 255, 0.18)"
            ),
            "glass_shadow_soft": (
                "0 6px 18px rgba(0, 0, 0, 0.22), "
                "inset 0 1px 0 rgba(255, 255, 255, 0.14)"
            ),
            "text": "#f3faf6",
            "text_muted": "#bed4c9",
            "text_subtle": "#86a094",
            "seg_bg": "rgba(255, 255, 255, 0.06)",
            "seg_active_bg": "rgba(255, 255, 255, 0.18)",
            "seg_active_fg": "#ffffff",
            "btn_bg": "rgba(255, 255, 255, 0.07)",
            "btn_hover": "rgba(255, 255, 255, 0.14)",
            "table_bg": "rgba(255, 255, 255, 0.025)",
            "blur": "16px",
            "sat": "175%",
            "bright": "1.05",
            "brand_icon_bg": "rgba(255, 255, 255, 0.14)",
            "brand_icon_fg": "#d1fae5",
            "tone_info_bg": "rgba(255, 255, 255, 0.05)",
            "tone_info_border": "rgba(255, 255, 255, 0.15)",
            "tone_success_bg": "rgba(16, 185, 129, 0.09)",
            "tone_success_border": "rgba(110, 231, 183, 0.26)",
            "tone_warn_bg": "rgba(245, 158, 11, 0.09)",
            "tone_warn_border": "rgba(252, 211, 77, 0.26)",
        }

    # Default: Light Liquid Glass (authentic macOS Finder/Notes sage-tinted sidebar + serene green-mist glass)
    return {
        "bg_base": "#eaf1ec",
        "bg_image": (
            "radial-gradient(ellipse 78% 58% at 18% 8%, rgba(134, 239, 172, 0.20), transparent 68%),"
            "radial-gradient(ellipse 68% 52% at 88% 92%, rgba(167, 243, 208, 0.18), transparent 72%),"
            "linear-gradient(145deg, #f2f6f3 0%, #e5efe8 50%, #edf4ef 100%)"
        ),
        # Native macOS translucent sage-glass sidebar (no harsh dark clash)
        "sb_bg": "rgba(208, 226, 215, 0.56)",
        "sb_border": "rgba(255, 255, 255, 0.65)",
        "sb_text": "#132a1f",
        "sb_muted": "#2d4c3d",
        "sb_subtle": "#547264",
        "sb_btn_bg": "transparent",
        "sb_btn_hover": "rgba(255, 255, 255, 0.42)",
        "sb_btn_active_bg": "rgba(255, 255, 255, 0.86)",
        "sb_btn_active_border": "rgba(255, 255, 255, 0.96)",
        "sb_btn_active_fg": "#0f241a",
        "sb_input_bg": "rgba(255, 255, 255, 0.56)",
        # Pure see-through Liquid Glass cards (pick up the soft sage green naturally)
        "glass_bg": (
            "linear-gradient(145deg, rgba(255, 255, 255, 0.44) 0%, "
            "rgba(255, 255, 255, 0.18) 55%, rgba(16, 185, 129, 0.03) 100%)"
        ),
        "glass_border": "rgba(255, 255, 255, 0.82)",
        "glass_border_soft": "rgba(19, 42, 31, 0.08)",
        "glass_shadow": (
            "0 8px 24px rgba(19, 42, 31, 0.065), "
            "inset 0 1px 0 rgba(255, 255, 255, 0.92)"
        ),
        "glass_shadow_soft": (
            "0 4px 14px rgba(19, 42, 31, 0.05), "
            "inset 0 1px 0 rgba(255, 255, 255, 0.88)"
        ),
        "text": "#132a1f",
        "text_muted": "#345244",
        "text_subtle": "#5d786b",
        "seg_bg": "rgba(19, 42, 31, 0.055)",
        "seg_active_bg": "rgba(255, 255, 255, 0.88)",
        "seg_active_fg": "#132a1f",
        "btn_bg": "rgba(255, 255, 255, 0.50)",
        "btn_hover": "rgba(255, 255, 255, 0.82)",
        "table_bg": "rgba(255, 255, 255, 0.24)",
        "blur": "16px",
        "sat": "175%",
        "bright": "1.02",
        "brand_icon_bg": "rgba(255, 255, 255, 0.78)",
        "brand_icon_fg": "#0f5132",
        "tone_info_bg": "rgba(255, 255, 255, 0.28)",
        "tone_info_border": "rgba(255, 255, 255, 0.72)",
        "tone_success_bg": "rgba(16, 185, 129, 0.075)",
        "tone_success_border": "rgba(16, 185, 129, 0.24)",
        "tone_warn_bg": "rgba(245, 158, 11, 0.08)",
        "tone_warn_border": "rgba(217, 119, 6, 0.22)",
    }


def inject_glass_theme(theme_mode: str = "Light Liquid Glass", anim_tick: int = 0) -> None:
    """Inject calm macOS Liquid Glass CSS with subtle sage-green refraction and refined 3D swap transitions."""
    t = _theme_tokens(theme_mode)
    st.session_state["_active_theme_mode"] = theme_mode
    anim_name = "liquidSwap3D_A" if anim_tick % 2 == 0 else "liquidSwap3D_B"

    css = f"""
    <style>
        /* Refined, tactile 3D spatial transition (always settles at transform:none for crisp Plotly hover) */
        @keyframes liquidSwap3D_A {{
            0% {{
                opacity: 0;
                transform: perspective(1200px) rotateX(2.5deg) translateY(14px) scale(0.988);
            }}
            100% {{
                opacity: 1;
                transform: none;
            }}
        }}
        @keyframes liquidSwap3D_B {{
            0% {{
                opacity: 0;
                transform: perspective(1200px) rotateX(2.5deg) translateY(14px) scale(0.988);
            }}
            100% {{
                opacity: 1;
                transform: none;
            }}
        }}

        /* Serene sage-mist studio canvas (no dot grid, no loud blobs) */
        .stApp {{
            background-color: {t["bg_base"]};
            background-image: {t["bg_image"]};
            background-attachment: fixed;
            color: {t["text"]};
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Segoe UI", Roboto, sans-serif;
        }}

        header[data-testid="stHeader"] {{
            background: transparent !important;
        }}

        .stApp .block-container {{
            padding-top: 1.4rem;
            padding-bottom: 2.2rem;
            max-width: 1320px;
        }}
        .stApp [data-testid="stMainBlockContainer"] h1,
        .stApp [data-testid="stMainBlockContainer"] h2,
        .stApp [data-testid="stMainBlockContainer"] h3,
        .stApp [data-testid="stMainBlockContainer"] p,
        .stApp [data-testid="stMainBlockContainer"] label,
        .stApp [data-testid="stMainBlockContainer"] li {{
            color: {t["text"]};
        }}

        /* ------------------------------------------------------------------
           macOS Tinted Sage-Glass Sidebar
           ------------------------------------------------------------------ */
        section[data-testid="stSidebar"] {{
            background: {t["sb_bg"]} !important;
            backdrop-filter: blur(20px) saturate(165%);
            -webkit-backdrop-filter: blur(20px) saturate(165%);
            border-right: 1px solid {t["sb_border"]};
            box-shadow: 4px 0 24px rgba(19, 42, 31, 0.06);
        }}
        section[data-testid="stSidebar"] > div {{
            background: transparent !important;
        }}
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] div[data-testid="stWidgetLabel"] p {{
            color: {t["sb_text"]} !important;
        }}
        section[data-testid="stSidebar"] hr {{
            border-color: {t["glass_border_soft"]} !important;
            margin: 0.72rem 0;
        }}

        /* Minimal brand lockup */
        .sb-brand {{
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 4px 2px 12px 2px;
        }}
        .sb-brand-icon {{
            width: 34px;
            height: 34px;
            border-radius: 10px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            background: {t["brand_icon_bg"]};
            border: 1px solid {t["sb_border"]};
            color: {t["brand_icon_fg"]};
            box-shadow: {t["glass_shadow_soft"]};
        }}
        .sb-brand-title {{
            font-size: 0.98rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {t["sb_text"]} !important;
            line-height: 1.15;
        }}
        .sb-brand-sub {{
            font-size: 0.73rem;
            color: {t["sb_subtle"]} !important;
            margin-top: 1px;
        }}
        .sb-label {{
            font-size: 0.67rem;
            font-weight: 680;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: {t["sb_subtle"]} !important;
            margin: 8px 2px 4px 2px;
        }}

        /* Native macOS sidebar nav pills */
        section[data-testid="stSidebar"] .stButton > button {{
            border-radius: 11px !important;
            padding: 0.42rem 0.68rem !important;
            min-height: 36px !important;
            font-size: 0.85rem !important;
            font-weight: 540 !important;
            justify-content: flex-start !important;
            margin-bottom: 1px !important;
            transition: background 0.16s ease, box-shadow 0.16s ease !important;
        }}
        section[data-testid="stSidebar"] .stButton > button > div {{
            justify-content: flex-start !important;
            width: 100% !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
            background: {t["sb_btn_bg"]} !important;
            border: 1px solid transparent !important;
            color: {t["sb_muted"]} !important;
            box-shadow: none !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] span,
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] p,
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"] svg {{
            color: {t["sb_muted"]} !important;
            fill: {t["sb_muted"]} !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
            background: {t["sb_btn_hover"]} !important;
            color: {t["sb_text"]} !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover span,
        section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover svg {{
            color: {t["sb_text"]} !important;
            fill: {t["sb_text"]} !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
            background: {t["sb_btn_active_bg"]} !important;
            border: 1px solid {t["sb_btn_active_border"]} !important;
            color: {t["sb_btn_active_fg"]} !important;
            font-weight: 640 !important;
            box-shadow: {t["glass_shadow_soft"]} !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] span,
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] svg {{
            color: {t["sb_btn_active_fg"]} !important;
            fill: {t["sb_btn_active_fg"]} !important;
        }}

        /* Sidebar selectboxes & expander */
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
            background: {t["sb_input_bg"]} !important;
            border: 1px solid {t["sb_border"]} !important;
            border-radius: 10px !important;
            color: {t["sb_text"]} !important;
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] span,
        section[data-testid="stSidebar"] div[data-baseweb="select"] input,
        section[data-testid="stSidebar"] div[data-baseweb="select"] svg {{
            color: {t["sb_text"]} !important;
            fill: {t["sb_text"]} !important;
        }}
        section[data-testid="stSidebar"] details {{
            background: rgba(255, 255, 255, 0.10);
            border: 1px solid {t["sb_border"]};
            border-radius: 12px;
            padding: 2px 8px;
        }}
        section[data-testid="stSidebar"] details summary {{
            color: {t["sb_text"]} !important;
            font-size: 0.83rem !important;
            font-weight: 600 !important;
        }}

        /* ------------------------------------------------------------------
           Compact Header & Pure Liquid Glass Cards
           ------------------------------------------------------------------ */
        .page-header {{
            padding: 2px 2px 14px 2px;
            animation: {anim_name} 0.34s cubic-bezier(0.22, 1, 0.36, 1) both;
        }}
        .page-title {{
            font-size: 1.52rem;
            font-weight: 720;
            letter-spacing: -0.025em;
            color: {t["text"]};
            margin: 0 0 2px 0;
            line-height: 1.2;
        }}
        .page-subtitle {{
            font-size: 0.88rem;
            color: {t["text_subtle"]};
            margin: 0;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {t["glass_bg"]} !important;
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border: 1px solid {t["glass_border"]} !important;
            border-radius: 20px !important;
            box-shadow: {t["glass_shadow"]};
            padding: 16px 18px !important;
            animation: {anim_name} 0.38s cubic-bezier(0.22, 1, 0.36, 1) both;
            animation-delay: 0.04s;
        }}

        /* Pure KPI cards (zero colored top line) */
        .glass-kpi {{
            background: {t["glass_bg"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border: 1px solid {t["glass_border"]};
            border-radius: 18px;
            padding: 15px 17px;
            box-shadow: {t["glass_shadow"]};
            height: 100%;
            animation: {anim_name} 0.36s cubic-bezier(0.22, 1, 0.36, 1) both;
            transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease;
        }}
        .glass-kpi:hover {{
            transform: perspective(900px) translateY(-2px) rotateX(1deg);
            box-shadow: 0 12px 28px rgba(19, 42, 31, 0.10), inset 0 1px 0 rgba(255, 255, 255, 0.94);
        }}
        .glass-kpi-label {{
            font-size: 0.72rem;
            font-weight: 600;
            color: {t["text_subtle"]};
            margin-bottom: 6px;
            letter-spacing: 0.02em;
        }}
        .glass-kpi-value {{
            font-size: 1.40rem;
            font-weight: 720;
            letter-spacing: -0.025em;
            color: {t["text"]};
            font-variant-numeric: tabular-nums;
            line-height: 1.15;
        }}
        .glass-kpi-sub {{
            font-size: 0.77rem;
            color: {t["text_muted"]};
            margin-top: 5px;
        }}

        /* macOS segmented-pill styling for st.tabs */
        div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
            background: {t["seg_bg"]};
            border: 1px solid {t["glass_border_soft"]};
            border-radius: 13px;
            padding: 3px;
            gap: 3px;
            width: fit-content;
            margin-bottom: 12px;
        }}
        div[data-testid="stTabs"] button[role="tab"] {{
            border-radius: 10px !important;
            padding: 6px 14px !important;
            font-size: 0.83rem !important;
            font-weight: 560 !important;
            color: {t["text_muted"]} !important;
            background: transparent !important;
            border: none !important;
        }}
        div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
            background: {t["seg_active_bg"]} !important;
            color: {t["seg_active_fg"]} !important;
            font-weight: 640 !important;
            box-shadow: {t["glass_shadow_soft"]} !important;
        }}
        div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
        div[data-testid="stTabs"] [data-baseweb="tab-border"] {{
            display: none !important;
        }}

        /* Subtle callouts */
        .glass-callout {{
            border-radius: 14px;
            padding: 12px 15px;
            margin: 8px 0;
            backdrop-filter: blur(14px) saturate(165%);
            -webkit-backdrop-filter: blur(14px) saturate(165%);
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
            font-size: 0.85rem;
            font-weight: 680;
            color: {t["text"]};
            margin: 0 0 3px 0;
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .glass-callout-body {{
            font-size: 0.82rem;
            line-height: 1.48;
            color: {t["text_muted"]};
            margin: 0;
        }}

        /* Quiet muted footer caption */
        .app-footer {{
            font-size: 0.76rem;
            color: {t["text_subtle"]};
            text-align: center;
            margin-top: 22px;
            padding-top: 12px;
            border-top: 1px solid {t["glass_border_soft"]};
        }}

        /* Main-area buttons, expanders, dataframes */
        .stDownloadButton > button {{
            background: {t["btn_bg"]} !important;
            border: 1px solid {t["glass_border"]} !important;
            border-radius: 11px !important;
            color: {t["text"]} !important;
            font-weight: 580 !important;
            font-size: 0.83rem !important;
            box-shadow: {t["glass_shadow_soft"]} !important;
        }}
        .stDownloadButton > button:hover {{
            background: {t["btn_hover"]} !important;
        }}
        div[data-testid="stMainBlockContainer"] details {{
            background: {t["glass_bg"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            border: 1px solid {t["glass_border"]};
            border-radius: 16px;
            padding: 4px 14px;
            box-shadow: {t["glass_shadow_soft"]};
        }}
        div[data-testid="stDataFrame"] {{
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid {t["glass_border"]};
            background: {t["table_bg"]};
        }}

        .card-title {{
            font-size: 0.96rem;
            font-weight: 680;
            letter-spacing: -0.015em;
            color: {t["text"]};
            line-height: 1.3;
            margin: 0 0 3px 0;
        }}
        .card-sub {{
            font-size: 0.79rem;
            color: {t["text_subtle"]};
            line-height: 1.4;
            margin: 0 0 12px 0;
        }}
        .glass-icon {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str) -> None:
    """Render a compact, uncluttered macOS-style page header."""
    st.markdown(
        f"""
        <div class="page-header">
            <div class="page-title">{html.escape(title)}</div>
            <div class="page-subtitle">{html.escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, subtext: str = "") -> None:
    """Render a pure Liquid Glass KPI metric tile (no colored top accent bar)."""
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
    """Render a clean title + optional caption inside a Liquid Glass card."""
    sub_html = f"<div class='card-sub'>{html.escape(subtitle)}</div>" if subtitle else ""
    st.markdown(
        f"<div class='card-title'>{html.escape(title)}</div>{sub_html}",
        unsafe_allow_html=True,
    )


def render_callout(title: str, body_html: str, tone: str = "info") -> None:
    """Render a subtle Liquid Glass note with a custom SVG icon."""
    cls, icon_name = {
        "info": ("glass-callout glass-callout-info", "info_circle"),
        "success": ("glass-callout glass-callout-success", "check_circle"),
        "warn": ("glass-callout glass-callout-warn", "alert_circle"),
    }.get(tone, ("glass-callout glass-callout-info", "info_circle"))
    icon_markup = svg_icon(icon_name, size=15)
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="glass-callout-title">{icon_markup}<span>{html.escape(title)}</span></div>
            <div class="glass-callout-body">{body_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render a quiet single-line academic disclaimer footer."""
    st.markdown(
        "<div class='app-footer'>"
        "Estimates reflect historical wholesale/retail market prices (KHR/KG), not guaranteed future or farm-gate prices. "
        "Missing survey months are preserved as NaN with zero data leakage."
        "</div>",
        unsafe_allow_html=True,
    )
