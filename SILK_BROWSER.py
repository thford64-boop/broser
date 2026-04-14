"""
███████╗██╗██╗     ██╗  ██╗    ██████╗ ██████╗  ██████╗ ██╗    ██╗███████╗███████╗██████╗
██╔════╝██║██║     ██║ ██╔╝    ██╔══██╗██╔══██╗██╔═══██╗██║    ██║██╔════╝██╔════╝██╔══██╗
███████╗██║██║     █████╔╝     ██████╔╝██████╔╝██║   ██║██║ █╗ ██║███████╗█████╗  ██████╔╝
╚════██║██║██║     ██╔═██╗     ██╔══██╗██╔══██╗██║   ██║██║███╗██║╚════██║██╔══╝  ██╔══██╗
███████║██║███████╗██║  ██╗    ██████╔╝██║  ██║╚██████╔╝╚███╔███╔╝███████║███████╗██║  ██║
╚══════╝╚═╝╚══════╝╚═╝  ╚═╝    ╚═════╝ ╚═╝  ╚═╝ ╚═════╝  ╚══╝╚══╝ ╚══════╝╚══════╝╚═╝  ╚═╝

A Modern, Dark-Themed Web Browser built with PyQt6 + QtWebEngine
Author  : Senior Python / GUI Developer
Version : 2.0.0  (Side Tabs + Full Customization Edition)
License : MIT

New in 2.0:
  • Vertical (side) tab panel with collapsible toggle
  • Full Options / Settings dialog (General, Appearance, Privacy, Downloads,
    Search, Advanced, Keyboard shortcuts, About)
  • Per-profile privacy: ad-block toggle, JS toggle, cookie policy
  • Download manager with progress tracking
  • Zoom controls (Ctrl +/−/0)
  • Reading Mode toggle (injects reader CSS)
  • Screenshot / Page-source viewer
  • Bookmarks sidebar (add, remove, open)
  • Session restore (saves + reloads open tabs)
  • Custom CSS injection support
  • Dark / Light / System / Custom theme selector
  • Font & font-size selector
  • Configurable search engine (Google / Bing / DuckDuckGo / Brave / Custom)
  • Configurable home page
  • Hardware acceleration toggle
  • Tab scroll wheel cycling
  • "Picture-in-picture" detach tab to window
  • Mute tab toggle
  • Find-in-page bar (Ctrl+F)
  • Developer Tools toggle (F12)
  • Print page (Ctrl+P)
  • Save page as (Ctrl+S)
  • Keyboard shortcut reference panel
  • About dialog with version info

Dependencies (install via pip):
    pip install PyQt6 PyQt6-WebEngine

PyInstaller Build Command (single-file EXE):
----------------------------------------------
pyinstaller --noconfirm --onefile --windowed --noconsole \\
    --collect-all PyQt6 \\
    --collect-all PyQt6.QtWebEngineWidgets \\
    --collect-all PyQt6.QtWebEngineCore \\
    --hidden-import PyQt6.QtWebEngineWidgets \\
    --hidden-import PyQt6.QtWebEngineCore \\
    --hidden-import PyQt6.QtPrintSupport \\
    SILK_BROWSER.py
"""

import sys
import os
import json
import datetime

# ──────────────────────────────────────────────────────────────────────────────
# PYINSTALLER RESOURCE PATH HELPER
# ──────────────────────────────────────────────────────────────────────────────
def resource_path(relative_path: str) -> str:
    try:
        base_path = sys._MEIPASS  # type: ignore[attr-defined]
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


# ──────────────────────────────────────────────────────────────────────────────
# CRITICAL: Set QtWebEngine subprocess path BEFORE QApplication is created.
# ──────────────────────────────────────────────────────────────────────────────
if getattr(sys, "frozen", False):
    os.environ.setdefault(
        "QTWEBENGINEPROCESS_PATH",
        resource_path(os.path.join("PyQt6", "Qt6", "libexec", "QtWebEngineProcess")),
    )

from PyQt6.QtCore import (
    Qt, QUrl, QSize, QTimer, QSettings, QDir, QStandardPaths,
    QThread, pyqtSignal, pyqtSlot, QPoint
)
from PyQt6.QtGui import (
    QIcon, QFont, QFontDatabase, QColor, QPalette, QAction,
    QKeySequence, QPixmap, QCursor
)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QTabWidget, QProgressBar, QLabel,
    QStatusBar, QSizePolicy, QFrame, QMenu, QToolBar, QSplitter,
    QListWidget, QListWidgetItem, QDialog, QDialogButtonBox,
    QTabBar, QScrollArea, QGroupBox, QCheckBox, QComboBox,
    QSpinBox, QSlider, QFileDialog, QMessageBox, QToolButton,
    QTextEdit, QInputDialog, QColorDialog, QFontDialog, QGridLayout,
    QFormLayout, QStackedWidget, QTreeWidget, QTreeWidgetItem,
    QAbstractItemView, QDockWidget
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineProfile, QWebEngineSettings,
    QWebEngineDownloadRequest
)
from PyQt6.QtPrintSupport import QPrintDialog, QPrinter

# ──────────────────────────────────────────────────────────────────────────────
# SETTINGS FILE PATH
# ──────────────────────────────────────────────────────────────────────────────
SETTINGS_DIR  = os.path.join(
    QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation),
    "SilkBrowser"
)
SETTINGS_FILE     = os.path.join(SETTINGS_DIR, "settings.json")
BOOKMARKS_FILE    = os.path.join(SETTINGS_DIR, "bookmarks.json")
SESSION_FILE      = os.path.join(SETTINGS_DIR, "session.json")
HISTORY_FILE      = os.path.join(SETTINGS_DIR, "history.json")
DOWNLOADS_DIR_DEF = QStandardPaths.writableLocation(
    QStandardPaths.StandardLocation.DownloadLocation
)

os.makedirs(SETTINGS_DIR, exist_ok=True)

# ──────────────────────────────────────────────────────────────────────────────
# DEFAULT SETTINGS
# ──────────────────────────────────────────────────────────────────────────────
DEFAULT_SETTINGS = {
    # General
    "home_url":            "https://www.google.com",
    "startup_page":        "home",          # "home" | "blank" | "restore"
    "new_tab_page":        "home",          # "home" | "blank"
    "downloads_dir":       DOWNLOADS_DIR_DEF,
    "ask_download_path":   False,
    "close_tab_policy":    "navigate_home", # "navigate_home" | "close_window"

    # Search
    "search_engine":       "Google",
    "search_url_custom":   "",

    # Appearance
    "theme":               "dark",          # "dark" | "light" | "system" | "custom"
    "accent_color":        "#6C8EF7",
    "font_family":         "Segoe UI",
    "font_size":           13,
    "tab_position":        "left",          # "left" | "top"
    "tab_width":           200,
    "show_bookmarks_bar":  False,
    "show_status_bar":     True,
    "compact_toolbar":     False,
    "window_opacity":      100,             # 10–100

    # Privacy & Security
    "javascript_enabled":  True,
    "cookies_policy":      "all",           # "all" | "no_third_party" | "none"
    "do_not_track":        True,
    "block_popups":        True,
    "hardware_accel":      True,
    "save_history":        True,
    "save_passwords":      False,
    "webrtc_policy":       "default",

    # Advanced
    "custom_css":          "",
    "user_agent_override": "",
    "zoom_default":        100,             # percent
    "scroll_speed":        3,
    "enable_reader_mode":  True,
    "devtools_position":   "bottom",        # "bottom" | "right" | "window"
    "restore_session":     False,
    "cache_size_mb":       256,
    "proxy_mode":          "none",          # "none" | "system" | "manual"
    "proxy_host":          "",
    "proxy_port":          8080,
    "spell_check":         True,
    "spell_check_lang":    "en-US",
}

SEARCH_ENGINES = {
    "Google":     "https://www.google.com/search?q={}",
    "Bing":       "https://www.bing.com/search?q={}",
    "DuckDuckGo": "https://duckduckgo.com/?q={}",
    "Brave":      "https://search.brave.com/search?q={}",
    "Ecosia":     "https://www.ecosia.org/search?q={}",
    "Startpage":  "https://www.startpage.com/search?q={}",
    "Kagi":       "https://kagi.com/search?q={}",
    "Custom":     "",
}

# ──────────────────────────────────────────────────────────────────────────────
# SETTINGS MANAGER
# ──────────────────────────────────────────────────────────────────────────────
class SettingsManager:
    """Thin JSON-based persistent settings store."""

    def __init__(self):
        self._data: dict = dict(DEFAULT_SETTINGS)
        self.load()

    def load(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                self._data.update(saved)
            except Exception:
                pass

    def save(self):
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2)
        except Exception:
            pass

    def get(self, key: str, fallback=None):
        return self._data.get(key, DEFAULT_SETTINGS.get(key, fallback))

    def set(self, key: str, value):
        self._data[key] = value

    def reset(self):
        self._data = dict(DEFAULT_SETTINGS)
        self.save()


# ──────────────────────────────────────────────────────────────────────────────
# BOOKMARKS MANAGER
# ──────────────────────────────────────────────────────────────────────────────
class BookmarksManager:
    def __init__(self):
        self._items: list[dict] = []
        self.load()

    def load(self):
        if os.path.exists(BOOKMARKS_FILE):
            try:
                with open(BOOKMARKS_FILE, "r", encoding="utf-8") as f:
                    self._items = json.load(f)
            except Exception:
                self._items = []

    def save(self):
        try:
            with open(BOOKMARKS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._items, f, indent=2)
        except Exception:
            pass

    def add(self, title: str, url: str):
        # Avoid exact-URL duplicates
        for bm in self._items:
            if bm.get("url") == url:
                return
        self._items.append({
            "title": title,
            "url":   url,
            "added": datetime.datetime.now().isoformat()
        })
        self.save()

    def remove(self, url: str):
        self._items = [b for b in self._items if b.get("url") != url]
        self.save()

    def all(self) -> list[dict]:
        return list(self._items)

    def contains(self, url: str) -> bool:
        return any(b.get("url") == url for b in self._items)


# ──────────────────────────────────────────────────────────────────────────────
# HISTORY MANAGER
# ──────────────────────────────────────────────────────────────────────────────
class HistoryManager:
    MAX_ENTRIES = 5000

    def __init__(self, settings: SettingsManager):
        self._settings = settings
        self._entries: list[dict] = []
        self.load()

    def load(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    self._entries = json.load(f)
            except Exception:
                self._entries = []

    def save(self):
        if not self._settings.get("save_history"):
            return
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self._entries[-self.MAX_ENTRIES:], f, indent=2)
        except Exception:
            pass

    def add(self, title: str, url: str):
        if not self._settings.get("save_history"):
            return
        if url.startswith("data:") or url == "about:blank":
            return
        self._entries.append({
            "title":   title,
            "url":     url,
            "visited": datetime.datetime.now().isoformat()
        })
        if len(self._entries) > self.MAX_ENTRIES:
            self._entries = self._entries[-self.MAX_ENTRIES:]
        self.save()

    def all(self) -> list[dict]:
        return list(reversed(self._entries))

    def clear(self):
        self._entries = []
        if os.path.exists(HISTORY_FILE):
            os.remove(HISTORY_FILE)


# ──────────────────────────────────────────────────────────────────────────────
# THEME ENGINE  –  generates QSS from settings
# ──────────────────────────────────────────────────────────────────────────────

READER_CSS = """
body {
    max-width: 720px !important;
    margin: 40px auto !important;
    font-family: Georgia, 'Times New Roman', serif !important;
    font-size: 18px !important;
    line-height: 1.8 !important;
    color: #1a1a1a !important;
    background: #fefefe !important;
}
img { max-width: 100% !important; height: auto !important; }
nav, header, footer, aside, .ads, [class*="sidebar"],
[id*="sidebar"], [class*="nav"], [id*="nav"],
[class*="menu"], [id*="menu"] { display: none !important; }
"""


def build_qss(settings: SettingsManager) -> str:
    """
    Generate the full application QSS string from current settings.
    Supports dark, light, and accent-colour customisation.
    """
    theme        = settings.get("theme", "dark")
    accent       = settings.get("accent_color", "#6C8EF7")
    font_family  = settings.get("font_family", "Segoe UI")
    font_size    = settings.get("font_size", 13)
    tab_width    = settings.get("tab_width", 200)

    if theme == "light":
        bg_main      = "#F5F5F7"
        bg_panel     = "#EBEBED"
        bg_element   = "#FFFFFF"
        bg_hover     = "#E0E0E5"
        bg_press     = "#D5D5DC"
        border_col   = "#CCCCCC"
        text_primary = "#1A1A1A"
        text_muted   = "#666666"
        text_dim     = "#999999"
        statusbar_bg = "#EAEAEC"
    else:
        # dark (default)
        bg_main      = "#0F1117"
        bg_panel     = "#151820"
        bg_element   = "#1A1F2E"
        bg_hover     = "#1E2535"
        bg_press     = "#252D40"
        border_col   = "#252D40"
        text_primary = "#E2E8F0"
        text_muted   = "#94A3B8"
        text_dim     = "#4A5568"
        statusbar_bg = "#0B0E16"

    # Softer blue for button hover as requested
    btn_hover_bg    = "#3A7BD580"   # soft blue, semi-transparent
    btn_hover_color = "#6AAEF7"

    return f"""
/* ── Global ──────────────────────────────────────────────────────────────── */
* {{
    font-family: "{font_family}", "Segoe UI", "SF Pro Display", sans-serif;
    font-size: {font_size}px;
    color: {text_primary};
    outline: none;
}}

QMainWindow, QWidget {{
    background-color: {bg_main};
}}

/* ── Splitter ─────────────────────────────────────────────────────────────── */
QSplitter::handle {{
    background: {border_col};
    width: 1px;
}}

/* ── Side Tab Panel ───────────────────────────────────────────────────────── */
QWidget#sidePanel {{
    background: {bg_panel};
    border-right: 1px solid {border_col};
}}

QListWidget#sideTabList {{
    background: {bg_panel};
    border: none;
    outline: none;
    padding: 4px 0;
}}

QListWidget#sideTabList::item {{
    background: transparent;
    color: {text_muted};
    padding: 9px 10px;
    margin: 1px 6px;
    border-radius: 6px;
    min-height: 28px;
    max-width: {tab_width - 20}px;
}}

QListWidget#sideTabList::item:selected {{
    background: {bg_hover};
    color: {text_primary};
    border-left: 2px solid {accent};
}}

QListWidget#sideTabList::item:hover:!selected {{
    background: {bg_element};
    color: {text_primary};
}}

/* ── Stacked content area ─────────────────────────────────────────────────── */
QStackedWidget#contentStack {{
    background: {bg_main};
    border: none;
}}

/* ── Navigation Toolbar ──────────────────────────────────────────────────── */
QToolBar {{
    background: {bg_panel};
    border: none;
    border-bottom: 1px solid {border_col};
    padding: 5px 8px;
    spacing: 3px;
}}

QToolBar::separator {{
    background: {border_col};
    width: 1px;
    margin: 3px 5px;
}}

/* ── Nav / Tool Buttons ──────────────────────────────────────────────────── */
QPushButton#navBtn {{
    background: transparent;
    border: none;
    border-radius: 5px;
    padding: 5px 8px;
    color: {text_muted};
    font-size: 15px;
    min-width: 28px;
    min-height: 28px;
}}

QPushButton#navBtn:hover {{
    background: {btn_hover_bg};
    color: {btn_hover_color};
}}

QPushButton#navBtn:pressed {{
    background: {bg_press};
    color: {accent};
}}

QPushButton#navBtn:disabled {{
    color: {text_dim};
}}

/* ── New-Tab Button ──────────────────────────────────────────────────────── */
QPushButton#newTabBtn {{
    background: transparent;
    border: none;
    border-radius: 5px;
    padding: 4px 9px;
    color: {text_dim};
    font-size: 17px;
    min-width: 28px;
    min-height: 28px;
}}

QPushButton#newTabBtn:hover {{
    background: {btn_hover_bg};
    color: {btn_hover_color};
}}

/* ── Options / Menu Buttons ──────────────────────────────────────────────── */
QPushButton#menuBtn {{
    background: transparent;
    border: none;
    border-radius: 5px;
    padding: 5px 8px;
    color: {text_muted};
    font-size: 14px;
    min-width: 28px;
    min-height: 28px;
}}

QPushButton#menuBtn:hover {{
    background: {btn_hover_bg};
    color: {btn_hover_color};
}}

QPushButton#menuBtn:pressed, QPushButton#menuBtn:checked {{
    background: {bg_press};
    color: {accent};
}}

/* ── Collapse Panel Button ───────────────────────────────────────────────── */
QPushButton#collapseBtn {{
    background: transparent;
    border: none;
    border-radius: 4px;
    padding: 4px 6px;
    color: {text_dim};
    font-size: 12px;
    min-width: 22px;
    min-height: 22px;
}}

QPushButton#collapseBtn:hover {{
    background: {btn_hover_bg};
    color: {btn_hover_color};
}}

/* ── Address Bar ─────────────────────────────────────────────────────────── */
QLineEdit#addressBar {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 18px;
    padding: 6px 10px 6px 10px;
    color: {text_primary};
    font-size: {font_size}px;
    selection-background-color: {accent}80;
}}

QLineEdit#addressBar:focus {{
    border: 1px solid {accent};
    background: {bg_hover};
}}

QLineEdit#addressBar:hover:!focus {{
    border: 1px solid {accent}60;
}}

/* ── Find Bar ────────────────────────────────────────────────────────────── */
QWidget#findBar {{
    background: {bg_panel};
    border-top: 1px solid {border_col};
    padding: 4px 8px;
}}

QLineEdit#findInput {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 12px;
    padding: 4px 10px;
    color: {text_primary};
    font-size: {font_size}px;
    min-width: 200px;
}}

QLineEdit#findInput:focus {{
    border: 1px solid {accent};
}}

QLabel#findCount {{
    color: {text_muted};
    font-size: 11px;
    min-width: 60px;
}}

/* ── Progress Bar ────────────────────────────────────────────────────────── */
QProgressBar {{
    background: transparent;
    border: none;
    height: 2px;
    border-radius: 0;
    text-align: center;
}}

QProgressBar::chunk {{
    background: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0   {accent},
        stop:0.5 #9F7AEA,
        stop:1   #63B3ED
    );
    border-radius: 0;
}}

/* ── Status Bar ──────────────────────────────────────────────────────────── */
QStatusBar {{
    background: {statusbar_bg};
    color: {text_dim};
    font-size: 11px;
    border-top: 1px solid {border_col};
    padding: 1px 8px;
}}

QStatusBar QLabel {{
    color: {text_dim};
    font-size: 11px;
    padding: 0 6px;
}}

/* ── Bookmarks Bar ───────────────────────────────────────────────────────── */
QWidget#bookmarksBar {{
    background: {bg_panel};
    border-bottom: 1px solid {border_col};
    padding: 2px 6px;
    max-height: 32px;
    min-height: 32px;
}}

QPushButton#bookmarkBtn {{
    background: transparent;
    border: none;
    border-radius: 4px;
    padding: 3px 8px;
    color: {text_muted};
    font-size: 11px;
    max-height: 24px;
}}

QPushButton#bookmarkBtn:hover {{
    background: {btn_hover_bg};
    color: {btn_hover_color};
}}

/* ── Sidebar header / section labels ─────────────────────────────────────── */
QLabel#sideHeader {{
    background: {bg_panel};
    color: {text_dim};
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1px;
    padding: 6px 12px 4px 12px;
    text-transform: uppercase;
}}

QLabel#tabCounter {{
    color: {text_dim};
    font-size: 10px;
    padding: 2px 12px;
}}

/* ── Scroll Bars ─────────────────────────────────────────────────────────── */
QScrollBar:vertical {{
    background: {bg_panel};
    width: 6px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {border_col};
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: {accent}80;
}}
QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {{ height: 0; }}

QScrollBar:horizontal {{
    background: {bg_panel};
    height: 6px;
    margin: 0;
}}
QScrollBar::handle:horizontal {{
    background: {border_col};
    border-radius: 3px;
    min-width: 20px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {accent}80;
}}
QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ── Menus ───────────────────────────────────────────────────────────────── */
QMenu {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 7px;
    padding: 4px;
}}
QMenu::item {{
    padding: 7px 22px 7px 14px;
    border-radius: 4px;
    color: {text_primary};
}}
QMenu::item:selected {{
    background: {btn_hover_bg};
    color: {btn_hover_color};
}}
QMenu::separator {{
    height: 1px;
    background: {border_col};
    margin: 3px 6px;
}}
QMenu::icon {{
    padding-left: 6px;
}}

/* ── Dialogs ─────────────────────────────────────────────────────────────── */
QDialog {{
    background: {bg_main};
}}

QDialogButtonBox QPushButton {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 6px;
    padding: 6px 18px;
    color: {text_primary};
    min-width: 72px;
}}

QDialogButtonBox QPushButton:hover {{
    background: {btn_hover_bg};
    color: {btn_hover_color};
    border-color: {accent}80;
}}

QDialogButtonBox QPushButton:pressed {{
    background: {accent};
    color: white;
}}

/* ── Settings dialog ─────────────────────────────────────────────────────── */
QListWidget#settingsNav {{
    background: {bg_panel};
    border: none;
    border-right: 1px solid {border_col};
    outline: none;
    min-width: 160px;
    max-width: 160px;
    padding: 8px 0;
}}

QListWidget#settingsNav::item {{
    padding: 9px 16px;
    border-radius: 0;
    color: {text_muted};
    font-size: {font_size}px;
}}

QListWidget#settingsNav::item:selected {{
    background: {bg_hover};
    color: {text_primary};
    border-left: 3px solid {accent};
}}

QListWidget#settingsNav::item:hover:!selected {{
    background: {bg_element};
    color: {text_primary};
}}

QStackedWidget#settingsStack {{
    background: {bg_main};
}}

/* ── GroupBox ────────────────────────────────────────────────────────────── */
QGroupBox {{
    border: 1px solid {border_col};
    border-radius: 8px;
    margin-top: 14px;
    padding: 14px 12px 10px 12px;
    font-weight: 600;
    color: {text_muted};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: {text_muted};
    font-size: 11px;
    letter-spacing: 0.5px;
}}

/* ── Input Controls ──────────────────────────────────────────────────────── */
QLineEdit {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 6px;
    padding: 5px 9px;
    color: {text_primary};
    selection-background-color: {accent}60;
}}

QLineEdit:focus {{
    border-color: {accent};
}}

QComboBox {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 6px;
    padding: 5px 9px;
    color: {text_primary};
    min-width: 140px;
}}

QComboBox:hover {{
    border-color: {accent}80;
}}

QComboBox::drop-down {{
    border: none;
    width: 20px;
}}

QComboBox::down-arrow {{
    width: 10px;
    height: 10px;
}}

QComboBox QAbstractItemView {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 6px;
    selection-background-color: {bg_hover};
    selection-color: {text_primary};
    outline: none;
    padding: 4px;
}}

QSpinBox {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 6px;
    padding: 5px 9px;
    color: {text_primary};
}}

QSpinBox:focus {{
    border-color: {accent};
}}

/* ── CheckBox ────────────────────────────────────────────────────────────── */
QCheckBox {{
    color: {text_primary};
    spacing: 8px;
}}

QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 1px solid {border_col};
    border-radius: 4px;
    background: {bg_element};
}}

QCheckBox::indicator:checked {{
    background: {accent};
    border-color: {accent};
}}

QCheckBox::indicator:hover {{
    border-color: {accent}80;
}}

/* ── Sliders ─────────────────────────────────────────────────────────────── */
QSlider::groove:horizontal {{
    height: 4px;
    background: {border_col};
    border-radius: 2px;
}}

QSlider::handle:horizontal {{
    background: {accent};
    border: none;
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}

QSlider::sub-page:horizontal {{
    background: {accent}80;
    border-radius: 2px;
}}

/* ── Text Edit ───────────────────────────────────────────────────────────── */
QTextEdit {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 6px;
    padding: 6px;
    color: {text_primary};
    selection-background-color: {accent}60;
}}

/* ── TreeWidget ──────────────────────────────────────────────────────────── */
QTreeWidget {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 6px;
    outline: none;
    color: {text_primary};
}}

QTreeWidget::item {{
    padding: 4px 6px;
    border-radius: 3px;
}}

QTreeWidget::item:selected {{
    background: {bg_hover};
    color: {text_primary};
}}

QTreeWidget::item:hover:!selected {{
    background: {bg_element};
}}

QHeaderView::section {{
    background: {bg_panel};
    border: none;
    border-bottom: 1px solid {border_col};
    padding: 6px 10px;
    color: {text_muted};
    font-size: 11px;
    font-weight: bold;
}}

/* ── Tool-tips ───────────────────────────────────────────────────────────── */
QToolTip {{
    background: {bg_element};
    border: 1px solid {border_col};
    color: {text_primary};
    padding: 4px 8px;
    border-radius: 5px;
    font-size: 11px;
}}

/* ── Download item ───────────────────────────────────────────────────────── */
QWidget#downloadItem {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 6px;
    margin: 2px 6px;
    padding: 6px;
}}

QProgressBar#dlProgress {{
    background: {border_col};
    border: none;
    height: 4px;
    border-radius: 2px;
    text-align: center;
    font-size: 0px;
}}

QProgressBar#dlProgress::chunk {{
    background: {accent};
    border-radius: 2px;
}}

/* ── Zoom label ──────────────────────────────────────────────────────────── */
QLabel#zoomLabel {{
    background: {bg_element};
    border: 1px solid {border_col};
    border-radius: 10px;
    color: {text_muted};
    font-size: 11px;
    padding: 2px 8px;
}}
"""


# ──────────────────────────────────────────────────────────────────────────────
# ERROR PAGE
# ──────────────────────────────────────────────────────────────────────────────
ERROR_HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{
    margin: 0; padding: 0;
    display: flex; align-items: center; justify-content: center;
    min-height: 100vh;
    background: #0F1117;
    font-family: "Segoe UI", sans-serif;
    color: #E2E8F0;
  }}
  .card {{
    text-align: center;
    max-width: 460px;
    padding: 40px 36px;
    background: #151820;
    border: 1px solid #1E2535;
    border-radius: 14px;
    box-shadow: 0 24px 80px rgba(0,0,0,.5);
  }}
  .icon {{ font-size: 48px; margin-bottom: 18px; }}
  h2 {{ margin: 0 0 10px; font-size: 20px; color: #E2E8F0; }}
  p  {{ margin: 0 0 20px; font-size: 14px; color: #64748B; line-height: 1.6; }}
  code {{
    display: block;
    background: #0B0E16;
    border: 1px solid #1E2535;
    border-radius: 7px;
    padding: 9px 12px;
    font-size: 13px;
    color: #6C8EF7;
    margin-bottom: 22px;
    word-break: break-all;
  }}
  a {{
    display: inline-block;
    background: linear-gradient(135deg, #4F79F6, #9F7AEA);
    color: #fff;
    text-decoration: none;
    border-radius: 7px;
    padding: 9px 24px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }}
  a:hover {{ opacity: .85; }}
</style>
</head>
<body>
<div class="card">
  <div class="icon">🌐</div>
  <h2>Can't Reach This Page</h2>
  <p>{message}</p>
  <code>{url}</code>
  <a href="{url}">Try Again</a>
</div>
</body>
</html>"""


# ──────────────────────────────────────────────────────────────────────────────
# FIND BAR WIDGET
# ──────────────────────────────────────────────────────────────────────────────
class FindBar(QWidget):
    """Inline find-in-page bar (Ctrl+F)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("findBar")
        self._page: QWebEnginePage | None = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        self._input = QLineEdit()
        self._input.setObjectName("findInput")
        self._input.setPlaceholderText("Find in page…")
        self._input.textChanged.connect(self._search)
        self._input.returnPressed.connect(self._find_next)

        self._count_label = QLabel("")
        self._count_label.setObjectName("findCount")

        btn_prev = QPushButton("↑")
        btn_prev.setObjectName("navBtn")
        btn_prev.setToolTip("Previous match")
        btn_prev.setFixedSize(QSize(26, 26))
        btn_prev.clicked.connect(self._find_prev)

        btn_next = QPushButton("↓")
        btn_next.setObjectName("navBtn")
        btn_next.setToolTip("Next match")
        btn_next.setFixedSize(QSize(26, 26))
        btn_next.clicked.connect(self._find_next)

        btn_close = QPushButton("✕")
        btn_close.setObjectName("navBtn")
        btn_close.setToolTip("Close (Esc)")
        btn_close.setFixedSize(QSize(26, 26))
        btn_close.clicked.connect(self.hide_bar)

        layout.addWidget(self._input)
        layout.addWidget(self._count_label)
        layout.addWidget(btn_prev)
        layout.addWidget(btn_next)
        layout.addStretch()
        layout.addWidget(btn_close)

        self.hide()

    def set_page(self, page: QWebEnginePage):
        self._page = page

    def show_bar(self):
        self.show()
        self._input.setFocus()
        self._input.selectAll()

    def hide_bar(self):
        if self._page:
            self._page.findText("")
        self.hide()

    def _search(self, text: str):
        if self._page:
            self._page.findText(text)

    def _find_next(self):
        if self._page:
            self._page.findText(self._input.text())

    def _find_prev(self):
        if self._page:
            self._page.findText(
                self._input.text(),
                QWebEnginePage.FindFlag.FindBackward
            )

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide_bar()
        else:
            super().keyPressEvent(event)


# ──────────────────────────────────────────────────────────────────────────────
# BROWSER TAB
# ──────────────────────────────────────────────────────────────────────────────
class BrowserTab(QWidget):
    """
    Container for a single browser tab:
        QWebEngineView + FindBar + optional bookmarks-bar injection
    """

    def __init__(self, parent=None, url: str = "https://www.google.com",
                 settings: SettingsManager = None):
        super().__init__(parent)
        self._settings = settings

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Web view
        self.web_view = QWebEngineView(self)
        self.web_view.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        # Find bar (initially hidden)
        self.find_bar = FindBar(self)

        layout.addWidget(self.web_view)
        layout.addWidget(self.find_bar)

        # Load error handler
        self.web_view.page().loadFinished.connect(self._on_load_finished)

        # Apply JS & cookie settings
        self._apply_settings()

        # Navigate to initial URL
        self.navigate(url)

        # Zoom level
        self._zoom = 1.0

    # ── Settings application ──────────────────────────────────────────────

    def _apply_settings(self):
        if not self._settings:
            return
        page_settings = self.web_view.settings()
        js_enabled = self._settings.get("javascript_enabled", True)
        page_settings.setAttribute(
            QWebEngineSettings.WebAttribute.JavascriptEnabled, js_enabled
        )
        block_popups = self._settings.get("block_popups", True)
        page_settings.setAttribute(
            QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows,
            not block_popups
        )

    # ── Navigation ────────────────────────────────────────────────────────

    def navigate(self, url: str):
        self.web_view.setUrl(QUrl(url))

    def _on_load_finished(self, ok: bool):
        if not ok:
            current_url = self.web_view.url().toString()
            if current_url.startswith("data:"):
                return
            html = ERROR_HTML.format(
                message=(
                    "Silk Browser couldn't load this page. "
                    "Check your internet connection or verify the URL."
                ),
                url=current_url or "about:blank",
            )
            self.web_view.setHtml(html, QUrl("about:blank"))
        else:
            # Inject custom CSS if configured
            if self._settings:
                custom_css = self._settings.get("custom_css", "")
                if custom_css:
                    js = f"""
                    (function() {{
                        var style = document.createElement('style');
                        style.textContent = `{custom_css}`;
                        document.head.appendChild(style);
                    }})();
                    """
                    self.web_view.page().runJavaScript(js)

    # ── Zoom controls ─────────────────────────────────────────────────────

    def zoom_in(self):
        self._zoom = min(5.0, self._zoom + 0.1)
        self.web_view.setZoomFactor(self._zoom)

    def zoom_out(self):
        self._zoom = max(0.1, self._zoom - 0.1)
        self.web_view.setZoomFactor(self._zoom)

    def zoom_reset(self):
        if self._settings:
            default_pct = self._settings.get("zoom_default", 100)
            self._zoom = default_pct / 100.0
        else:
            self._zoom = 1.0
        self.web_view.setZoomFactor(self._zoom)

    def zoom_percent(self) -> int:
        return int(self._zoom * 100)

    # ── Reader mode ───────────────────────────────────────────────────────

    def toggle_reader_mode(self):
        js = f"""
        (function() {{
            var id = '__silk_reader__';
            var existing = document.getElementById(id);
            if (existing) {{
                existing.remove();
            }} else {{
                var style = document.createElement('style');
                style.id = id;
                style.textContent = `{READER_CSS}`;
                document.head.appendChild(style);
            }}
        }})();
        """
        self.web_view.page().runJavaScript(js)

    # ── Mute ─────────────────────────────────────────────────────────────

    def toggle_mute(self):
        page = self.web_view.page()
        page.setAudioMuted(not page.isAudioMuted())
        return page.isAudioMuted()

    @property
    def is_muted(self) -> bool:
        return self.web_view.page().isAudioMuted()

    # ── Convenience properties ────────────────────────────────────────────

    @property
    def view(self) -> QWebEngineView:
        return self.web_view

    @property
    def page(self) -> QWebEnginePage:
        return self.web_view.page()

    @property
    def url(self) -> str:
        return self.web_view.url().toString()

    @property
    def title(self) -> str:
        return self.web_view.title() or "New Tab"


# ──────────────────────────────────────────────────────────────────────────────
# DOWNLOAD ITEM WIDGET
# ──────────────────────────────────────────────────────────────────────────────
class DownloadItemWidget(QWidget):
    def __init__(self, download: QWebEngineDownloadRequest, parent=None):
        super().__init__(parent)
        self.setObjectName("downloadItem")
        self._download = download

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(3)

        filename = os.path.basename(download.downloadFileName())
        self._name_label = QLabel(filename)
        self._name_label.setStyleSheet("font-weight: 600; font-size: 12px;")

        self._status_label = QLabel("Starting…")
        self._status_label.setStyleSheet("color: #94A3B8; font-size: 11px;")

        self._progress = QProgressBar()
        self._progress.setObjectName("dlProgress")
        self._progress.setFixedHeight(4)
        self._progress.setRange(0, 100)

        btn_row = QHBoxLayout()
        self._btn_open = QPushButton("Open")
        self._btn_open.setObjectName("navBtn")
        self._btn_open.setFixedHeight(22)
        self._btn_open.hide()
        self._btn_cancel = QPushButton("Cancel")
        self._btn_cancel.setObjectName("navBtn")
        self._btn_cancel.setFixedHeight(22)
        self._btn_cancel.clicked.connect(self._download.cancel)
        btn_row.addWidget(self._btn_open)
        btn_row.addWidget(self._btn_cancel)
        btn_row.addStretch()

        layout.addWidget(self._name_label)
        layout.addWidget(self._progress)
        layout.addWidget(self._status_label)
        layout.addLayout(btn_row)

        download.receivedBytesChanged.connect(self._update_progress)
        download.isFinishedChanged.connect(self._on_finished)

    def _update_progress(self):
        received = self._download.receivedBytes()
        total    = self._download.totalBytes()
        if total > 0:
            pct = int(received * 100 / total)
            self._progress.setValue(pct)
            mb_recv = received / 1_048_576
            mb_tot  = total    / 1_048_576
            self._status_label.setText(f"{mb_recv:.1f} / {mb_tot:.1f} MB")
        else:
            mb_recv = received / 1_048_576
            self._status_label.setText(f"{mb_recv:.1f} MB downloaded")

    def _on_finished(self):
        state = self._download.state()
        if state == QWebEngineDownloadRequest.DownloadState.DownloadCompleted:
            self._progress.setValue(100)
            self._status_label.setText("Completed ✓")
            self._btn_cancel.hide()
            self._btn_open.show()
            path = self._download.downloadDirectory() + "/" + self._download.downloadFileName()
            self._btn_open.clicked.connect(
                lambda: os.startfile(path) if sys.platform == "win32"
                else os.system(f"xdg-open '{path}'")
            )
        elif state == QWebEngineDownloadRequest.DownloadState.DownloadCancelled:
            self._status_label.setText("Cancelled")
            self._btn_cancel.hide()
        elif state == QWebEngineDownloadRequest.DownloadState.DownloadInterrupted:
            self._status_label.setText("Failed ✗")
            self._btn_cancel.hide()


# ──────────────────────────────────────────────────────────────────────────────
# DOWNLOADS PANEL
# ──────────────────────────────────────────────────────────────────────────────
class DownloadsPanel(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Downloads")
        self.resize(420, 500)
        self.setModal(False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        header = QWidget()
        header.setObjectName("sidePanel")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(12, 8, 12, 8)
        title = QLabel("Downloads")
        title.setStyleSheet("font-size: 15px; font-weight: bold;")
        btn_clear = QPushButton("Clear All")
        btn_clear.setObjectName("navBtn")
        btn_clear.clicked.connect(self.clear_all)
        hl.addWidget(title)
        hl.addStretch()
        hl.addWidget(btn_clear)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._container = QWidget()
        self._v_layout  = QVBoxLayout(self._container)
        self._v_layout.setContentsMargins(6, 6, 6, 6)
        self._v_layout.setSpacing(4)
        self._v_layout.addStretch()
        self._scroll.setWidget(self._container)

        layout.addWidget(header)
        layout.addWidget(self._scroll)

        self._items: list[DownloadItemWidget] = []

    def add_download(self, download: QWebEngineDownloadRequest):
        item = DownloadItemWidget(download, self._container)
        self._v_layout.insertWidget(self._v_layout.count() - 1, item)
        self._items.append(item)

    def clear_all(self):
        for item in self._items:
            item.deleteLater()
        self._items.clear()


# ──────────────────────────────────────────────────────────────────────────────
# BOOKMARKS PANEL (sidebar)
# ──────────────────────────────────────────────────────────────────────────────
class BookmarksPanel(QDialog):
    open_url = pyqtSignal(str)

    def __init__(self, bm_manager: BookmarksManager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Bookmarks")
        self.resize(340, 500)
        self.setModal(False)
        self._manager = bm_manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        header = QWidget()
        header.setObjectName("sidePanel")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(12, 8, 12, 8)
        title = QLabel("Bookmarks")
        title.setStyleSheet("font-size: 15px; font-weight: bold;")
        hl.addWidget(title)

        self._list = QTreeWidget()
        self._list.setHeaderLabels(["Title", "URL"])
        self._list.setColumnWidth(0, 160)
        self._list.setAlternatingRowColors(True)
        self._list.itemDoubleClicked.connect(self._open_selected)

        btn_row = QWidget()
        br_layout = QHBoxLayout(btn_row)
        br_layout.setContentsMargins(8, 4, 8, 4)
        btn_open = QPushButton("Open")
        btn_open.setObjectName("navBtn")
        btn_open.clicked.connect(self._open_selected)
        btn_del = QPushButton("Delete")
        btn_del.setObjectName("navBtn")
        btn_del.clicked.connect(self._delete_selected)
        br_layout.addWidget(btn_open)
        br_layout.addWidget(btn_del)
        br_layout.addStretch()

        layout.addWidget(header)
        layout.addWidget(self._list, stretch=1)
        layout.addWidget(btn_row)

        self.refresh()

    def refresh(self):
        self._list.clear()
        for bm in self._manager.all():
            item = QTreeWidgetItem([bm.get("title", ""), bm.get("url", "")])
            self._list.addTopLevelItem(item)

    def _open_selected(self, *_):
        sel = self._list.currentItem()
        if sel:
            self.open_url.emit(sel.text(1))

    def _delete_selected(self):
        sel = self._list.currentItem()
        if sel:
            self._manager.remove(sel.text(1))
            self.refresh()


# ──────────────────────────────────────────────────────────────────────────────
# HISTORY PANEL
# ──────────────────────────────────────────────────────────────────────────────
class HistoryPanel(QDialog):
    open_url = pyqtSignal(str)

    def __init__(self, hist_manager: HistoryManager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("History")
        self.resize(480, 560)
        self.setModal(False)
        self._manager = hist_manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        header = QWidget()
        header.setObjectName("sidePanel")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(12, 8, 12, 8)
        title = QLabel("History")
        title.setStyleSheet("font-size: 15px; font-weight: bold;")
        search = QLineEdit()
        search.setPlaceholderText("Search history…")
        search.textChanged.connect(self._filter)
        btn_clear = QPushButton("Clear")
        btn_clear.setObjectName("navBtn")
        btn_clear.clicked.connect(self._clear_history)
        hl.addWidget(title)
        hl.addWidget(search, 1)
        hl.addWidget(btn_clear)

        self._tree = QTreeWidget()
        self._tree.setHeaderLabels(["Title", "URL", "Visited"])
        self._tree.setColumnWidth(0, 160)
        self._tree.setColumnWidth(1, 200)
        self._tree.itemDoubleClicked.connect(self._open_selected)
        self._all_entries: list[dict] = []

        layout.addWidget(header)
        layout.addWidget(self._tree, stretch=1)
        self.refresh()

    def refresh(self):
        self._all_entries = self._manager.all()
        self._populate(self._all_entries)

    def _populate(self, entries: list[dict]):
        self._tree.clear()
        for entry in entries[:500]:
            item = QTreeWidgetItem([
                entry.get("title", ""),
                entry.get("url", ""),
                entry.get("visited", "")[:19]
            ])
            self._tree.addTopLevelItem(item)

    def _filter(self, text: str):
        if not text:
            self._populate(self._all_entries)
            return
        filtered = [
            e for e in self._all_entries
            if text.lower() in e.get("title", "").lower()
            or text.lower() in e.get("url", "").lower()
        ]
        self._populate(filtered)

    def _open_selected(self, *_):
        sel = self._tree.currentItem()
        if sel:
            self.open_url.emit(sel.text(1))

    def _clear_history(self):
        reply = QMessageBox.question(
            self, "Clear History",
            "Are you sure you want to clear all browsing history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._manager.clear()
            self.refresh()


# ──────────────────────────────────────────────────────────────────────────────
# SETTINGS DIALOG  –  full featured
# ──────────────────────────────────────────────────────────────────────────────
class SettingsDialog(QDialog):
    settings_applied = pyqtSignal()

    def __init__(self, settings: SettingsManager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Silk Browser Settings")
        self.resize(720, 580)
        self._settings = settings

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Nav list ──────────────────────────────────────────────────────
        self._nav = QListWidget()
        self._nav.setObjectName("settingsNav")

        sections = [
            ("⚙  General",      self._page_general),
            ("🎨  Appearance",   self._page_appearance),
            ("🔒  Privacy",      self._page_privacy),
            ("📥  Downloads",    self._page_downloads),
            ("🔍  Search",       self._page_search),
            ("⚡  Performance",  self._page_performance),
            ("💻  Advanced",     self._page_advanced),
            ("⌨  Shortcuts",    self._page_shortcuts),
            ("ℹ  About",        self._page_about),
        ]

        self._stack = QStackedWidget()
        self._stack.setObjectName("settingsStack")

        for name, builder in sections:
            item = QListWidgetItem(name)
            self._nav.addItem(item)
            page = QScrollArea()
            page.setWidgetResizable(True)
            page.setFrameShape(QFrame.Shape.NoFrame)
            inner = QWidget()
            inner_layout = QVBoxLayout(inner)
            inner_layout.setContentsMargins(24, 20, 24, 20)
            inner_layout.setSpacing(16)
            builder(inner_layout)
            inner_layout.addStretch()
            page.setWidget(inner)
            self._stack.addWidget(page)

        self._nav.currentRowChanged.connect(self._stack.setCurrentIndex)
        self._nav.setCurrentRow(0)

        # Button row
        btn_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Apply |
            QDialogButtonBox.StandardButton.Ok    |
            QDialogButtonBox.StandardButton.Cancel |
            QDialogButtonBox.StandardButton.Reset
        )
        btn_box.accepted.connect(self._on_ok)
        btn_box.rejected.connect(self.reject)
        btn_box.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self._on_apply)
        btn_box.button(QDialogButtonBox.StandardButton.Reset).clicked.connect(self._on_reset)

        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        right_layout.addWidget(self._stack, stretch=1)

        btn_container = QWidget()
        bc_layout = QHBoxLayout(btn_container)
        bc_layout.setContentsMargins(16, 8, 16, 12)
        bc_layout.addStretch()
        bc_layout.addWidget(btn_box)
        right_layout.addWidget(btn_container)

        layout.addWidget(self._nav)
        layout.addLayout(right_layout, stretch=1)

        self._widgets: dict[str, QWidget] = {}

    # ── Page builders ─────────────────────────────────────────────────────

    def _page_general(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>General</b>"))

        g_startup = QGroupBox("Startup")
        f = QFormLayout(g_startup)
        self._widgets["startup_page"] = self._combo(
            ["home", "blank", "restore"], "startup_page")
        self._widgets["home_url"] = self._line("home_url")
        self._widgets["new_tab_page"] = self._combo(
            ["home", "blank"], "new_tab_page")
        f.addRow("On startup:", self._widgets["startup_page"])
        f.addRow("Home URL:", self._widgets["home_url"])
        f.addRow("New tab opens:", self._widgets["new_tab_page"])
        layout.addWidget(g_startup)

        g_tabs = QGroupBox("Tabs")
        f2 = QFormLayout(g_tabs)
        self._widgets["close_tab_policy"] = self._combo(
            ["navigate_home", "close_window"], "close_tab_policy")
        f2.addRow("Last tab closes:", self._widgets["close_tab_policy"])
        layout.addWidget(g_tabs)

        g_save = QGroupBox("Data")
        f3 = QVBoxLayout(g_save)
        self._widgets["save_history"] = self._check("save_history", "Save browsing history")
        self._widgets["restore_session"] = self._check("restore_session", "Restore session on startup")
        f3.addWidget(self._widgets["save_history"])
        f3.addWidget(self._widgets["restore_session"])
        layout.addWidget(g_save)

    def _page_appearance(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>Appearance</b>"))

        g_theme = QGroupBox("Theme")
        f = QFormLayout(g_theme)
        self._widgets["theme"] = self._combo(
            ["dark", "light", "system"], "theme")
        self._widgets["accent_color"] = self._color_btn("accent_color")
        f.addRow("Color theme:", self._widgets["theme"])
        f.addRow("Accent color:", self._widgets["accent_color"])
        layout.addWidget(g_theme)

        g_font = QGroupBox("Font")
        f2 = QFormLayout(g_font)
        self._widgets["font_family"] = self._font_btn("font_family")
        self._widgets["font_size"]   = self._spin("font_size", 8, 32)
        f2.addRow("Font:", self._widgets["font_family"])
        f2.addRow("Font size:", self._widgets["font_size"])
        layout.addWidget(g_font)

        g_layout = QGroupBox("Layout")
        f3 = QFormLayout(g_layout)
        self._widgets["tab_position"] = self._combo(
            ["left", "top"], "tab_position")
        self._widgets["tab_width"] = self._spin("tab_width", 120, 340)
        self._widgets["compact_toolbar"] = self._check(
            "compact_toolbar", "Compact toolbar")
        self._widgets["show_bookmarks_bar"] = self._check(
            "show_bookmarks_bar", "Show bookmarks bar")
        self._widgets["show_status_bar"] = self._check(
            "show_status_bar", "Show status bar")
        f3.addRow("Tab position:", self._widgets["tab_position"])
        f3.addRow("Tab panel width:", self._widgets["tab_width"])
        f3.addRow("", self._widgets["compact_toolbar"])
        f3.addRow("", self._widgets["show_bookmarks_bar"])
        f3.addRow("", self._widgets["show_status_bar"])
        layout.addWidget(g_layout)

        g_misc = QGroupBox("Misc")
        f4 = QFormLayout(g_misc)
        self._widgets["zoom_default"] = self._spin("zoom_default", 25, 500)
        self._widgets["window_opacity"] = self._slider("window_opacity", 30, 100)
        f4.addRow("Default zoom (%):", self._widgets["zoom_default"])
        f4.addRow("Window opacity:", self._widgets["window_opacity"])
        layout.addWidget(g_misc)

    def _page_privacy(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>Privacy & Security</b>"))

        g_web = QGroupBox("Web Content")
        v = QVBoxLayout(g_web)
        for key, label in [
            ("javascript_enabled",  "Enable JavaScript"),
            ("block_popups",        "Block pop-up windows"),
            ("do_not_track",        "Send 'Do Not Track' header"),
            ("save_passwords",      "Offer to save passwords (future)"),
        ]:
            self._widgets[key] = self._check(key, label)
            v.addWidget(self._widgets[key])
        layout.addWidget(g_web)

        g_cookies = QGroupBox("Cookies")
        f = QFormLayout(g_cookies)
        self._widgets["cookies_policy"] = self._combo(
            ["all", "no_third_party", "none"], "cookies_policy")
        f.addRow("Accept cookies:", self._widgets["cookies_policy"])
        layout.addWidget(g_cookies)

        g_webrtc = QGroupBox("WebRTC")
        f2 = QFormLayout(g_webrtc)
        self._widgets["webrtc_policy"] = self._combo(
            ["default", "disable_non_proxied_udp", "disable_udp"],
            "webrtc_policy"
        )
        f2.addRow("WebRTC IP policy:", self._widgets["webrtc_policy"])
        layout.addWidget(g_webrtc)

    def _page_downloads(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>Downloads</b>"))

        g = QGroupBox("Download Location")
        f = QFormLayout(g)
        self._widgets["downloads_dir"] = self._line("downloads_dir")
        self._widgets["ask_download_path"] = self._check(
            "ask_download_path", "Always ask where to save files")
        f.addRow("Save to:", self._widgets["downloads_dir"])
        f.addRow("", self._widgets["ask_download_path"])
        layout.addWidget(g)

    def _page_search(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>Search</b>"))

        g = QGroupBox("Search Engine")
        f = QFormLayout(g)
        self._widgets["search_engine"] = self._combo(
            list(SEARCH_ENGINES.keys()), "search_engine")
        self._widgets["search_url_custom"] = self._line("search_url_custom")
        self._widgets["search_url_custom"].setPlaceholderText(
            "https://example.com/search?q={}")
        f.addRow("Engine:", self._widgets["search_engine"])
        f.addRow("Custom URL (use {} for query):", self._widgets["search_url_custom"])
        layout.addWidget(g)

    def _page_performance(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>Performance</b>"))

        g = QGroupBox("Rendering")
        v = QVBoxLayout(g)
        self._widgets["hardware_accel"] = self._check(
            "hardware_accel", "Use hardware acceleration (requires restart)")
        v.addWidget(self._widgets["hardware_accel"])
        layout.addWidget(g)

        g2 = QGroupBox("Cache")
        f = QFormLayout(g2)
        self._widgets["cache_size_mb"] = self._spin("cache_size_mb", 64, 4096)
        f.addRow("Max cache size (MB):", self._widgets["cache_size_mb"])
        layout.addWidget(g2)

        g3 = QGroupBox("Scrolling")
        f2 = QFormLayout(g3)
        self._widgets["scroll_speed"] = self._spin("scroll_speed", 1, 10)
        f2.addRow("Scroll speed (1–10):", self._widgets["scroll_speed"])
        layout.addWidget(g3)

    def _page_advanced(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>Advanced</b>"))

        g_ua = QGroupBox("User Agent")
        f = QFormLayout(g_ua)
        self._widgets["user_agent_override"] = self._line("user_agent_override")
        self._widgets["user_agent_override"].setPlaceholderText(
            "Leave blank to use Chromium default")
        f.addRow("Custom user agent:", self._widgets["user_agent_override"])
        layout.addWidget(g_ua)

        g_spell = QGroupBox("Spell Check")
        f2 = QFormLayout(g_spell)
        self._widgets["spell_check"] = self._check("spell_check", "Enable spell checking")
        self._widgets["spell_check_lang"] = self._line("spell_check_lang")
        f2.addRow("", self._widgets["spell_check"])
        f2.addRow("Language code:", self._widgets["spell_check_lang"])
        layout.addWidget(g_spell)

        g_proxy = QGroupBox("Proxy")
        f3 = QFormLayout(g_proxy)
        self._widgets["proxy_mode"] = self._combo(
            ["none", "system", "manual"], "proxy_mode")
        self._widgets["proxy_host"] = self._line("proxy_host")
        self._widgets["proxy_port"] = self._spin("proxy_port", 1, 65535)
        f3.addRow("Mode:", self._widgets["proxy_mode"])
        f3.addRow("Host:", self._widgets["proxy_host"])
        f3.addRow("Port:", self._widgets["proxy_port"])
        layout.addWidget(g_proxy)

        g_css = QGroupBox("Custom CSS Injection")
        vc = QVBoxLayout(g_css)
        hint = QLabel("CSS applied to every page after load.")
        hint.setStyleSheet("color: #64748B; font-size: 11px;")
        self._widgets["custom_css"] = QTextEdit()
        self._widgets["custom_css"].setPlainText(
            self._settings.get("custom_css", ""))
        self._widgets["custom_css"].setFixedHeight(100)
        vc.addWidget(hint)
        vc.addWidget(self._widgets["custom_css"])
        layout.addWidget(g_css)

        g_devtools = QGroupBox("Developer Tools")
        f4 = QFormLayout(g_devtools)
        self._widgets["devtools_position"] = self._combo(
            ["bottom", "right", "window"], "devtools_position")
        f4.addRow("DevTools position:", self._widgets["devtools_position"])
        layout.addWidget(g_devtools)

        g_reader = QGroupBox("Reader Mode")
        vr = QVBoxLayout(g_reader)
        self._widgets["enable_reader_mode"] = self._check(
            "enable_reader_mode", "Enable reader mode toggle button")
        vr.addWidget(self._widgets["enable_reader_mode"])
        layout.addWidget(g_reader)

    def _page_shortcuts(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>Keyboard Shortcuts</b>"))
        shortcuts = [
            ("Ctrl+T",       "New tab"),
            ("Ctrl+W",       "Close tab"),
            ("Ctrl+R / F5",  "Reload"),
            ("Ctrl+Shift+R", "Hard reload (bypass cache)"),
            ("Ctrl+H",       "Home"),
            ("Ctrl+L",       "Focus address bar"),
            ("Ctrl+F",       "Find in page"),
            ("Ctrl+D",       "Bookmark current page"),
            ("Ctrl++",       "Zoom in"),
            ("Ctrl+-",       "Zoom out"),
            ("Ctrl+0",       "Reset zoom"),
            ("Ctrl+P",       "Print"),
            ("Ctrl+S",       "Save page"),
            ("Ctrl+U",       "View page source"),
            ("Ctrl+J",       "Downloads"),
            ("Ctrl+Shift+H", "History"),
            ("Ctrl+Shift+B", "Bookmarks"),
            ("Ctrl+M",       "Mute tab"),
            ("F11",          "Toggle fullscreen"),
            ("F12",          "Developer tools"),
            ("Alt+Left",     "Back"),
            ("Alt+Right",    "Forward"),
            ("Esc",          "Stop / close find bar"),
        ]
        tree = QTreeWidget()
        tree.setHeaderLabels(["Shortcut", "Action"])
        tree.setColumnWidth(0, 180)
        tree.setAlternatingRowColors(True)
        for sc, desc in shortcuts:
            QTreeWidgetItem(tree, [sc, desc])
        layout.addWidget(tree)

    def _page_about(self, layout: QVBoxLayout):
        layout.addWidget(QLabel("<b style='font-size:16px'>About Silk Browser</b>"))
        info = QLabel(
            "<br>"
            "<b style='font-size:22px'>🪡 Silk Browser</b><br><br>"
            "<span style='color:#94A3B8'>Version 2.0.0</span><br><br>"
            "Built with Python · PyQt6 · QtWebEngine (Chromium)<br><br>"
            "<span style='color:#64748B; font-size:12px'>"
            "© 2025 SilkDev — MIT License<br>"
            "Chromium is © The Chromium Authors"
            "</span>"
        )
        info.setTextFormat(Qt.TextFormat.RichText)
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)

        btn_oss = QPushButton("Open Source Licenses")
        btn_oss.setObjectName("navBtn")
        btn_oss.clicked.connect(lambda: QMessageBox.information(
            self, "Licenses",
            "PyQt6 — GPL v3 / Commercial\n"
            "Chromium — BSD / Various\n"
            "Python — PSF\n"
        ))
        layout.addWidget(btn_oss, alignment=Qt.AlignmentFlag.AlignCenter)

    # ── Helper widget factories ───────────────────────────────────────────

    def _combo(self, options: list[str], key: str) -> QComboBox:
        cb = QComboBox()
        cb.addItems(options)
        current = self._settings.get(key, options[0])
        idx = cb.findText(str(current))
        if idx >= 0:
            cb.setCurrentIndex(idx)
        return cb

    def _check(self, key: str, label: str) -> QCheckBox:
        cb = QCheckBox(label)
        cb.setChecked(bool(self._settings.get(key, False)))
        return cb

    def _line(self, key: str) -> QLineEdit:
        le = QLineEdit()
        le.setText(str(self._settings.get(key, "")))
        return le

    def _spin(self, key: str, min_v: int, max_v: int) -> QSpinBox:
        sb = QSpinBox()
        sb.setRange(min_v, max_v)
        sb.setValue(int(self._settings.get(key, min_v)))
        return sb

    def _slider(self, key: str, min_v: int, max_v: int) -> QSlider:
        sl = QSlider(Qt.Orientation.Horizontal)
        sl.setRange(min_v, max_v)
        sl.setValue(int(self._settings.get(key, max_v)))
        return sl

    def _color_btn(self, key: str) -> QPushButton:
        btn = QPushButton()
        color = self._settings.get(key, "#6C8EF7")
        btn.setStyleSheet(f"background:{color};border-radius:6px;min-width:80px;")
        btn.setFixedHeight(28)
        btn.setText(color)
        def pick():
            c = QColorDialog.getColor(QColor(btn.text()), self)
            if c.isValid():
                btn.setText(c.name())
                btn.setStyleSheet(
                    f"background:{c.name()};border-radius:6px;min-width:80px;")
        btn.clicked.connect(pick)
        return btn

    def _font_btn(self, key: str) -> QPushButton:
        current = self._settings.get(key, "Segoe UI")
        btn = QPushButton(current)
        btn.setFixedHeight(28)
        def pick():
            font, ok = QFontDialog.getFont(QFont(btn.text()), self)
            if ok:
                btn.setText(font.family())
        btn.clicked.connect(pick)
        return btn

    # ── Apply / OK / Reset ────────────────────────────────────────────────

    def _collect(self):
        """Write widget values back into settings manager."""
        simple_map = {
            "startup_page":       ("combo",   "startup_page"),
            "home_url":           ("line",    "home_url"),
            "new_tab_page":       ("combo",   "new_tab_page"),
            "close_tab_policy":   ("combo",   "close_tab_policy"),
            "save_history":       ("check",   "save_history"),
            "restore_session":    ("check",   "restore_session"),
            "theme":              ("combo",   "theme"),
            "accent_color":       ("text",    "accent_color"),
            "font_family":        ("text",    "font_family"),
            "font_size":          ("spin",    "font_size"),
            "tab_position":       ("combo",   "tab_position"),
            "tab_width":          ("spin",    "tab_width"),
            "compact_toolbar":    ("check",   "compact_toolbar"),
            "show_bookmarks_bar": ("check",   "show_bookmarks_bar"),
            "show_status_bar":    ("check",   "show_status_bar"),
            "zoom_default":       ("spin",    "zoom_default"),
            "window_opacity":     ("slider",  "window_opacity"),
            "javascript_enabled": ("check",   "javascript_enabled"),
            "block_popups":       ("check",   "block_popups"),
            "do_not_track":       ("check",   "do_not_track"),
            "save_passwords":     ("check",   "save_passwords"),
            "cookies_policy":     ("combo",   "cookies_policy"),
            "webrtc_policy":      ("combo",   "webrtc_policy"),
            "downloads_dir":      ("line",    "downloads_dir"),
            "ask_download_path":  ("check",   "ask_download_path"),
            "search_engine":      ("combo",   "search_engine"),
            "search_url_custom":  ("line",    "search_url_custom"),
            "hardware_accel":     ("check",   "hardware_accel"),
            "cache_size_mb":      ("spin",    "cache_size_mb"),
            "scroll_speed":       ("spin",    "scroll_speed"),
            "user_agent_override":("line",    "user_agent_override"),
            "spell_check":        ("check",   "spell_check"),
            "spell_check_lang":   ("line",    "spell_check_lang"),
            "proxy_mode":         ("combo",   "proxy_mode"),
            "proxy_host":         ("line",    "proxy_host"),
            "proxy_port":         ("spin",    "proxy_port"),
            "devtools_position":  ("combo",   "devtools_position"),
            "enable_reader_mode": ("check",   "enable_reader_mode"),
        }
        for key, (wtype, _) in simple_map.items():
            w = self._widgets.get(key)
            if w is None:
                continue
            if wtype == "combo":
                self._settings.set(key, w.currentText())
            elif wtype == "check":
                self._settings.set(key, w.isChecked())
            elif wtype in ("line", "text"):
                self._settings.set(key, w.text())
            elif wtype == "spin":
                self._settings.set(key, w.value())
            elif wtype == "slider":
                self._settings.set(key, w.value())

        # Special: custom_css is a QTextEdit
        if "custom_css" in self._widgets:
            self._settings.set("custom_css",
                                self._widgets["custom_css"].toPlainText())

        self._settings.save()

    def _on_apply(self):
        self._collect()
        self.settings_applied.emit()

    def _on_ok(self):
        self._collect()
        self.settings_applied.emit()
        self.accept()

    def _on_reset(self):
        reply = QMessageBox.question(
            self, "Reset Settings",
            "Reset ALL settings to defaults?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._settings.reset()
            self.settings_applied.emit()
            self.accept()


# ──────────────────────────────────────────────────────────────────────────────
# SIDE TAB PANEL
# ──────────────────────────────────────────────────────────────────────────────
class SideTabPanel(QWidget):
    """
    Vertical tab list shown on the left side of the browser.
    Each entry shows tab title + optional favicon placeholder.
    """
    tab_selected   = pyqtSignal(int)   # user clicked a tab row
    tab_close_req  = pyqtSignal(int)   # user right-clicked → close
    new_tab_req    = pyqtSignal()
    pin_tab_req    = pyqtSignal(int)

    def __init__(self, settings: SettingsManager, parent=None):
        super().__init__(parent)
        self.setObjectName("sidePanel")
        self._settings = settings
        self._collapsed = False

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Panel header ──────────────────────────────────────────────────
        header = QWidget()
        header.setObjectName("sidePanel")
        header.setFixedHeight(40)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(6, 4, 6, 4)

        self._logo = QLabel("🍃")
        self._logo.setStyleSheet("font-size:16px; padding: 0 4px;")

        self._tab_count = QLabel("0 tabs")
        self._tab_count.setObjectName("tabCounter")

        btn_new = QPushButton("+")
        btn_new.setObjectName("newTabBtn")
        btn_new.setToolTip("New Tab (Ctrl+T)")
        btn_new.setFixedSize(QSize(26, 26))
        btn_new.clicked.connect(self.new_tab_req)

        self._btn_collapse = QPushButton("◀")
        self._btn_collapse.setObjectName("collapseBtn")
        self._btn_collapse.setToolTip("Collapse sidebar")
        self._btn_collapse.setFixedSize(QSize(22, 22))
        self._btn_collapse.clicked.connect(self.toggle_collapse)

        hl.addWidget(self._logo)
        hl.addWidget(self._tab_count, stretch=1)
        hl.addWidget(btn_new)
        hl.addWidget(self._btn_collapse)

        # ── Tab list ──────────────────────────────────────────────────────
        self._list = QListWidget()
        self._list.setObjectName("sideTabList")
        self._list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._list.customContextMenuRequested.connect(self._context_menu)
        self._list.currentRowChanged.connect(self.tab_selected)
        self._list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)

        root.addWidget(header)
        root.addWidget(self._list, stretch=1)

        self._update_width()

    def _update_width(self):
        w = self._settings.get("tab_width", 200)
        self.setFixedWidth(w if not self._collapsed else 40)

    def toggle_collapse(self):
        self._collapsed = not self._collapsed
        self._list.setVisible(not self._collapsed)
        self._tab_count.setVisible(not self._collapsed)
        self._btn_collapse.setText("▶" if self._collapsed else "◀")
        self._update_width()

    def add_tab(self, title: str, index: int = -1) -> int:
        item = QListWidgetItem(self._icon_for(title), title)
        item.setToolTip(title)
        if index < 0 or index >= self._list.count():
            self._list.addItem(item)
            idx = self._list.count() - 1
        else:
            self._list.insertItem(index, item)
            idx = index
        self._refresh_count()
        return idx

    def remove_tab(self, index: int):
        self._list.takeItem(index)
        self._refresh_count()

    def update_tab_title(self, index: int, title: str):
        item = self._list.item(index)
        if item:
            display = (title[:26] + "…") if len(title) > 26 else title
            item.setText(display)
            item.setToolTip(title)
            item.setIcon(self._icon_for(title))

    def set_current(self, index: int):
        self._list.blockSignals(True)
        self._list.setCurrentRow(index)
        self._list.blockSignals(False)

    def current_index(self) -> int:
        return self._list.currentRow()

    def count(self) -> int:
        return self._list.count()

    def _refresh_count(self):
        n = self._list.count()
        self._tab_count.setText(f"{n} tab{'s' if n != 1 else ''}")

    def _icon_for(self, title: str) -> QIcon:
        # Placeholder: emoji-based icon by content type
        return QIcon()

    def _context_menu(self, pos: QPoint):
        idx = self._list.row(self._list.itemAt(pos))
        if idx < 0:
            return
        menu = QMenu(self)
        act_close    = menu.addAction("Close Tab")
        act_pin      = menu.addAction("Pin Tab")
        menu.addSeparator()
        act_new      = menu.addAction("New Tab")
        act_dup      = menu.addAction("Duplicate Tab")
        chosen = menu.exec(self._list.mapToGlobal(pos))
        if chosen == act_close:
            self.tab_close_req.emit(idx)
        elif chosen == act_pin:
            self.pin_tab_req.emit(idx)
        elif chosen == act_new:
            self.new_tab_req.emit()
        elif chosen == act_dup:
            # Signal is re-used; window handles it
            self.tab_selected.emit(idx)


# ──────────────────────────────────────────────────────────────────────────────
# BOOKMARKS BAR WIDGET
# ──────────────────────────────────────────────────────────────────────────────
class BookmarksBar(QWidget):
    open_url = pyqtSignal(str)

    def __init__(self, bm_manager: BookmarksManager, parent=None):
        super().__init__(parent)
        self.setObjectName("bookmarksBar")
        self._manager = bm_manager

        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(6, 2, 6, 2)
        self._layout.setSpacing(2)
        self._layout.addStretch()

        self.refresh()

    def refresh(self):
        # Remove all except trailing stretch
        while self._layout.count() > 1:
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for bm in self._manager.all()[:20]:
            btn = QPushButton(bm.get("title", "")[:20])
            btn.setObjectName("bookmarkBtn")
            btn.setToolTip(bm.get("url", ""))
            url = bm.get("url", "")
            btn.clicked.connect(lambda _, u=url: self.open_url.emit(u))
            self._layout.insertWidget(self._layout.count() - 1, btn)


# ──────────────────────────────────────────────────────────────────────────────
# MAIN BROWSER WINDOW
# ──────────────────────────────────────────────────────────────────────────────
class BrowserWindow(QMainWindow):
    """
    Main application window.

    Layout (left-to-right for side-tab mode):
        [SideTabPanel] | [content area]
                            [Toolbar]
                            [BookmarksBar (optional)]
                            [ProgressBar]
                            [QStackedWidget (one BrowserTab per tab)]
    """

    def __init__(self):
        super().__init__()
        self._settings  = SettingsManager()
        self._bookmarks = BookmarksManager()
        self._history   = HistoryManager(self._settings)
        self._tabs: list[BrowserTab] = []
        self._current_idx = -1

        self.setWindowTitle("Silk Browser")
        self.resize(1400, 860)
        self.setMinimumSize(QSize(900, 560))

        # Apply window opacity
        opacity = self._settings.get("window_opacity", 100)
        self.setWindowOpacity(opacity / 100.0)

        # ── Central widget ─────────────────────────────────────────────────
        central = QWidget()
        self.setCentralWidget(central)
        self._main_h = QHBoxLayout(central)
        self._main_h.setContentsMargins(0, 0, 0, 0)
        self._main_h.setSpacing(0)

        # ── Side tab panel ─────────────────────────────────────────────────
        self._side_panel = SideTabPanel(self._settings, self)
        self._side_panel.tab_selected.connect(self._switch_to_tab)
        self._side_panel.tab_close_req.connect(self.close_tab)
        self._side_panel.new_tab_req.connect(lambda: self.new_tab())
        self._side_panel.pin_tab_req.connect(self._pin_tab)

        # ── Right area (toolbar + content) ─────────────────────────────────
        right_container = QWidget()
        self._right_v = QVBoxLayout(right_container)
        self._right_v.setContentsMargins(0, 0, 0, 0)
        self._right_v.setSpacing(0)

        self._main_h.addWidget(self._side_panel)
        self._main_h.addWidget(right_container, stretch=1)

        # ── Toolbar ────────────────────────────────────────────────────────
        self._build_toolbar()

        # ── Bookmarks bar ──────────────────────────────────────────────────
        self._bookmarks_bar = BookmarksBar(self._bookmarks)
        self._bookmarks_bar.open_url.connect(self._navigate_current)
        self._right_v.addWidget(self._bookmarks_bar)
        self._bookmarks_bar.setVisible(
            self._settings.get("show_bookmarks_bar", False))

        # ── Progress bar ───────────────────────────────────────────────────
        self._progress_bar = QProgressBar()
        self._progress_bar.setFixedHeight(2)
        self._progress_bar.setTextVisible(False)
        self._progress_bar.setRange(0, 100)
        self._progress_bar.hide()
        self._right_v.addWidget(self._progress_bar)

        # ── Tab content stack ──────────────────────────────────────────────
        self._stack = QStackedWidget()
        self._stack.setObjectName("contentStack")
        self._right_v.addWidget(self._stack, stretch=1)

        # ── Status bar ─────────────────────────────────────────────────────
        self._status_bar = QStatusBar()
        self._status_bar.setSizeGripEnabled(True)
        self.setStatusBar(self._status_bar)

        # Zoom label in status bar
        self._zoom_label = QLabel("100%")
        self._zoom_label.setObjectName("zoomLabel")
        self._status_bar.addPermanentWidget(self._zoom_label)

        self._status_bar.setVisible(
            self._settings.get("show_status_bar", True))

        # ── Downloads panel (lazy) ─────────────────────────────────────────
        self._downloads_panel: DownloadsPanel | None = None

        # ── Keyboard shortcuts ─────────────────────────────────────────────
        self._setup_shortcuts()

        # ── Apply full theme ───────────────────────────────────────────────
        self._apply_theme()

        # ── Download handler ───────────────────────────────────────────────
        QWebEngineProfile.defaultProfile().downloadRequested.connect(
            self._on_download_requested
        )

        # ── Open first tab ─────────────────────────────────────────────────
        startup = self._settings.get("startup_page", "home")
        if startup == "restore":
            restored = self._load_session()
            if not restored:
                self.new_tab(self._settings.get("home_url", "https://www.google.com"))
        elif startup == "blank":
            self.new_tab("about:blank")
        else:
            self.new_tab(self._settings.get("home_url", "https://www.google.com"))

    # ══════════════════════════════════════════════════════════════════════
    # TOOLBAR BUILD
    # ══════════════════════════════════════════════════════════════════════

    def _build_toolbar(self):
        self._toolbar = QToolBar("Navigation", self)
        self._toolbar.setMovable(False)
        self._toolbar.setFloatable(False)

        compact = self._settings.get("compact_toolbar", False)
        icon_sz = 14 if compact else 16
        self._toolbar.setIconSize(QSize(icon_sz, icon_sz))

        def nav_btn(label: str, tooltip: str) -> QPushButton:
            btn = QPushButton(label)
            btn.setObjectName("navBtn")
            btn.setToolTip(tooltip)
            btn.setFlat(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            return btn

        self._btn_back    = nav_btn("◀",  "Back (Alt+←)")
        self._btn_forward = nav_btn("▶",  "Forward (Alt+→)")
        self._btn_reload  = nav_btn("↻",  "Reload (Ctrl+R)")
        self._btn_home    = nav_btn("⌂",  "Home (Ctrl+H)")

        self._toolbar.addWidget(self._btn_back)
        self._toolbar.addWidget(self._btn_forward)
        self._toolbar.addWidget(self._btn_reload)
        self._toolbar.addWidget(self._btn_home)
        self._toolbar.addSeparator()

        # ── Address bar ───────────────────────────────────────────────────
        self._address_bar = QLineEdit()
        self._address_bar.setObjectName("addressBar")
        self._address_bar.setPlaceholderText("Search or type a URL…")
        self._address_bar.setClearButtonEnabled(True)
        self._address_bar.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._address_bar.setMinimumHeight(32)
        self._toolbar.addWidget(self._address_bar)
        self._toolbar.addSeparator()

        # ── Bookmark star ──────────────────────────────────────────────────
        self._btn_bookmark = nav_btn("☆", "Bookmark this page (Ctrl+D)")

        # ── Zoom controls ──────────────────────────────────────────────────
        self._btn_zoom_out = nav_btn("−", "Zoom Out (Ctrl+-)")
        self._btn_zoom_in  = nav_btn("+", "Zoom In (Ctrl++)")

        # ── Reader mode ────────────────────────────────────────────────────
        self._btn_reader = nav_btn("📖", "Toggle Reader Mode")
        self._btn_reader.setVisible(
            self._settings.get("enable_reader_mode", True))

        # ── Mute button ────────────────────────────────────────────────────
        self._btn_mute = nav_btn("🔊", "Mute Tab (Ctrl+M)")

        # ── Main options menu button ───────────────────────────────────────
        self._btn_menu = QPushButton("⋮")
        self._btn_menu.setObjectName("menuBtn")
        self._btn_menu.setToolTip("Browser menu")
        self._btn_menu.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_menu.setCheckable(False)

        self._toolbar.addWidget(self._btn_bookmark)
        self._toolbar.addWidget(self._btn_zoom_out)
        self._toolbar.addWidget(self._btn_zoom_in)
        self._toolbar.addWidget(self._btn_reader)
        self._toolbar.addWidget(self._btn_mute)
        self._toolbar.addSeparator()
        self._toolbar.addWidget(self._btn_menu)

        # ── Wire signals ──────────────────────────────────────────────────
        self._btn_back.clicked.connect(self._go_back)
        self._btn_forward.clicked.connect(self._go_forward)
        self._btn_reload.clicked.connect(self._reload_or_stop)
        self._btn_home.clicked.connect(self._go_home)
        self._btn_bookmark.clicked.connect(self._toggle_bookmark)
        self._btn_zoom_in.clicked.connect(self._zoom_in)
        self._btn_zoom_out.clicked.connect(self._zoom_out)
        self._btn_reader.clicked.connect(self._toggle_reader)
        self._btn_mute.clicked.connect(self._toggle_mute)
        self._btn_menu.clicked.connect(self._show_main_menu)
        self._address_bar.returnPressed.connect(self._navigate_to_address)

        self._right_v.addWidget(self._toolbar)

    # ══════════════════════════════════════════════════════════════════════
    # MAIN MENU  (⋮ button)
    # ══════════════════════════════════════════════════════════════════════

    def _show_main_menu(self):
        menu = QMenu(self)

        # ── Navigation ────────────────────────────────────────────────────
        act_new_tab   = menu.addAction("🆕  New Tab\t\t\tCtrl+T")
        act_new_win   = menu.addAction("🪟  New Window")
        act_close_tab = menu.addAction("✕   Close Tab\t\t\tCtrl+W")
        menu.addSeparator()

        # ── View ──────────────────────────────────────────────────────────
        act_zoom_in   = menu.addAction("🔍+  Zoom In\t\t\t\tCtrl++")
        act_zoom_out  = menu.addAction("🔍−  Zoom Out\t\t\tCtrl+-")
        act_zoom_rst  = menu.addAction("🔍   Reset Zoom\t\t\tCtrl+0")
        menu.addSeparator()
        act_fullscreen = menu.addAction("⛶   Fullscreen\t\t\tF11")
        act_reader    = menu.addAction("📖  Reader Mode")
        act_mute      = menu.addAction("🔇  Mute / Unmute Tab\tCtrl+M")
        menu.addSeparator()

        # ── Tools ─────────────────────────────────────────────────────────
        act_find      = menu.addAction("🔎  Find in Page\t\t\tCtrl+F")
        act_print     = menu.addAction("🖨   Print…\t\t\t\tCtrl+P")
        act_save      = menu.addAction("💾  Save Page As…\t\tCtrl+S")
        act_source    = menu.addAction("🧾  View Page Source\tCtrl+U")
        act_screenshot= menu.addAction("📷  Screenshot Page")
        menu.addSeparator()

        # ── Browser panels ────────────────────────────────────────────────
        act_bookmarks = menu.addAction("⭐  Bookmarks\t\t\tCtrl+Shift+B")
        act_history   = menu.addAction("🕒  History\t\t\t\tCtrl+Shift+H")
        act_downloads = menu.addAction("📥  Downloads\t\t\tCtrl+J")
        menu.addSeparator()

        # ── Settings / Dev ────────────────────────────────────────────────
        act_settings  = menu.addAction("⚙   Settings")
        act_devtools  = menu.addAction("🔧  Developer Tools\t\tF12")
        menu.addSeparator()

        act_about     = menu.addAction("ℹ   About Silk Browser")

        # ── Show ──────────────────────────────────────────────────────────
        pos = self._btn_menu.mapToGlobal(
            QPoint(0, self._btn_menu.height() + 2))
        chosen = menu.exec(pos)

        if chosen == act_new_tab:
            self.new_tab()
        elif chosen == act_new_win:
            self._open_new_window()
        elif chosen == act_close_tab:
            self.close_tab(self._current_idx)
        elif chosen == act_zoom_in:
            self._zoom_in()
        elif chosen == act_zoom_out:
            self._zoom_out()
        elif chosen == act_zoom_rst:
            self._zoom_reset()
        elif chosen == act_fullscreen:
            self._toggle_fullscreen()
        elif chosen == act_reader:
            self._toggle_reader()
        elif chosen == act_mute:
            self._toggle_mute()
        elif chosen == act_find:
            self._toggle_find()
        elif chosen == act_print:
            self._print_page()
        elif chosen == act_save:
            self._save_page()
        elif chosen == act_source:
            self._view_source()
        elif chosen == act_screenshot:
            self._screenshot()
        elif chosen == act_bookmarks:
            self._show_bookmarks()
        elif chosen == act_history:
            self._show_history()
        elif chosen == act_downloads:
            self._show_downloads()
        elif chosen == act_settings:
            self._show_settings()
        elif chosen == act_devtools:
            self._toggle_devtools()
        elif chosen == act_about:
            self._show_about()

    # ══════════════════════════════════════════════════════════════════════
    # KEYBOARD SHORTCUTS
    # ══════════════════════════════════════════════════════════════════════

    def _setup_shortcuts(self):
        def add(seq: str, slot):
            a = QAction(self)
            a.setShortcut(QKeySequence(seq))
            a.triggered.connect(slot)
            self.addAction(a)

        add("Ctrl+T",       lambda: self.new_tab())
        add("Ctrl+W",       lambda: self.close_tab(self._current_idx))
        add("Ctrl+R",       self._reload_or_stop)
        add("Ctrl+Shift+R", self._hard_reload)
        add("F5",           self._reload_or_stop)
        add("Ctrl+H",       self._go_home)
        add("Ctrl+L",       self._focus_address_bar)
        add("Ctrl+F",       self._toggle_find)
        add("Ctrl+D",       self._toggle_bookmark)
        add("Ctrl++",       self._zoom_in)
        add("Ctrl+=",       self._zoom_in)
        add("Ctrl+-",       self._zoom_out)
        add("Ctrl+0",       self._zoom_reset)
        add("Ctrl+P",       self._print_page)
        add("Ctrl+S",       self._save_page)
        add("Ctrl+U",       self._view_source)
        add("Ctrl+J",       self._show_downloads)
        add("Ctrl+Shift+H", self._show_history)
        add("Ctrl+Shift+B", self._show_bookmarks)
        add("Ctrl+M",       self._toggle_mute)
        add("F11",          self._toggle_fullscreen)
        add("F12",          self._toggle_devtools)
        add("Alt+Left",     self._go_back)
        add("Alt+Right",    self._go_forward)
        add("Esc",          self._escape)

        # Tab cycle with Ctrl+Tab / Ctrl+Shift+Tab
        add("Ctrl+Tab",       self._next_tab)
        add("Ctrl+Shift+Tab", self._prev_tab)

        # Numbered tab switch Ctrl+1..9
        for i in range(1, 10):
            n = i
            add(f"Ctrl+{i}", lambda _, idx=n - 1: self._switch_to_tab(idx))

    # ══════════════════════════════════════════════════════════════════════
    # TAB MANAGEMENT
    # ══════════════════════════════════════════════════════════════════════

    def new_tab(self, url: str = "") -> BrowserTab:
        if not url:
            new_tab_pref = self._settings.get("new_tab_page", "home")
            url = (self._settings.get("home_url", "https://www.google.com")
                   if new_tab_pref == "home" else "about:blank")

        tab = BrowserTab(url=url, settings=self._settings)

        # Wire signals
        view = tab.view
        view.loadStarted.connect(lambda t=tab: self._on_load_started(t))
        view.loadProgress.connect(lambda pct, t=tab: self._on_load_progress(t, pct))
        view.loadFinished.connect(lambda ok, t=tab: self._on_load_finished_tab(t, ok))
        view.titleChanged.connect(lambda title, t=tab: self._on_title_changed(t, title))
        view.urlChanged.connect(lambda qu, t=tab: self._on_url_changed(t, qu))
        view.page().linkHovered.connect(
            lambda u: self._status_bar.showMessage(u, 3000))

        # Add to internal list and stack
        self._tabs.append(tab)
        self._stack.addWidget(tab)
        idx = len(self._tabs) - 1

        # Add to side panel
        self._side_panel.add_tab("New Tab")

        # Switch to new tab
        self._switch_to_tab(idx)
        return tab

    def close_tab(self, index: int):
        if index < 0 or index >= len(self._tabs):
            return
        if len(self._tabs) == 1:
            policy = self._settings.get("close_tab_policy", "navigate_home")
            if policy == "close_window":
                self.close()
            else:
                self._tabs[0].navigate(
                    self._settings.get("home_url", "https://www.google.com"))
            return

        tab = self._tabs.pop(index)
        self._stack.removeWidget(tab)
        self._side_panel.remove_tab(index)
        tab.deleteLater()

        # Re-select a valid tab
        new_idx = min(index, len(self._tabs) - 1)
        self._current_idx = -1  # Force update
        self._switch_to_tab(new_idx)

    def _switch_to_tab(self, index: int):
        if index < 0 or index >= len(self._tabs):
            return
        self._current_idx = index
        self._stack.setCurrentWidget(self._tabs[index])
        self._side_panel.set_current(index)

        tab = self._tabs[index]
        url = tab.url
        if not url.startswith("data:"):
            self._address_bar.setText(url)
        title = tab.title
        self.setWindowTitle(f"{title} — Silk Browser" if title else "Silk Browser")
        self._sync_nav_buttons(tab)
        self._update_bookmark_star(url)
        self._update_zoom_label(tab.zoom_percent())
        # Update find bar page binding
        tab.find_bar.set_page(tab.page)

    def _current_tab(self) -> BrowserTab | None:
        if 0 <= self._current_idx < len(self._tabs):
            return self._tabs[self._current_idx]
        return None

    def _pin_tab(self, index: int):
        """Visual-only pin (marks tab title with 📌)."""
        item = self._side_panel._list.item(index)
        if item:
            t = item.text()
            if t.startswith("📌 "):
                item.setText(t[3:])
            else:
                item.setText("📌 " + t)

    def _next_tab(self):
        if self._tabs:
            self._switch_to_tab((self._current_idx + 1) % len(self._tabs))

    def _prev_tab(self):
        if self._tabs:
            self._switch_to_tab((self._current_idx - 1) % len(self._tabs))

    # ══════════════════════════════════════════════════════════════════════
    # LOAD SIGNAL HANDLERS
    # ══════════════════════════════════════════════════════════════════════

    def _on_load_started(self, tab: BrowserTab):
        if tab is not self._current_tab():
            return
        self._progress_bar.setValue(0)
        self._progress_bar.show()
        self._btn_reload.setText("✕")
        self._btn_reload.setToolTip("Stop (Esc)")

    def _on_load_progress(self, tab: BrowserTab, pct: int):
        if tab is not self._current_tab():
            return
        self._progress_bar.setValue(pct)

    def _on_load_finished_tab(self, tab: BrowserTab, ok: bool):
        if tab is not self._current_tab():
            pass
        else:
            self._progress_bar.hide()
            self._progress_bar.setValue(0)
            self._btn_reload.setText("↻")
            self._btn_reload.setToolTip("Reload (Ctrl+R)")
            self._sync_nav_buttons(tab)
        # Record history
        if ok:
            self._history.add(tab.title, tab.url)

    def _on_title_changed(self, tab: BrowserTab, title: str):
        idx = self._tabs.index(tab) if tab in self._tabs else -1
        if idx < 0:
            return
        self._side_panel.update_tab_title(idx, title)
        if tab is self._current_tab():
            self.setWindowTitle(
                f"{title} — Silk Browser" if title else "Silk Browser")

    def _on_url_changed(self, tab: BrowserTab, qurl: QUrl):
        if tab is not self._current_tab():
            return
        url = qurl.toString()
        if not url.startswith("data:"):
            self._address_bar.setText(url)
        self._sync_nav_buttons(tab)
        self._update_bookmark_star(url)

    def _sync_nav_buttons(self, tab: BrowserTab):
        hist = tab.view.history()
        self._btn_back.setEnabled(hist.canGoBack())
        self._btn_forward.setEnabled(hist.canGoForward())

    # ══════════════════════════════════════════════════════════════════════
    # NAVIGATION ACTIONS
    # ══════════════════════════════════════════════════════════════════════

    def _navigate_current(self, url: str):
        tab = self._current_tab()
        if tab:
            tab.navigate(url)

    def _navigate_to_address(self):
        text = self._address_bar.text().strip()
        if not text:
            return
        url = self._resolve_input(text)
        tab = self._current_tab()
        if tab:
            tab.navigate(url)

    def _resolve_input(self, text: str) -> str:
        if "://" in text:
            return text
        if "." in text and " " not in text:
            return "https://" + text
        engine = self._settings.get("search_engine", "Google")
        if engine == "Custom":
            template = self._settings.get("search_url_custom", "")
        else:
            template = SEARCH_ENGINES.get(engine, SEARCH_ENGINES["Google"])
        return template.format(text.replace(" ", "+"))

    def _go_back(self):
        tab = self._current_tab()
        if tab:
            tab.view.back()

    def _go_forward(self):
        tab = self._current_tab()
        if tab:
            tab.view.forward()

    def _reload_or_stop(self):
        tab = self._current_tab()
        if not tab:
            return
        if self._progress_bar.isVisible():
            tab.view.stop()
        else:
            tab.view.reload()

    def _hard_reload(self):
        tab = self._current_tab()
        if tab:
            tab.view.page().triggerAction(QWebEnginePage.WebAction.ReloadAndBypassCache)

    def _go_home(self):
        tab = self._current_tab()
        if tab:
            tab.navigate(self._settings.get("home_url", "https://www.google.com"))

    def _focus_address_bar(self):
        self._address_bar.setFocus()
        self._address_bar.selectAll()

    def _escape(self):
        tab = self._current_tab()
        if tab and tab.find_bar.isVisible():
            tab.find_bar.hide_bar()
        elif self._progress_bar.isVisible():
            self._reload_or_stop()

    # ══════════════════════════════════════════════════════════════════════
    # ZOOM
    # ══════════════════════════════════════════════════════════════════════

    def _zoom_in(self):
        tab = self._current_tab()
        if tab:
            tab.zoom_in()
            self._update_zoom_label(tab.zoom_percent())

    def _zoom_out(self):
        tab = self._current_tab()
        if tab:
            tab.zoom_out()
            self._update_zoom_label(tab.zoom_percent())

    def _zoom_reset(self):
        tab = self._current_tab()
        if tab:
            tab.zoom_reset()
            self._update_zoom_label(tab.zoom_percent())

    def _update_zoom_label(self, pct: int):
        self._zoom_label.setText(f"{pct}%")

    # ══════════════════════════════════════════════════════════════════════
    # BOOKMARKS
    # ══════════════════════════════════════════════════════════════════════

    def _toggle_bookmark(self):
        tab = self._current_tab()
        if not tab:
            return
        url = tab.url
        if self._bookmarks.contains(url):
            self._bookmarks.remove(url)
            self._btn_bookmark.setText("☆")
            self._status_bar.showMessage("Bookmark removed.", 2000)
        else:
            self._bookmarks.add(tab.title, url)
            self._btn_bookmark.setText("★")
            self._status_bar.showMessage("Bookmarked!", 2000)
        self._bookmarks_bar.refresh()

    def _update_bookmark_star(self, url: str):
        star = "★" if self._bookmarks.contains(url) else "☆"
        self._btn_bookmark.setText(star)

    def _show_bookmarks(self):
        dlg = BookmarksPanel(self._bookmarks, self)
        dlg.open_url.connect(self._navigate_current)
        dlg.show()

    # ══════════════════════════════════════════════════════════════════════
    # HISTORY
    # ══════════════════════════════════════════════════════════════════════

    def _show_history(self):
        dlg = HistoryPanel(self._history, self)
        dlg.open_url.connect(self._navigate_current)
        dlg.show()

    # ══════════════════════════════════════════════════════════════════════
    # READER / MUTE / FULLSCREEN
    # ══════════════════════════════════════════════════════════════════════

    def _toggle_reader(self):
        tab = self._current_tab()
        if tab:
            tab.toggle_reader_mode()

    def _toggle_mute(self):
        tab = self._current_tab()
        if tab:
            muted = tab.toggle_mute()
            self._btn_mute.setText("🔇" if muted else "🔊")
            self._btn_mute.setToolTip("Unmute Tab (Ctrl+M)" if muted else "Mute Tab (Ctrl+M)")

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    # ══════════════════════════════════════════════════════════════════════
    # FIND / DEVTOOLS / PRINT / SAVE / SOURCE / SCREENSHOT
    # ══════════════════════════════════════════════════════════════════════

    def _toggle_find(self):
        tab = self._current_tab()
        if not tab:
            return
        if tab.find_bar.isVisible():
            tab.find_bar.hide_bar()
        else:
            tab.find_bar.set_page(tab.page)
            tab.find_bar.show_bar()

    def _toggle_devtools(self):
        tab = self._current_tab()
        if not tab:
            return
        dev_view = QWebEngineView()
        tab.view.page().setDevToolsPage(dev_view.page())
        dlg = QDialog(self)
        dlg.setWindowTitle("Developer Tools")
        dlg.resize(900, 500)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(dev_view)
        dlg.show()

    def _print_page(self):
        tab = self._current_tab()
        if not tab:
            return
        printer = QPrinter()
        dlg = QPrintDialog(printer, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            tab.view.page().print(printer, lambda ok: None)

    def _save_page(self):
        tab = self._current_tab()
        if not tab:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Page",
            os.path.join(self._settings.get("downloads_dir", DOWNLOADS_DIR_DEF),
                         "page.html"),
            "Web Page (*.html);;All Files (*)"
        )
        if path:
            tab.view.page().save(path)

    def _view_source(self):
        tab = self._current_tab()
        if not tab:
            return
        tab.view.page().toHtml(lambda html: self._open_source_viewer(html))

    def _open_source_viewer(self, html: str):
        dlg = QDialog(self)
        dlg.setWindowTitle("Page Source")
        dlg.resize(800, 600)
        lay = QVBoxLayout(dlg)
        edit = QTextEdit()
        edit.setPlainText(html)
        edit.setReadOnly(True)
        edit.setFont(QFont("Courier New", 11))
        lay.addWidget(edit)
        dlg.show()

    def _screenshot(self):
        tab = self._current_tab()
        if not tab:
            return
        pixmap = tab.view.grab()
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Screenshot",
            os.path.join(self._settings.get("downloads_dir", DOWNLOADS_DIR_DEF),
                         "screenshot.png"),
            "PNG Image (*.png);;JPEG Image (*.jpg)"
        )
        if path:
            pixmap.save(path)
            self._status_bar.showMessage(f"Screenshot saved to {path}", 3000)

    # ══════════════════════════════════════════════════════════════════════
    # DOWNLOADS
    # ══════════════════════════════════════════════════════════════════════

    def _on_download_requested(self, download: QWebEngineDownloadRequest):
        ask = self._settings.get("ask_download_path", False)
        if ask:
            path, _ = QFileDialog.getSaveFileName(
                self, "Save File",
                os.path.join(
                    self._settings.get("downloads_dir", DOWNLOADS_DIR_DEF),
                    download.downloadFileName()
                )
            )
            if path:
                download.setDownloadDirectory(os.path.dirname(path))
                download.setDownloadFileName(os.path.basename(path))
            else:
                download.cancel()
                return
        else:
            download.setDownloadDirectory(
                self._settings.get("downloads_dir", DOWNLOADS_DIR_DEF))
        download.accept()

        if self._downloads_panel is None:
            self._downloads_panel = DownloadsPanel(self)
        self._downloads_panel.add_download(download)
        self._downloads_panel.show()
        self._downloads_panel.raise_()

    def _show_downloads(self):
        if self._downloads_panel is None:
            self._downloads_panel = DownloadsPanel(self)
        self._downloads_panel.show()
        self._downloads_panel.raise_()

    # ══════════════════════════════════════════════════════════════════════
    # SETTINGS / THEME
    # ══════════════════════════════════════════════════════════════════════

    def _show_settings(self):
        dlg = SettingsDialog(self._settings, self)
        dlg.settings_applied.connect(self._on_settings_applied)
        dlg.exec()

    def _on_settings_applied(self):
        self._apply_theme()
        self._status_bar.setVisible(
            self._settings.get("show_status_bar", True))
        self._bookmarks_bar.setVisible(
            self._settings.get("show_bookmarks_bar", False))
        self._btn_reader.setVisible(
            self._settings.get("enable_reader_mode", True))
        opacity = self._settings.get("window_opacity", 100)
        self.setWindowOpacity(opacity / 100.0)
        self._side_panel._update_width()

    def _apply_theme(self):
        qss = build_qss(self._settings)
        QApplication.instance().setStyleSheet(qss)

    # ══════════════════════════════════════════════════════════════════════
    # SESSION SAVE / RESTORE
    # ══════════════════════════════════════════════════════════════════════

    def _save_session(self):
        urls = [tab.url for tab in self._tabs
                if not tab.url.startswith("data:")]
        try:
            with open(SESSION_FILE, "w", encoding="utf-8") as f:
                json.dump({"urls": urls, "active": self._current_idx}, f)
        except Exception:
            pass

    def _load_session(self) -> bool:
        if not os.path.exists(SESSION_FILE):
            return False
        try:
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            urls = data.get("urls", [])
            active = data.get("active", 0)
            if not urls:
                return False
            for url in urls:
                self.new_tab(url)
            self._switch_to_tab(min(active, len(self._tabs) - 1))
            return True
        except Exception:
            return False

    # ══════════════════════════════════════════════════════════════════════
    # NEW WINDOW / ABOUT
    # ══════════════════════════════════════════════════════════════════════

    def _open_new_window(self):
        win = BrowserWindow()
        win.show()

    def _show_about(self):
        QMessageBox.about(
            self,
            "About Silk Browser",
            "<b style='font-size:16px'>🪡 Silk Browser v2.0.0</b><br><br>"
            "Built with Python · PyQt6 · QtWebEngine (Chromium)<br><br>"
            "<span style='color:#64748B; font-size:12px'>"
            "© 2025 SilkDev — MIT License"
            "</span>"
        )

    # ══════════════════════════════════════════════════════════════════════
    # CLOSE EVENT
    # ══════════════════════════════════════════════════════════════════════

    def closeEvent(self, event):
        if self._settings.get("restore_session", False):
            self._save_session()
        super().closeEvent(event)


# ══════════════════════════════════════════════════════════════════════════════
# APPLICATION ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Silk Browser")
    app.setApplicationVersion("2.0.0")
    app.setOrganizationName("SilkDev")

    # Default font
    font = QFont()
    font.setFamilies(["Segoe UI", "SF Pro Display", "Helvetica Neue", "Arial"])
    font.setPointSize(10)
    app.setFont(font)

    window = BrowserWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()


# ══════════════════════════════════════════════════════════════════════════════
# PYINSTALLER COMMAND  (copy & paste into your terminal)
# ══════════════════════════════════════════════════════════════════════════════
#
# Windows (PowerShell / CMD):
# ─────────────────────────────────────────────────────────────────────────────
# pyinstaller --noconfirm --onefile --windowed --noconsole ^
#     --collect-all PyQt6 ^
#     --collect-all PyQt6.QtWebEngineWidgets ^
#     --collect-all PyQt6.QtWebEngineCore ^
#     --hidden-import PyQt6.QtWebEngineWidgets ^
#     --hidden-import PyQt6.QtWebEngineCore ^
#     --hidden-import PyQt6.QtPrintSupport ^
#     --hidden-import PyQt6.QtNetwork ^
#     SILK_BROWSER.py
#
# macOS / Linux (bash):
# ─────────────────────────────────────────────────────────────────────────────
# pyinstaller --noconfirm --onefile --windowed --noconsole \
#     --collect-all PyQt6 \
#     --collect-all PyQt6.QtWebEngineWidgets \
#     --collect-all PyQt6.QtWebEngineCore \
#     --hidden-import PyQt6.QtWebEngineWidgets \
#     --hidden-import PyQt6.QtWebEngineCore \
#     --hidden-import PyQt6.QtPrintSupport \
#     --hidden-import PyQt6.QtNetwork \
#     SILK_BROWSER.py
#
# Optional – add a custom icon (Windows .ico, macOS .icns):
#     --icon=treeleaf_83777.ico
#
# After a successful build, the EXE appears in:
#     dist/SILK_BROWSER.exe   (Windows)
#     dist/SILK_BROWSER       (macOS / Linux)
# ══════════════════════════════════════════════════════════════════════════════
