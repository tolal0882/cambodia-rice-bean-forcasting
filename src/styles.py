"""iOS Liquid Glass / Frosted Glass theme system and HTML UI components for Streamlit."""

import html
import streamlit as st

from src.icons import svg_data_uri, svg_icon


def _theme_tokens(theme_mode: str) -> dict:
    """Return color, surface, border, and shadow tokens for the active glass theme."""
    if theme_mode == "Dark Liquid Glass":
        return {
            "bg": (
                "radial-gradient(900px 600px at 8% 10%, rgba(16, 185, 129, 0.22), transparent 60%),"
                "radial-gradient(850px 550px at 90% 12%, rgba(56, 189, 248, 0.20), transparent 62%),"
                "radial-gradient(800px 600px at 52% 95%, rgba(245, 158, 11, 0.14), transparent 60%),"
                "linear-gradient(155deg, #060a13 0%, #0b1322 48%, #071018 100%)"
            ),
            "sidebar_bg": "rgba(15, 23, 42, 0.46)",
            "card_bg": "rgba(255, 255, 255, 0.065)",
            "card_bg_strong": "rgba(255, 255, 255, 0.10)",
            "card_border": "rgba(255, 255, 255, 0.16)",
            "card_highlight": "rgba(255, 255, 255, 0.24)",
            "text": "#f8fafc",
            "text_muted": "#cbd5e1",
            "text_subtle": "#94a3b8",
            "shadow": "0 18px 42px rgba(0, 0, 0, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.22)",
            "shadow_soft": "0 10px 26px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.18)",
            "pill_bg": "rgba(255, 255, 255, 0.08)",
            "pill_hover": "rgba(255, 255, 255, 0.14)",
            "pill_active_bg": "linear-gradient(135deg, rgba(16, 185, 129, 0.36), rgba(56, 189, 248, 0.28))",
            "pill_active_border": "rgba(110, 231, 183, 0.55)",
            "input_bg": "rgba(15, 23, 42, 0.55)",
            "badge_bg": "rgba(16, 185, 129, 0.18)",
            "badge_border": "rgba(110, 231, 183, 0.40)",
            "badge_text": "#a7f3d0",
            "blur": "24px",
            "sat": "190%",
            "tone_info_bg": "rgba(56, 189, 248, 0.12)",
            "tone_info_border": "rgba(125, 211, 252, 0.35)",
            "tone_success_bg": "rgba(16, 185, 129, 0.12)",
            "tone_success_border": "rgba(110, 231, 183, 0.35)",
            "tone_warn_bg": "rgba(245, 158, 11, 0.13)",
            "tone_warn_border": "rgba(252, 211, 77, 0.38)",
        }

    # Default: Light Frosted Glass (crisp, airy, projector-friendly)
    return {
        "bg": (
            "radial-gradient(920px 620px at 6% 8%, rgba(167, 243, 208, 0.58), transparent 58%),"
            "radial-gradient(880px 580px at 94% 12%, rgba(186, 230, 253, 0.62), transparent 60%),"
            "radial-gradient(860px 620px at 50% 96%, rgba(254, 240, 138, 0.44), transparent 60%),"
            "linear-gradient(155deg, #f1f6f5 0%, #eef4fa 52%, #f6f4ee 100%)"
        ),
        "sidebar_bg": "rgba(255, 255, 255, 0.50)",
        "card_bg": "rgba(255, 255, 255, 0.52)",
        "card_bg_strong": "rgba(255, 255, 255, 0.72)",
        "card_border": "rgba(255, 255, 255, 0.78)",
        "card_highlight": "rgba(255, 255, 255, 0.92)",
        "text": "#0f172a",
        "text_muted": "#334155",
        "text_subtle": "#64748b",
        "shadow": "0 14px 36px rgba(15, 23, 42, 0.09), inset 0 1px 0 rgba(255, 255, 255, 0.90)",
        "shadow_soft": "0 8px 22px rgba(15, 23, 42, 0.07), inset 0 1px 0 rgba(255, 255, 255, 0.85)",
        "pill_bg": "rgba(255, 255, 255, 0.42)",
        "pill_hover": "rgba(255, 255, 255, 0.70)",
        "pill_active_bg": "linear-gradient(135deg, rgba(16, 185, 129, 0.24), rgba(14, 165, 233, 0.20))",
        "pill_active_border": "rgba(16, 185, 129, 0.48)",
        "input_bg": "rgba(255, 255, 255, 0.68)",
        "badge_bg": "rgba(16, 185, 129, 0.14)",
        "badge_border": "rgba(16, 185, 129, 0.34)",
        "badge_text": "#065f46",
        "blur": "22px",
        "sat": "180%",
        "tone_info_bg": "rgba(14, 165, 233, 0.10)",
        "tone_info_border": "rgba(14, 165, 233, 0.30)",
        "tone_success_bg": "rgba(16, 185, 129, 0.10)",
        "tone_success_border": "rgba(16, 185, 129, 0.30)",
        "tone_warn_bg": "rgba(245, 158, 11, 0.12)",
        "tone_warn_border": "rgba(217, 119, 6, 0.34)",
    }


def inject_glass_theme(theme_mode: str = "Light Frosted Glass") -> None:
    """Inject full iOS Liquid Glass / Frosted Glass CSS into the active Streamlit page."""
    t = _theme_tokens(theme_mode)
    is_dark = theme_mode == "Dark Liquid Glass"
    st.session_state["_active_theme_mode"] = theme_mode

    css = f"""
    <style>
        /* Ambient backdrop so frosted glass blur is genuinely visible */
        .stApp {{
            background: {t["bg"]};
            background-attachment: fixed;
            color: {t["text"]};
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Segoe UI", Roboto, sans-serif;
        }}

        /* Keep header translucent instead of opaque white/black bar */
        header[data-testid="stHeader"] {{
            background: transparent !important;
        }}

        /* Global typography hierarchy */
        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp p, .stApp label, .stApp span, .stApp li {{
            color: {t["text"]};
        }}
        .stApp .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1380px;
        }}

        /* Frosted glass Sidebar */
        section[data-testid="stSidebar"] {{
            background: {t["sidebar_bg"]} !important;
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            border-right: 1px solid {t["card_border"]};
            box-shadow: {t["shadow_soft"]};
        }}
        section[data-testid="stSidebar"] > div {{
            background: transparent !important;
        }}
        section[data-testid="stSidebar"] hr {{
            border-color: {t["card_border"]} !important;
            margin: 0.85rem 0;
        }}

        /* Glass brand card inside Sidebar */
        .glass-brand {{
            background: {t["card_bg_strong"]};
            border: 1px solid {t["card_border"]};
            border-radius: 18px;
            padding: 13px 14px;
            margin-bottom: 12px;
            box-shadow: {t["shadow_soft"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
        }}
        .glass-brand-row {{
            display: flex;
            align-items: center;
            gap: 11px;
        }}
        .glass-brand-icon {{
            width: 38px;
            height: 38px;
            border-radius: 12px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            background: linear-gradient(135deg, #10b981, #0ea5e9);
            color: #ffffff;
            box-shadow: 0 6px 16px rgba(16, 185, 129, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.45);
        }}
        .glass-brand-icon svg {{
            color: #ffffff !important;
            stroke: #ffffff !important;
        }}
        .glass-brand-title {{
            font-size: 1.02rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {t["text"]};
            margin: 0;
            line-height: 1.2;
        }}
        .glass-brand-sub {{
            font-size: 0.76rem;
            color: {t["text_subtle"]};
            margin: 2px 0 0 0;
        }}
        .glass-icon {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            vertical-align: middle;
        }}

        /* iOS pill navigation styling for sidebar radio group */
        section[data-testid="stSidebar"] div[role="radiogroup"] {{
            gap: 6px;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label {{
            background: {t["pill_bg"]};
            border: 1px solid {t["card_border"]};
            border-radius: 14px !important;
            padding: 9px 12px !important;
            margin: 0 !important;
            display: flex !important;
            align-items: center !important;
            gap: 9px !important;
            transition: all 0.2s ease;
            box-shadow: inset 0 1px 0 {t["card_highlight"]};
            width: 100%;
            cursor: pointer;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label::before {{
            content: "";
            display: inline-block;
            width: 16px;
            height: 16px;
            flex-shrink: 0;
            background-color: {t["text_muted"]};
            -webkit-mask-repeat: no-repeat;
            mask-repeat: no-repeat;
            -webkit-mask-position: center;
            mask-position: center;
            -webkit-mask-size: contain;
            mask-size: contain;
            transition: background-color 0.2s ease;
        }}
        /* Scoped Navigation icons (pages 1–6) */
        .st-key-active_page div[role="radiogroup"] label:nth-of-type(1)::before {{
            -webkit-mask-image: url("{svg_data_uri('overview')}");
            mask-image: url("{svg_data_uri('overview')}");
        }}
        .st-key-active_page div[role="radiogroup"] label:nth-of-type(2)::before {{
            -webkit-mask-image: url("{svg_data_uri('trend')}");
            mask-image: url("{svg_data_uri('trend')}");
        }}
        .st-key-active_page div[role="radiogroup"] label:nth-of-type(3)::before {{
            -webkit-mask-image: url("{svg_data_uri('diagnostics')}");
            mask-image: url("{svg_data_uri('diagnostics')}");
        }}
        .st-key-active_page div[role="radiogroup"] label:nth-of-type(4)::before {{
            -webkit-mask-image: url("{svg_data_uri('forecast')}");
            mask-image: url("{svg_data_uri('forecast')}");
        }}
        .st-key-active_page div[role="radiogroup"] label:nth-of-type(5)::before {{
            -webkit-mask-image: url("{svg_data_uri('compare')}");
            mask-image: url("{svg_data_uri('compare')}");
        }}
        .st-key-active_page div[role="radiogroup"] label:nth-of-type(6)::before {{
            -webkit-mask-image: url("{svg_data_uri('guide')}");
            mask-image: url("{svg_data_uri('guide')}");
        }}
        /* Scoped ARIMA Mode icons */
        .st-key-arima_mode div[role="radiogroup"] label:nth-of-type(1)::before {{
            -webkit-mask-image: url("{svg_data_uri('auto')}");
            mask-image: url("{svg_data_uri('auto')}");
        }}
        .st-key-arima_mode div[role="radiogroup"] label:nth-of-type(2)::before {{
            -webkit-mask-image: url("{svg_data_uri('sliders')}");
            mask-image: url("{svg_data_uri('sliders')}");
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
            background: {t["pill_hover"]};
            transform: translateX(2px);
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
            background: {t["pill_active_bg"]};
            border-color: {t["pill_active_border"]};
            box-shadow: 0 6px 18px rgba(16, 185, 129, 0.16), inset 0 1px 0 {t["card_highlight"]};
            font-weight: 600;
        }}
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked)::before {{
            background-color: {t["text"]};
        }}
        /* Hide default circular radio dots for clean iOS tab look */
        section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {{
            display: none !important;
        }}

        /* Sidebar section label */
        .sidebar-section-label {{
            font-size: 0.70rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: {t["text_subtle"]};
            margin: 10px 2px 6px 2px;
        }}

        /* Style bordered containers as Liquid Glass cards */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {t["card_bg"]} !important;
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            border: 1px solid {t["card_border"]} !important;
            border-radius: 22px !important;
            box-shadow: {t["shadow"]};
            padding: 16px 18px !important;
        }}

        /* Hero glass header */
        .glass-hero {{
            background: {t["card_bg_strong"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            border: 1px solid {t["card_border"]};
            border-radius: 24px;
            padding: 20px 24px;
            margin-bottom: 18px;
            box-shadow: {t["shadow"]};
        }}
        .glass-hero-title {{
            font-size: 1.65rem;
            font-weight: 750;
            letter-spacing: -0.025em;
            line-height: 1.2;
            color: {t["text"]};
            margin: 0 0 6px 0;
        }}
        .glass-hero-sub {{
            font-size: 0.94rem;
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
            gap: 5px;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            background: {t["badge_bg"]};
            border: 1px solid {t["badge_border"]};
            color: {t["badge_text"]};
            box-shadow: inset 0 1px 0 {t["card_highlight"]};
        }}
        .glass-badge-neutral {{
            background: {t["pill_bg"]};
            border: 1px solid {t["card_border"]};
            color: {t["text_muted"]};
        }}

        /* Glass KPI metric card */
        .glass-kpi {{
            background: {t["card_bg_strong"]};
            backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            -webkit-backdrop-filter: blur({t["blur"]}) saturate({t["sat"]});
            border: 1px solid {t["card_border"]};
            border-radius: 20px;
            padding: 15px 17px;
            box-shadow: {t["shadow_soft"]};
            height: 100%;
            position: relative;
            overflow: hidden;
        }}
        .glass-kpi-bar {{
            position: absolute;
            top: 0;
            left: 16px;
            right: 16px;
            height: 3px;
            border-radius: 0 0 4px 4px;
            opacity: 0.85;
        }}
        .glass-kpi-label {{
            font-size: 0.74rem;
            font-weight: 650;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {t["text_subtle"]};
            margin-bottom: 6px;
        }}
        .glass-kpi-value {{
            font-size: 1.42rem;
            font-weight: 760;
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

        /* Glass callout card */
        .glass-callout {{
            border-radius: 18px;
            padding: 14px 18px;
            margin: 10px 0;
            backdrop-filter: blur(18px) saturate({t["sat"]});
            -webkit-backdrop-filter: blur(18px) saturate({t["sat"]});
            box-shadow: {t["shadow_soft"]};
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
            font-size: 0.90rem;
            font-weight: 700;
            color: {t["text"]};
            margin: 0 0 4px 0;
        }}
        .glass-callout-body {{
            font-size: 0.85rem;
            line-height: 1.5;
            color: {t["text_muted"]};
            margin: 0;
        }}

        /* Soft frosted styling for selectboxes & buttons */
        div[data-baseweb="select"] > div {{
            background: {t["input_bg"]} !important;
            border: 1px solid {t["card_border"]} !important;
            border-radius: 12px !important;
            color: {t["text"]} !important;
            backdrop-filter: blur(14px);
        }}
        div[data-baseweb="select"] span, div[data-baseweb="select"] input {{
            color: {t["text"]} !important;
        }}
        .stButton > button, .stDownloadButton > button {{
            background: {t["pill_active_bg"]} !important;
            border: 1px solid {t["pill_active_border"]} !important;
            border-radius: 14px !important;
            color: {t["text"]} !important;
            font-weight: 600 !important;
            backdrop-filter: blur(16px);
            box-shadow: {t["shadow_soft"]};
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .stButton > button:hover, .stDownloadButton > button:hover {{
            transform: translateY(-1px);
            box-shadow: 0 10px 24px rgba(16, 185, 129, 0.22);
        }}

        /* Soft rounded corners for Streamlit dataframes */
        div[data-testid="stDataFrame"] {{
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid {t["card_border"]};
            {"background: rgba(15, 23, 42, 0.45);" if is_dark else "background: rgba(255, 255, 255, 0.55);"}
        }}

        /* Section sub-heading inside glass cards */
        .card-title {{
            font-size: 1.02rem;
            font-weight: 700;
            letter-spacing: -0.015em;
            color: {t["text"]};
            margin: 0 0 2px 0;
        }}
        .card-sub {{
            font-size: 0.81rem;
            color: {t["text_subtle"]};
            margin: 0 0 10px 0;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_hero_header(title: str, subtitle: str, badges: list[tuple] | None = None) -> None:
    """Render an iOS Liquid Glass hero header with optional custom-SVG pill badges."""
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


def render_kpi_card(label: str, value: str, subtext: str = "", accent: str = "#10b981") -> None:
    """Render a frosted glass KPI metric card."""
    sub_html = f"<div class='glass-kpi-sub'>{html.escape(subtext)}</div>" if subtext else ""
    st.markdown(
        f"""
        <div class="glass-kpi">
            <div class="glass-kpi-bar" style="background: {html.escape(accent)};"></div>
            <div class="glass-kpi-label">{html.escape(label)}</div>
            <div class="glass-kpi-value">{html.escape(value)}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_card_header(title: str, subtitle: str = "") -> None:
    """Render a clean title + subtle caption inside a glass card."""
    sub_html = f"<div class='card-sub'>{html.escape(subtitle)}</div>" if subtitle else ""
    st.markdown(
        f"<div class='card-title'>{html.escape(title)}</div>{sub_html}",
        unsafe_allow_html=True,
    )


def render_callout(title: str, body_html: str, tone: str = "info") -> None:
    """Render a frosted glass callout box with a custom SVG icon (tone: 'info', 'success', or 'warn')."""
    cls, icon_name = {
        "info": ("glass-callout glass-callout-info", "info_circle"),
        "success": ("glass-callout glass-callout-success", "check_circle"),
        "warn": ("glass-callout glass-callout-warn", "alert_circle"),
    }.get(tone, ("glass-callout glass-callout-info", "info_circle"))
    icon_markup = svg_icon(icon_name, size=16)
    st.markdown(
        f"""
        <div class="{cls}">
            <div class="glass-callout-title" style="display:flex; align-items:center; gap:7px;">{icon_markup}<span>{html.escape(title)}</span></div>
            <div class="glass-callout-body">{body_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
