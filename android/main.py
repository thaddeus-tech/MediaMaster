import os
import sys
import shutil
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kivy.app import App
from kivy.clock import Clock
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

PHONE_STORAGE = "/storage/emulated/0"


def request_android_permissions():
    try:
        from android.permissions import request_permissions, Permission
        perms = []
        for name in (
            "READ_EXTERNAL_STORAGE",
            "WRITE_EXTERNAL_STORAGE",
        ):
            p = getattr(Permission, name, None)
            if p:
                perms.append(p)
        for name in (
            "READ_MEDIA_IMAGES",
            "READ_MEDIA_VIDEO",
            "READ_MEDIA_AUDIO",
        ):
            p = getattr(Permission, name, None)
            perms.append(p if p else "android.permission." + name)
        perms = list(dict.fromkeys(perms))
        request_permissions(perms)
    except Exception:
        pass


def ensure_bundled_ffmpeg(app):
    try:
        dest_dir = Path(app.user_data_dir) / "bin"
        dest_bin = dest_dir / "ffmpeg"
        if dest_bin.is_file() and os.access(dest_bin, os.X_OK):
            return
        src = Path(app.directory) / "assets" / "bin" / "ffmpeg"
        if src.is_file():
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest_bin)
            os.chmod(dest_bin, 0o755)
    except Exception:
        pass


class MediaMasterUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=dp(14), spacing=dp(10), **kwargs)
        self.user_data_dir = None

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

        self.format_spinner = Spinner(
            text="mp4",
            values=FORMATS,
            size_hint_y=None,
            height=dp(42),
            background_color=CARD,
            color=WHITE,
        )
        self.add_widget(self.format_spinner)

        opt_row = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(8))
        self.compress_check = CheckBox(active=False, color=GOLD)
        opt_row.add_widget(self.compress_check)
        opt_row.add_widget(Label(text="Compress output", color=MUTED, halign="left"))
        self.add_widget(opt_row)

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

        self.log = Label(
            text="Ready.",
            color=WHITE,
            valign="top",
            halign="left",
        )
        self.log.bind(size=lambda *a: setattr(self.log, "text_size", (self.log.width, None)))
        self.add_widget(self.log)

        Clock.schedule_once(lambda dt: self.refresh_engine_status_async(), 0.5)

    def refresh_engine_status_async(self):
        self.status_label.text = "Checking FFmpeg engine..."
        self.status_label.color = CYAN

        def worker():
            ready = False
            try:
                ready = engine_ready()
            except Exception:
                ready = False
            Clock.schedule_once(lambda dt: self._apply_engine_status(ready), 0)

        threading.Thread(target=worker, daemon=True).start()

    def _apply_engine_status(self, ready):
        if ready:
            self.status_label.text = "FFmpeg READY  •  Shared core engine"
            self.status_label.color = GREEN
        else:
            self.status_label.text = "FFmpeg MISSING  •  Bundle assets/bin/ffmpeg"
            self.status_label.color = RED

    def on_mode_change(self, spinner, text):
        if text in ("Extract Audio", "M4A to MP3"):
            self.format_spinner.text = "mp3"
            self.format_spinner.disabled = True
        else:
            self.format_spinner.disabled = False

    def open_file_picker(self, *args):
        start = PHONE_STORAGE if os.path.isdir(PHONE_STORAGE) else str(Path.home())
        chooser = FileChooserListView(path=start)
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

    def run_job(self, *args):
        src = Path(self.path_input.text.strip()).expanduser()

        base = Path(self.user_data_dir) if self.user_data_dir else Path.home()
        out_dir = base / "MediaMaster_Output"
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.log.text = f"ERROR\nCannot create output folder:\n{e}"
            return

        mode = self.mode.text
        ext = self.format_spinner.text.strip().lower()

        try:
            if not str(self.path_input.text.strip()):
                raise ValueError("Please choose a source path.")
            if not src.exists():
                raise FileNotFoundError(f"Path not found: {src}")

            self.run_btn.disabled = True
            self.log.text = f"Running: {mode}..."

            def worker():
                try:
                    if mode == "Extract Audio":
                        dest = out_dir / f"{src.stem}.mp3"
                        result = extract_audio(src, dest)
                        msg = f"SUCCESS\nSaved: {result}"
                    elif mode == "M4A to MP3":
                        dest = out_dir / f"{src.stem}.mp3"
                        result = m4a_to_mp3(src, dest)
                        msg = f"SUCCESS\nSaved: {result}"
                    elif mode == "Compress Media":
                        dest = out_dir / f"{src.stem}_compressed{src.suffix}"
                        result = convert_file(src, dest, compress=True)
                        msg = f"SUCCESS\nSaved: {result}"
                    elif mode == "Batch Folder":
                        if not src.is_dir():
                            raise NotADirectoryError("Batch mode needs a folder path.")
                        files = [f for f in src.iterdir() if f.is_file()]
                        count = 0
                        for f in files:
                            dest = out_dir / f"{f.stem}.{ext}"
                            try:
                                convert_file(f, dest, compress=self.compress_check.active)
                                count += 1
                            except Exception:
                                pass
                        msg = f"Batch finished: {count}/{len(files)} files\nOutput: {out_dir}"
                    else:
                        dest = out_dir / f"{src.stem}.{ext}"
                        result = convert_file(src, dest, compress=self.compress_check.active)
                        msg = f"SUCCESS\nSaved: {result}"
                except Exception as e:
                    msg = f"ERROR\n{e}"
                Clock.schedule_once(lambda dt: self._finish_job(msg), 0)

            threading.Thread(target=worker, daemon=True).start()

        except Exception as e:
            self.log.text = f"ERROR\n{e}"

    def _finish_job(self, msg):
        self.log.text = msg
        self.run_btn.disabled = False


class MediaMasterApp(App):
    title = "MediaMaster"

    def build(self):
        Window.clearcolor = DARK
        request_android_permissions()
        ensure_bundled_ffmpeg(self)
        ui = MediaMasterUI()
        ui.user_data_dir = self.user_data_dir
        return ui


if __name__ == "__main__":
    MediaMasterApp().run()
