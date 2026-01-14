# Common colors
PRIMARY = "#175DDC"
BG_DARK = "#121212"
BG_SECONDARY = "#1E1E1E"
TEXT_MAIN = "#E0E0E0"
TEXT_MUTED = "#CCCCCC"
BORDER = "#333333"

STYLESHEET = f"""
QMainWindow {{
    background-color: {BG_DARK};
    color: {TEXT_MAIN};
}}

QWidget {{
    background-color: {BG_DARK};
    color: {TEXT_MAIN};
    font-family: 'Segoe UI', 'Roboto', sans-serif;
    font-size: 14px;
}}

QLineEdit {{
    background-color: {BG_SECONDARY};
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 8px;
    color: {TEXT_MAIN};
    selection-background-color: {PRIMARY};
}}

QLineEdit:focus {{
    border: 1px solid {PRIMARY};
}}

QPushButton {{
    background-color: {PRIMARY};
    color: white;
    border: none;
    border-radius: 4px;
    padding: 10px 16px;
    font-weight: bold;
}}

QPushButton:hover {{
    background-color: #1a6ced;
}}

QPushButton:pressed {{
    background-color: #0f4bb5;
}}

QListWidget {{
    background-color: {BG_SECONDARY};
    border: 1px solid {BORDER};
    border-radius: 4px;
    outline: none;
}}

QListWidget::item {{
    padding: 10px;
    border-bottom: 1px solid {BORDER};
}}

QListWidget::item:selected {{
    background-color: {PRIMARY};
    color: white;
}}

QLabel {{
    color: {TEXT_MAIN};
}}

QDialog {{
    background-color: {BG_DARK};
}}
"""
