"""Custom hand-crafted SF-Symbol-inspired SVG vector icons for the Streamlit glass UI."""

import base64

# All icons use a crisp 24x24 viewBox and inherit `currentColor` for seamless Light/Dark adaptation.
_ICON_PATHS: dict[str, str] = {
    "grain": (
        '<path d="M12 21V6"/>'
        '<path d="M12 10c-3.5-.3-5.8-2.6-5.8-6 3.4 0 5.7 2.3 5.8 6Z"/>'
        '<path d="M12 10c3.5-.3 5.8-2.6 5.8-6-3.4 0-5.7 2.3-5.8 6Z"/>'
        '<path d="M12 15.5c-3.3-.3-5.3-2.3-5.3-5.3 3.2.1 5.2 2.1 5.3 5.3Z"/>'
        '<path d="M12 15.5c3.3-.3 5.3-2.3 5.3-5.3-3.2.1-5.2 2.1-5.3 5.3Z"/>'
    ),
    "overview": (
        '<rect x="3.5" y="3.5" width="7" height="7" rx="2"/>'
        '<rect x="13.5" y="3.5" width="7" height="7" rx="2"/>'
        '<rect x="3.5" y="13.5" width="7" height="7" rx="2"/>'
        '<rect x="13.5" y="13.5" width="7" height="7" rx="2"/>'
    ),
    "trend": (
        '<path d="M4 19h16"/>'
        '<path d="M5 14.5l4.5-4.5 3.5 3L19 7"/>'
        '<path d="M15.5 7H19v3.5"/>'
    ),
    "diagnostics": (
        '<path d="M3 12h3.5l2.5-6 4 12 2.5-6H21"/>'
    ),
    "forecast": (
        '<path d="M4 18.5h16"/>'
        '<path d="M5 14l4-3.5 3 2"/>'
        '<path d="M12.5 12.2l2.2-2.2m1.8-1.8l2-2" stroke-dasharray="2 2"/>'
        '<circle cx="19" cy="5.7" r="1.6"/>'
    ),
    "compare": (
        '<path d="M12 4v16"/>'
        '<path d="M6 7h12"/>'
        '<path d="M6 7l-2.5 6.5a2.7 2.7 0 0 0 5 0L6 7Z"/>'
        '<path d="M18 7l-2.5 6.5a2.7 2.7 0 0 0 5 0L18 7Z"/>'
        '<path d="M8.5 20h7"/>'
    ),
    "guide": (
        '<path d="M6 4.5h9l3.5 3.5V19a1.5 1.5 0 0 1-1.5 1.5H6A1.5 1.5 0 0 1 4.5 19V6A1.5 1.5 0 0 1 6 4.5Z"/>'
        '<path d="M14.5 4.5V8H18"/>'
        '<path d="M8.5 12h7"/>'
        '<path d="M8.5 15.5h5"/>'
    ),
    "pin": (
        '<path d="M12 21s6.5-5.6 6.5-11A6.5 6.5 0 1 0 5.5 10c0 5.4 6.5 11 6.5 11Z"/>'
        '<circle cx="12" cy="10" r="2.2"/>'
    ),
    "sprout": (
        '<path d="M12 20v-8"/>'
        '<path d="M12 12c0-4.2 3.2-7 7.5-7 0 4.3-3 7-7.5 7Z"/>'
        '<path d="M12 14.5c0-3.2-2.4-5.5-6-5.5 0 3.3 2.3 5.5 6 5.5Z"/>'
    ),
    "tag": (
        '<path d="M4.5 12.2V5.5a1 1 0 0 1 1-1h6.7l7.3 7.3a1.5 1.5 0 0 1 0 2.1l-5.6 5.6a1.5 1.5 0 0 1-2.1 0L4.5 12.2Z"/>'
        '<circle cx="8.8" cy="8.8" r="1.2"/>'
    ),
    "calendar": (
        '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/>'
        '<path d="M8 3v4M16 3v4M3.5 9.5h17"/>'
        '<circle cx="9" cy="14" r="1"/>'
        '<circle cx="15" cy="14" r="1"/>'
    ),
    "check_circle": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M8.5 12.3l2.4 2.4 4.8-5.1"/>'
    ),
    "alert_circle": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M12 8.2v4.3"/>'
        '<circle cx="12" cy="15.8" r="0.7" fill="currentColor" stroke="none"/>'
    ),
    "info_circle": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M12 11.2v4.6"/>'
        '<circle cx="12" cy="8.2" r="0.7" fill="currentColor" stroke="none"/>'
    ),
    "download": (
        '<path d="M12 4.5v10.5"/>'
        '<path d="M7.5 11l4.5 4.5 4.5-4.5"/>'
        '<path d="M5 19.5h14"/>'
    ),
    "auto": (
        '<path d="M12 3.5l1.9 5.2L19 10.6l-5.1 1.9L12 17.7l-1.9-5.2L5 10.6l5.1-1.9L12 3.5Z"/>'
        '<path d="M18.5 16.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8.8-2.2Z"/>'
    ),
    "sliders": (
        '<path d="M4 7h10M18 7h2"/>'
        '<circle cx="16" cy="7" r="2"/>'
        '<path d="M4 12h4M12 12h8"/>'
        '<circle cx="10" cy="12" r="2"/>'
        '<path d="M4 17h12M20 17h0"/>'
        '<circle cx="18" cy="17" r="2"/>'
    ),
}


def svg_icon(name: str, size: int = 16, stroke_width: float = 1.9, extra_class: str = "") -> str:
    """Return a clean inline SVG icon string that inherits text color."""
    inner = _ICON_PATHS.get(name, _ICON_PATHS["info_circle"])
    cls = f"glass-icon {extra_class}".strip()
    return (
        f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{stroke_width}" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner}</svg>'
    )


def svg_data_uri(name: str, stroke_width: float = 1.9) -> str:
    """Return a base64-encoded SVG data URI suitable for cross-browser CSS mask-image icons."""
    inner = _ICON_PATHS.get(name, _ICON_PATHS["info_circle"])
    raw = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="#000" stroke-width="{stroke_width}" stroke-linecap="round" '
        f'stroke-linejoin="round">{inner}</svg>'
    )
    encoded = base64.b64encode(raw.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"
