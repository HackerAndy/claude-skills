"""Built-in pictograms: simple filled silhouettes on a 24x24 grid, drawn for this kit.

Each icon is one path filled with the even-odd rule, so inner shapes become holes
(a window in a car, a check mark in a circle). Keep them recognizable real-world
objects: research on pictographs (Haroz et al. 2015, Borkin et al. 2015) found
that icons of recognizable things help people remember data, while decoration
that encodes nothing hurts.
"""

def _circle(cx, cy, r):
    return f"M{cx - r} {cy}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"


ICONS = {
    # people
    "person": _circle(12, 6, 4) + "M4 22v-4c0-3.3 3.6-6 8-6s8 2.7 8 6v4z",
    "people": _circle(9, 6.5, 3.5) + "M2 21v-3c0-2.8 3.1-5 7-5s7 2.2 7 5v3z"
              + _circle(17, 7, 3) + "M17.5 12.5c2.8.3 4.5 2.2 4.5 4.5v4h-4.5v-3.5c0-2-.8-3.6-2.2-4.8z",
    "child": _circle(12, 9.5, 3) + "M8 7.5c0-3 1.8-5 4-5s4 2 4 5zM7 22v-3.5c0-2.5 2.2-4.5 5-4.5s5 2 5 4.5V22z",
    # money and business
    "money": "M2 6h20v12H2z" + _circle(12, 12, 3.5) + "M4.5 8.5h2v2h-2zM17.5 13.5h2v2h-2z",
    "coin": _circle(12, 12, 10) + _circle(12, 12, 7.5) + _circle(12, 12, 5),
    "cart": "M1 3h4.2l.7 3H22l-2.4 9H8.3L6.1 5H1z" + _circle(9, 19.5, 2) + _circle(18, 19.5, 2),
    "box": "M3 7l9-4 9 4v10l-9 4-9-4zM12 10.6L5 7.6v8.3l7 3.1z",
    "building": "M4 2h12v20H4zM16 8h4v14h-4zM7 5h2v2H7zM11 5h2v2h-2zM7 9h2v2H7zM11 9h2v2h-2z",
    "bank": "M12 2L2 7v2h20V7zM4 10h3v8H4zM10.5 10h3v8h-3zM17 10h3v8h-3zM2 19h20v3H2z",
    "card": "M2 5h20v14H2zM2 8h20v3H2zM5 14h5v2H5z"
                "M7 13h2v2H7zM11 13h2v2h-2zM8.5 18h3v4h-3z",
    "factory": "M2 21V10l6 4v-4l6 4v-4l6 4V3h2v18z",
    "fridge": "M5 2h14v20H5zM7 4v5h10V4zM7 11v9h10v-9zM8.5 5.5H10v2H8.5zM8.5 12.5H10v3H8.5z",
    "home": "M12 3l10 9h-3v9h-5v-6h-4v6H5v-9H2z",
    "doc": "M5 2h9l5 5v15H5zM14 3.5V7h3.5zM8 11h8v1.5H8zM8 14.5h8V16H8zM8 18h5v1.5H8z",
    "chart-up": "M3 3h2v16h16v2H3zM7 15l4-5 3 3 5-6 1.5 1.3-6.4 7.5-3-3-2.6 3.4z",
    "chart-down": "M3 3h2v16h16v2H3zM7 7l4 5 3-3 5 6 1.5-1.3-6.4-7.5-3 3L8.6 5.8z",
    "target": _circle(12, 12, 10) + _circle(12, 12, 7) + _circle(12, 12, 4) + _circle(12, 12, 1.5),
    "flag": "M4 2h2v20H4zM6 3h14l-3 4.5L20 12H6z",
    "star": "M12 2l3 6.5 7 .8-5.2 4.8 1.4 7L12 17.6l-6.2 3.5 1.4-7L2 9.3l7-.8z",
    "rocket": "M12 1c4 3 6 7 6 11l3 4v4l-4-2H7l-4 2v-4l3-4c0-4 2-8 6-11z" + _circle(12, 9.5, 2),
    # time
    "clock": _circle(12, 12, 10) + _circle(12, 12, 8) + "M11 6h2v6.2l4 2.4-1 1.7-5-3z",
    "calendar": "M3 5h18v16H3zM5 10h14v9H5zM7 2h2v3H7zM15 2h2v3h-2zM7 12h4v4H7z",
    "hourglass": "M5 2h14v2h-1v3l-4.5 5 4.5 5v3h1v2H5v-2h1v-3l4.5-5L6 7V4H5z",
    # transport
    "car": "M5 5h14l2.5 6H22v6H2v-6h.5zM7 7l-1.6 4h13.2L17 7z" + _circle(7, 18, 2.5) + _circle(17, 18, 2.5),
    "truck": "M1 5h13v10H1zM15 8h4.5l3.5 4v3h-8z" + _circle(6, 18, 2.5) + _circle(18, 18, 2.5),
    "plane": "M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z",
    "ship": "M3 14h18l-3 6H6zM6 8h12v5H6zM10 4h4v3h-4z",
    # tech
    "laptop": "M4 4h16v11H4zM6 6v7h12V6zM1 17h22l-1.5 3h-19z",
    "phone": "M7 1h10a2 2 0 0 1 2 2v18a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2zM7 4v14h10V4zM11 19.5h2v2h-2z",
    "server": "M3 3h18v7H3zM3 14h18v7H3zM6 6h2v1.5H6zM6 17h2v1.5H6z",
    "chip": "M7 7h10v10H7zM9.5 9.5v5h5v-5zM9 2h1.5v4H9zM13.5 2H15v4h-1.5zM9 18h1.5v4H9zM13.5 18H15v4h-1.5z"
            "M2 9h4v1.5H2zM2 13.5h4V15H2zM18 9h4v1.5h-4zM18 13.5h4V15h-4z",
    "cloud": "M7 19a5 5 0 0 1-.6-10A6 6 0 0 1 18 8a4.5 4.5 0 0 1 0 11z",
    "bug": "M8 5a4 4 0 0 1 8 0zM6 7h12v8a6 6 0 0 1-12 0zM11.2 8h1.6v12h-1.6z"
           "M2 9h4v1.5H2zM18 9h4v1.5h-4zM2 14h4v1.5H2zM18 14h4v1.5h-4z",
    "lock": "M5 10h14v12H5zM8 10V7a4 4 0 0 1 8 0v3h-2V7a2 2 0 0 0-4 0v3zM11 14h2v4h-2z",
    "shield": "M12 2l9 3.5V11c0 5.5-3.8 9.6-9 11-5.2-1.4-9-5.5-9-11V5.5z",
    "wrench": "M21 7a5 5 0 0 1-6.6 4.7L6 20.1a2 2 0 0 1-2.8-2.8l8.4-8.4A5 5 0 0 1 17 2.1L14 5l1 4 4 1z",
    "mail": "M2 5h20v14H2zM4 7.5v.6l8 5.5 8-5.5v-.6l-8 5z",
    "chat": "M3 3h18v13H9l-5 4v-4H3z",
    "battery": "M2 7h18v10H2zM20 10h2v4h-2zM4 9v6h3V9z",
    # health and nature
    "heart": "M12 21l-1.5-1.4C5 14.7 2 12 2 8.5 2 5.6 4.3 3.5 7 3.5c1.9 0 3.8 1 5 2.5"
             " 1.2-1.5 3.1-2.5 5-2.5 2.7 0 5 2.1 5 5 0 3.5-3 6.2-8.5 11.1z",
    "pill": "M8.5 3.5a5 5 0 0 1 7 0l5 5a5 5 0 0 1-7 7l-5-5a5 5 0 0 1 0-7zM9.9 13.9l4-4-4.4-4.4a2.8 2.8 0 0 0-4 4z",
    "bed": "M2 4h2v9h18v7h-2v-3H4v3H2z" + _circle(7, 10, 2.5) + "M11 8h8a3 3 0 0 1 3 3v1H11z",
    "leaf": "M20 3C9 3 4 8 4 15c0 2 .5 4 1 5l1.5-1.2C7 15 10 11 15 8c-4 3.5-6.5 7-7.5 11 1.3.6 2.8 1 4.5 1"
            "C18 20 21 14 20 3z",
    "tree": "M12 2l7 9h-3l4 6h-7v5h-2v-5H4l4-6H5z",
    "drop": "M12 2s7 8 7 13a7 7 0 1 1-14 0c0-5 7-13 7-13z",
    "bolt": "M13 2L4 14h7l-1 8 9-12h-7z",
    "sun": _circle(12, 12, 4.5) + "M11 1h2v4h-2zM11 19h2v4h-2zM1 11h4v2H1zM19 11h4v2h-4z"
           "M4.2 5.6l1.4-1.4 2.8 2.8-1.4 1.4zM15.6 17l1.4-1.4 2.8 2.8-1.4 1.4z"
           "M4.2 18.4l2.8-2.8 1.4 1.4-2.8 2.8zM15.6 7l2.8-2.8 1.4 1.4-2.8 2.8z",
    "globe": _circle(12, 12, 10) + "M12 3.5c-2 2.3-3 5.2-3 8.5s1 6.2 3 8.5c2-2.3 3-5.2 3-8.5s-1-6.2-3-8.5z",
    "food": "M5 2h1.5v6H8V2h1.5v6H11V2h1.5v7a3 3 0 0 1-2.5 3v10H8V12a3 3 0 0 1-2.5-3zM17 2c2 1 3 4 3 8h-2v12h-2V2.3z",
    "book": "M3 4h7a3 3 0 0 1 2 1 3 3 0 0 1 2-1h7v15h-7a2 2 0 0 0-2 1 2 2 0 0 0-2-1H3z"
            "M11 7a2 2 0 0 0-1.5-.5H5v10h4.5a3 3 0 0 1 1.5.4zM13 7v9.9a3 3 0 0 1 1.5-.4H19v-10h-4.5A2 2 0 0 0 13 7z",
    "school": "M12 3L1 9l11 6 9-4.9V17h2V9zM5 13.2V17c0 1.7 3.1 3 7 3s7-1.3 7-3v-3.8L12 17z",
    # status
    "check": _circle(12, 12, 10) + "M10.5 16.5L6 12l1.6-1.6 2.9 2.9 6-6 1.6 1.6z",
    "cross": _circle(12, 12, 10) + "M8.2 6.8L12 10.6l3.8-3.8 1.4 1.4-3.8 3.8 3.8 3.8-1.4 1.4-3.8-3.8"
             "-3.8 3.8-1.4-1.4 3.8-3.8-3.8-3.8z",
    "warning": "M12 2L23 21H1zM11 9h2v6h-2zM11 16.5h2v2h-2z",
    "info": _circle(12, 12, 10) + "M11 10h2v7h-2zM11 6.5h2v2h-2z",
    # plain marks, for generic counts
    "dot": _circle(12, 12, 9),
    "square": "M3 3h18v18H3z",
}

STATUS_ICON = {"good": "check", "watch": "warning", "act": "cross"}


def symbol_defs(names):
    """<symbol> definitions for the icons a page uses, so each is drawn once."""
    out = []
    for name in sorted(names):
        out.append(f'<symbol id="i-{name}" viewBox="0 0 24 24"><path fill-rule="evenodd" d="{ICONS[name]}"/></symbol>')
    return "".join(out)
