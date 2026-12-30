"""macOS-inspired Liquid Glass theme system and clean HTML UI components for Streamlit."""

import html
import streamlit as st

from src.icons import svg_icon


def _theme_tokens(theme_mode: str) -> dict:
    """Return calm monochrome studio backdrop + see-through optical Liquid Glass tokens."""
    if theme_mode == "Dark Liquid Glass":
        return {
            "bg_base": "#0b0e14",
            "bg_image": (
                "radial-gradient(ellipse 80% 45% at 50% -10%, rgba(203, 213, 225, 0.14), transparent 72%),"
                "radial-gradient(rgba(255, 255, 255, 0.055) 1px, transparent 1px),"
                "linear-gradient(180deg, #0a0d12 0%, #111620 55%, #0c1017 100%)"
            ),
            "bg_size": "100% 100%, 26px 26px, 100% 100%",
            "sidebar_bg": (
                "linear-gradient(160deg, rgba(255, 255, 255, 0.08) 0%, "
                "rgba(255, 255, 255, 0.025) 48%, rgba(255, 255, 255, 0.055) 100%)"
            ),
            "glass_bg": (
                "linear-gradient(135deg, rgba(255, 255, 255, 0.13) 0%, "
                "rgba(255, 255, 255, 0.04) 45%, rgba(255, 255, 255, 0.02) 72%, rgba(255, 255, 255, 0.09) 100%)"
            ),
            "glass_bg_clear": (
                "linear-gradient(135deg, rgba(255, 255, 255, 0.16) 0%, "
                "rgba(255, 255, 255, 0.05) 48%, rgba(255, 255, 255, 0.10) 100%)"
            ),
            "glass_border": "rgba(255, 255, 255, 0.22)",
            "glass_border_soft": "rgba(255, 255, 255, 0.14)",
            "glass_shadow": (
                "0 14px 36px rgba(0, 0, 0, 0.34), "
                "inset 0 1.5px 1px rgba(255, 255, 255, 0.26), "
                "inset 0 -1px 1px rgba(255, 255, 255, 0.06)"
            ),
            "glass_shadow_soft": (
                "0 8px 22px rgba(0, 0, 0, 0.24), "
                "inset 0 1px 0 rgba(255, 255, 255, 0.22), "
                "inset 0 -1px 0 rgba(255, 255, 255, 0.05)"
            ),
            "text": "#f8fafc",
            "text_muted": "#cbd5e1",
            "text_subtle": "#94a3b8",
            "btn_bg": "rgba(255, 255, 255, 0.045)",
            "btn_hover": "rgba(255, 255, 255, 0.11)",
            "btn_active_bg": "linear-gradient(135deg, rgba(255, 255, 255, 0.24), rgba(255, 255, 255, 0.12))",
            "btn_active_border": "rgba(255, 255, 255, 0.42)",
            "btn_active_shadow": "0 6px 18px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.45)",
            "input_bg": "rgba(255, 255, 255, 0.07)",
            "badge_bg": "rgba(255, 255, 255, 0.10)",
            "badge_border": "rgba(255, 255, 255, 0.24)",
            "badge_accent_bg": "rgba(255, 255, 255, 0.18)",
            "badge_accent_border": "rgba(255, 255, 255, 0.36)",
            "badge_text": "#f8fafc",
            "blur": "12px",
            "sat": "165%",
            "bright": "1.08",
            "tone_info_bg": "rgba(255, 255, 255, 0.065)",
            "tone_info_border": "rgba(255, 255, 255, 0.20)",
            "tone_success_bg": "rgba(16, 185, 129, 0.10)",
            "tone_success_border": "rgba(110, 231, 183, 0.30)",
            "tone_warn_bg": "rgba(245, 158, 11, 0.10)",
            "tone_warn_border": "rgba(252, 211, 77, 0.30)",
            "table_bg": "rgba(255, 255, 255, 0.04)",
            "brand_icon_bg": "linear-gradient(135deg, rgba(255,255,255,0.28), rgba(255,255,255,0.10))",
            "brand_icon_fg": "#ffffff",
        }

    # Default: Light Liquid Glass (clean monochrome platinum studio + crisp see-through glass)
    return {
        "bg_base": "#eaedf2",
        "bg_image": (
            "radial-gradient(ellipse 85% 48% at 50% -10%, rgba(255, 255, 255, 0.96), transparent 72%),"
            "radial-gradient(rgba(15, 23, 42, 0.065) 1px, transparent 1px),"
            "linear-gradient(180deg, #eef2f6 0%, #e4eaf1 52%, #edf1f6 100%)"
        ),
        "bg_size": "100% 100%, 24px 24px, 100% 100%",
        "sidebar_bg": (
            "linear-gradient(160deg, rgba(255, 255, 255, 0.42) 0%, "
            "rgba(255, 255, 255, 0.16) 50%, rgba(255, 255, 255, 0.28) 100%)"
        ),
        "glass_bg": (
            "linear-gradient(135deg, rgba(255, 255, 255, 0.46) 0%, "
            "rgba(255, 255, 255, 0.16) 42%, rgba(255, 255, 255, 0.08) 70%, rgba(255, 255, 255, 0.28) 100%)"
        ),
        "glass_bg_clear": (
            "linear-gradient(135deg, rgba(255, 255, 255, 0.56) 0%, "
            "rgba(255, 255, 255, 0.22) 50%, rgba(255, 255, 255, 0.36) 100%)"
        ),
        "glass_border": "rgba(255, 255, 255, 0.84)",
        "glass_border_soft": "rgba(15, 23, 42, 0.08)",
        "glass_shadow": (
            "0 12px 30px rgba(15, 23, 42, 0.08), "
            "inset 0 1.5px 1px rgba(255, 255, 255, 0.92), "
            "inset 0 -1px 1px rgba(15, 23, 42, 0.04)"
        ),
        "glass_shadow_soft": (
            "0 7px 20px rgba(15, 23, 42, 0.06), "
            "inset 0 1px 0 rgba(255, 255, 255, 0.88), "
            "inset 0 -1px 0 rgba(15, 23, 42, 0.03)"
        ),
        "text": "#0f172a",
        "text_muted": "#334155",
        "text_subtle": "#64748b",
        "btn_bg": "rgba(255, 255, 255, 0.26)",
        "btn_hover": "rgba(255, 255, 255, 0.56)",
        "btn_active_bg": "linear-gradient(135deg, rgba(255, 255, 255, 0.92), rgba(255, 255, 255, 0.62))",
        "btn_active_border": "rgba(255, 255, 255, 0.96)",
        "btn_active_shadow": "0 6px 16px rgba(15, 23, 42, 0.10), inset 0 1px 0 rgba(255, 255, 255, 1)",
        "input_bg": "rgba(255, 255, 255, 0.42)",
        "badge_bg": "rgba(255, 255, 255, 0.36)",
        "badge_border": "rgba(255, 255, 255, 0.78)",
        "badge_accent_bg": "rgba(15, 23, 42, 0.08)",
        "badge_accent_border": "rgba(15, 23, 42, 0.14)",
        "badge_text": "#0f172a",
        "blur": "12px",
        "sat": "165%",
        "bright": "1.03",
        "tone_info_bg": "rgba(255, 255, 255, 0.32)",
        "tone_info_border": "rgba(255, 255, 255, 0.76)",
        "tone_success_bg": "rgba(16, 185, 129, 0.08)",
        "tone_success_border": "rgba(16, 185, 129, 0.26)",
        "tone_warn_bg": "rgba(245, 158, 11, 0.09)",
        "tone_warn_border": "rgba(217, 119, 6, 0.26)",
        "table_bg": "rgba(255, 255, 255, 0.28)",
        "brand_icon_bg": "linear-gradient(135deg, rgba(255,255,255,0.88), rgba(255,255,255,0.48))",
        "brand_icon_fg": "#0f172a",
    }


def inject_glass_theme(theme_mode: str = "Light Liquid Glass") -> None:
    """Inject calm macOS Liquid Glass CSS into the active Streamlit page."""
    t = _theme_tokens(theme_mode)
    st.session_state["_active_theme_mode"] = theme_mode

    css = f"""
    <style>
        /* Calm monochrome studio backdrop so liquid glass transparency stays crisp and clean */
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

        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp p, .stApp label, .stApp span, .stApp li {{
            color: {t["text"]};
        }}
        .stApp .block-container {{
            padding-top: 1.05rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }}

        /* See-through macOS Liquid Glass Sidebar */
        section[data-testid="stSidebar"] {{
            background: {t["sidebar_bg"]} !important;
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border-right: 1px solid {t["glass_border"]};
            box-shadow: {t["glass_shadow_soft"]};
        }}
        section[data-testid="stSidebar"] > div {{
            background: transparent !important;
        }}
        section[data-testid="stSidebar"] hr {{
            border-color: {t["glass_border_soft"]} !important;
            margin: 0.75rem 0;
        }}

        /* Sidebar brand tile */
        .glass-brand {{
            background: {t["glass_bg_clear"]};
            border: 1px solid {t["glass_border"]};
            border-radius: 18px;
            padding: 12px 13px;
            margin-bottom: 10px;
            box-shadow: {t["glass_shadow_soft"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
        }}
        .glass-brand-row {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .glass-brand-icon {{
            width: 34px;
            height: 34px;
            border-radius: 11px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            background: {t["brand_icon_bg"]};
            border: 1px solid {t["glass_border"]};
            color: {t["brand_icon_fg"]};
            box-shadow: {t["glass_shadow_soft"]};
        }}
        .glass-brand-title {{
            font-size: 0.98rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {t["text"]};
            margin: 0;
            line-height: 1.2;
        }}
        .glass-brand-sub {{
            font-size: 0.74rem;
            color: {t["text_subtle"]};
            margin: 1px 0 0 0;
        }}
        .glass-icon {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            vertical-align: middle;
        }}

        .sidebar-section-label {{
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: {t["text_subtle"]};
            margin: 8px 2px 5px 2px;
        }}

        /* Liquid Glass Cards (bordered containers) */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {t["glass_bg"]} !important;
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border: 1px solid {t["glass_border"]} !important;
            border-radius: 22px !important;
            box-shadow: {t["glass_shadow"]};
            padding: 15px 18px !important;
        }}

        /* Floating macOS Liquid Glass Top Navigation Bar */
        .st-key-liquid_topbar {{
            border-radius: 999px !important;
            padding: 7px 14px !important;
            margin-bottom: 14px !important;
            background: {t["glass_bg_clear"]} !important;
            box-shadow: {t["glass_shadow"]} !important;
        }}
        .st-key-liquid_topbar [data-testid="stHorizontalBlock"] {{
            align-items: center !important;
            gap: 0.35rem !important;
        }}
        .topbar-brand {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            font-size: 0.88rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {t["text"]};
            white-space: nowrap;
            padding: 2px 6px;
        }}
        .st-key-liquid_topbar .stButton > button {{
            border-radius: 999px !important;
            padding: 0.32rem 0.65rem !important;
            min-height: 36px !important;
            font-size: 0.81rem !important;
            font-weight: 600 !important;
            white-space: nowrap !important;
        }}

        /* Sidebar Navigation & ARIMA Mode Buttons */
        section[data-testid="stSidebar"] .stButton > button {{
            border-radius: 13px !important;
            padding: 0.44rem 0.72rem !important;
            min-height: 38px !important;
            font-size: 0.84rem !important;
            font-weight: 560 !important;
            justify-content: flex-start !important;
            margin-bottom: 1px !important;
        }}
        section[data-testid="stSidebar"] .stButton > button > div {{
            justify-content: flex-start !important;
            width: 100% !important;
        }}

        /* Shared Liquid Glass button states (secondary = transparent, primary = luminous specular pill) */
        .stButton > button[kind="secondary"],
        .stDownloadButton > button {{
            background: {t["btn_bg"]} !important;
            border: 1px solid {t["glass_border_soft"]} !important;
            color: {t["text_muted"]} !important;
            backdrop-filter: blur(10px) saturate({t["sat"]});
            -webkit-backdrop-filter: blur(10px) saturate({t["sat"]});
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.25) !important;
            transition: all 0.16s ease !important;
        }}
        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button:hover {{
            background: {t["btn_hover"]} !important;
            border-color: {t["glass_border"]} !important;
            color: {t["text"]} !important;
            transform: translateY(-1px);
        }}
        .stButton > button[kind="primary"] {{
            background: {t["btn_active_bg"]} !important;
            border: 1px solid {t["btn_active_border"]} !important;
            color: {t["text"]} !important;
            font-weight: 660 !important;
            box-shadow: {t["btn_active_shadow"]} !important;
            backdrop-filter: blur(14px) saturate(180%);
            -webkit-backdrop-filter: blur(14px) saturate(180%);
        }}
        .stButton > button[kind="primary"] span,
        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] svg {{
            color: {t["text"]} !important;
            fill: {t["text"]} !important;
        }}
        .stDownloadButton > button {{
            border-radius: 14px !important;
            color: {t["text"]} !important;
            font-weight: 600 !important;
        }}

        /* Hero Liquid Glass header */
        .glass-hero {{
            background: {t["glass_bg_clear"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border: 1px solid {t["glass_border"]};
            border-radius: 24px;
            padding: 20px 24px;
            margin-bottom: 16px;
            box-shadow: {t["glass_shadow"]};
        }}
        .glass-hero-title {{
            font-size: 1.58rem;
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
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35);
            backdrop-filter: blur(8px);
        }}
        .glass-badge-neutral {{
            background: {t["badge_bg"]};
            border: 1px solid {t["badge_border"]};
            color: {t["text_muted"]};
        }}

        /* Pure Liquid Glass KPI metric card (NO colored top line) */
        .glass-kpi {{
            background: {t["glass_bg"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]}) brightness({t["bright"]});
            border: 1px solid {t["glass_border"]};
            border-radius: 20px;
            padding: 16px 18px;
            box-shadow: {t["glass_shadow"]};
            height: 100%;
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

        /* Liquid Glass callout card */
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

        /* Selectboxes & dataframes matching glass surface */
        div[data-baseweb="select"] > div {{
            background: {t["input_bg"]} !important;
            border: 1px solid {t["glass_border"]} !important;
            border-radius: 12px !important;
            color: {t["text"]} !important;
            backdrop-filter: blur(10px);
        }}
        div[data-baseweb="select"] span, div[data-baseweb="select"] input {{
            color: {t["text"]} !important;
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
    """Render a macOS Liquid Glass hero header with custom SVG pill badges."""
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
    """Render a pure Liquid Glass KPI metric card with no colored top accent line."""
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
