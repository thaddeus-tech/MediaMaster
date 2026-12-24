import os, sys, shutil
from pathlib import Path

# Make core importable when running from android/ or APK
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex

from core.converter import FORMATS, engine_ready, convert_file, extract_audio, m4a_to_mp3

GOLD = get_color_from_hex("#FFD700")
CYAN = get_color_from_hex("#00E5FF")
GREEN = get_color_from_hex("#00FF88")
RED = get_color_from_hex("#FF4D6D")
DARK = get_color_from_hex("#0B0F14")
CARD = get_color_from_hex("#141A22")
WHITE = get_color_from_hex("#F5F7FA")
MUTED = get_color_from_hex("#8A94A6")

Window.clearcolor = DARK

def ensure_bundled_ffmpeg(app):
    """Copy bundled ffmpeg from APK assets to writable dir and chmod +x."""
    dest_dir = Path(app.user_data_dir) / "bin"
    dest_bin = dest_dir / "ffmpeg"
    if dest_bin.is_file() and os.access(dest_bin, os.X_OK):
        return
    src = Path(app.directory) / "assets" / "bin" / "ffmpeg"
    if src.is_file():
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest_bin)
        os.chmod(dest_bin, 0o755)

class MediaMasterUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(14), spacing=dp(10), **kwargs)

        # Header
        self.add_widget(Label(
            text="MEDIA MASTER",
            font_size=dp(30),
            bold=True,
            color=GOLD,
            size_hint_y=None,
            height=dp(46),
        ))
        self.status_label = Label(
            text="Checking FFmpeg engine...",
            color=CYAN,
            font_size=dp(14),
            size_hint_y=None,
            height=dp(28),
        )
        self.add_widget(self.status_label)

        # Mode selector
        self.mode = Spinner(
            text="Convert Media",
            values=("Convert Media", "Extract Audio", "Compress Media", "M4A to MP3", "Batch Folder"),
            size_hint_y=None,
            height=dp(44),
            background_color=CARD,
            color=WHITE,
        )
        self.mode.bind(text=self.on_mode_change)
        self.add_widget(self.mode)

        # Input path row
        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.path_input = TextInput(
            hint_text="Source file or folder path",
            multiline=False,
            background_color=CARD,
            foreground_color=WHITE,
            cursor_color=GOLD,
        )
        browse_btn = Button(
            text="Browse",
            size_hint_x=None,
            width=dp(92),
            background_color=CYAN,
            color=DARK,
            bold=True,
        )
        browse_btn.bind(on_release=self.open_file_picker)
        row.add_widget(self.path_input)
        row.add_widget(browse_btn)
        self.add_widget(row)

        # Format selector
        self.format_spinner = Spinner(
            text="mp4",
            values=FORMATS,
            size_hint_y=None,
            height=dp(42),
            background_color=CARD,
            color=WHITE,
        )
        self.add_widget(self.format_spinner)

        # Compress toggle
        opt_row = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(8))
        self.compress_check = CheckBox(active=False, color=GOLD)
        opt_row.add_widget(self.compress_check)
        opt_row.add_widget(Label(text="Compress output", color=MUTED, halign="left"))
        self.add_widget(opt_row)

        # Run button
        self.run_btn = Button(
            text="RUN",
            font_size=dp(18),
            bold=True,
            size_hint_y=None,
            height=dp(54),
            background_color=GOLD,
            color=DARK,
        )
        self.run_btn.bind(on_release=self.run_job)
        self.add_widget(self.run_btn)

        # Result log
        self.log = Label(
            text="Ready.",
            color=WHITE,
            valign="top",
            halign="left",
            text_size=(None, None),
        )
        self.log.bind(size=lambda *a: setattr(self.log, "text_size", (self.log.width, None)))
        self.add_widget(self.log)

        self.refresh_engine_status()

    def refresh_engine_status(self):
        if engine_ready():
            self.status_label.text = "FFmpeg READY  •  Shared core engine"
            self.status_label.color = GREEN
        else:
            self.status_label.text = "FFmpeg MISSING  •  Install pkg install ffmpeg (Termux) or bundle APK binary"
            self.status_label.color = RED

    def on_mode_change(self, spinner, text):
        if text == "Extract Audio":
            self.format_spinner.text = "mp3"
            self.format_spinner.disabled = True
        elif text == "M4A to MP3":
            self.format_spinner.text = "mp3"
            self.format_spinner.disabled = True
        else:
            self.format_spinner.disabled = False

    def open_file_picker(self, *args):
        chooser = FileChooserListView(path=str(Path.home()))
        box = BoxLayout(orientation="vertical")
        box.add_widget(chooser)
        btn_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        select_btn = Button(text="Select", background_color=GREEN, color=DARK)
        cancel_btn = Button(text="Cancel", background_color=RED, color=WHITE)
        btn_row.add_widget(select_btn)
        btn_row.add_widget(cancel_btn)
        box.add_widget(btn_row)

        popup = Popup(title="Select file", content=box, size_hint=(0.95, 0.9))

        def do_select(*_):
            if chooser.selection:
                self.path_input.text = chooser.selection[0]
            popup.dismiss()

        select_btn.bind(on_release=do_select)
        cancel_btn.bind(on_release=lambda *_: popup.dismiss())
        popup.open()
