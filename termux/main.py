import os
from pathlib import Path
from core.converter import (
    FORMATS,
    engine_ready,
    convert_file,
    extract_audio,
    m4a_to_mp3,
)

# Colors
R = "\033[0m"; B = "\033[1m"
CY = "\033[1;96m"; BL = "\033[1;94m"; GR = "\033[1;92m"
YE = "\033[1;93m"; RE = "\033[1;91m"; MG = "\033[1;95m"
WH = "\033[1;97m"; DM = "\033[2;37m"
GD = "\033[1;38;2;255;215;0m"  # bright gold

OUTPUT = Path.home() / "MediaMaster_Output"
OUTPUT.mkdir(parents=True, exist_ok=True)

def ok(msg):   print(f"  {GR}[ OK ]{R} {msg}")
def warn(msg): print(f"  {YE}[WARN]{R} {msg}")
def bad(msg):  print(f"  {RE}[FAIL]{R} {msg}")
def info(msg): print(f"  {DM}{msg}{R}")
def hint(msg): print(f"  {CY}>> {msg}{R}")

def header():
    os.system("clear")
    ff_ok = engine_ready()
    ff_txt = f"{GR}READY{R}" if ff_ok else f"{RE}MISSING{R}"

    print(f"{CY}╔════════════════════════════════════════════╗{R}")
    print(f"{GD}  ███╗   ███╗███████╗██████╗ ██╗ █████╗ {R}")
    print(f"{GD}  ████╗ ████║██╔════╝██╔══██╗██║██╔══██╗{R}")
    print(f"{GD}  ██╔████╔██║█████╗  ██║  ██║██║███████║{R}")
    print(f"{GD}  ██║╚██╔╝██║██╔══╝  ██║  ██║██║██╔══██║{R}")
    print(f"{GD}  ██║ ╚═╝ ██║███████╗██████╔╝██║██║  ██║{R}")
    print(f"{GD}  ╚═╝     ╚═╝╚══════╝╚═════╝ ╚═╝╚═╝  ╚═╝{R}")
    print(f"{CY}╚════════════════════════════════════════════╝{R}")
    print(f"{MG}      >>>  M A S T E R  ·  OFFLINE ENGINE  <<<{R}")
    print(f"  {BL}Engine:{R} FFmpeg {ff_txt}   {BL}Arch:{R} {os.uname().machine}")
    print(f"  {BL}Output:{R} {CY}{OUTPUT}{R}")
    print()

def get_path(prompt):
    raw = input(f"  {YE}{prompt}{R} ").strip().strip('"').strip("'")
    return Path(raw).expanduser()

def get_format():
    print(f"\n  {CY}Available formats:{R}")
    print("  " + ", ".join(FORMATS))
    return input(f"  {YE}Enter output format:{R} ").strip().lower().lstrip(".")

def convert():
    print(f"\n{CY}── Convert Media ──{R}")
    source = get_path("Enter source file path:")
    if not source.is_file():
        bad(f"File not found: {source}")
        return
    ext = get_format()
    if ext not in FORMATS:
        bad(f"Unsupported format: {ext}")
        return
    destination = OUTPUT / f"{source.stem}.{ext}"
    try:
        info("Converting with FFmpeg...")
        result = convert_file(source, destination)
        ok(f"Saved to: {result}")
    except Exception as e:
        bad(f"Conversion failed: {e}")

def batch():
    print(f"\n{CY}── Batch Conversion ──{R}")
    folder = get_path("Enter folder path:")
    if not folder.is_dir():
        bad(f"Folder not found: {folder}")
        return
    ext = get_format()
    if ext not in FORMATS:
        bad(f"Unsupported format: {ext}")
        return
    files = [f for f in folder.iterdir() if f.is_file()]
    if not files:
        warn("No files found in folder.")
        return
    ok(f"Found {len(files)} file(s). Starting batch...")
    success = 0
    for source in files:
        destination = OUTPUT / f"{source.stem}.{ext}"
        try:
            convert_file(source, destination)
            ok(f"Converted: {source.name}")
            success += 1
        except Exception as e:
            bad(f"Failed: {source.name} -> {e}")
    print()
    ok(f"Batch finished: {success}/{len(files)} converted.")
    info(f"Output folder: {OUTPUT}")

def extract():
    print(f"\n{CY}── Extract Audio ──{R}")
    source = get_path("Enter video/audio file path:")
    if not source.is_file():
        bad(f"File not found: {source}")
        return
    destination = OUTPUT / f"{source.stem}.mp3"
    try:
        info("Extracting audio to MP3...")
        result = extract_audio(source, destination)
        ok(f"Saved to: {result}")
    except Exception as e:
        bad(f"Extraction failed: {e}")

def compress():
    print(f"\n{CY}── Compress Media ──{R}")
    source = get_path("Enter file path to compress:")
    if not source.is_file():
        bad(f"File not found: {source}")
        return
    destination = OUTPUT / f"{source.stem}_compressed{source.suffix}"
    try:
        info("Compressing...")
        result = convert_file(source, destination, compress=True)
        ok(f"Saved to: {result}")
    except Exception as e:
        bad(f"Compression failed: {e}")

def m4a_converter():
    print(f"\n{CY}── M4A to MP3 ──{R}")
    source = get_path("Enter M4A file path:")
    if not source.is_file():
        bad(f"File not found: {source}")
        return
    if source.suffix.lower() != ".m4a":
        bad("Please select an .m4a file.")
        return
    destination = OUTPUT / f"{source.stem}.mp3"
    try:
        info("Converting M4A to MP3...")
        result = m4a_to_mp3(source, destination)
        ok(f"Saved to: {result}")
    except Exception as e:
        bad(f"Conversion failed: {e}")

def main():
    header()
    if not engine_ready():
        bad("FFmpeg is not installed or not in PATH.")
        hint("Run: pkg install ffmpeg -y")
        return

    while True:
        print(f"\n{BL}┌────────────── MENU ──────────────┐{R}")
        print(f"  {GR}[1]{R} Convert Media       {GR}[2]{R} Batch Conversion")
        print(f"  {GR}[3]{R} Extract Audio       {GR}[4]{R} Compress Media")
        print(f"  {GR}[5]{R} M4A to MP3          {RE}[6]{R} Exit")
        print(f"{BL}└──────────────────────────────────┘{R}")

        choice = input(f"\n  {YE}Select option:{R} ").strip()
        if choice == "1":
            convert()
        elif choice == "2":
            batch()
        elif choice == "3":
            extract()
        elif choice == "4":
            compress()
        elif choice == "5":
            m4a_converter()
        elif choice == "6":
            print(f"\n  {GD}Thank you for using MediaMaster!{R}\n")
            break
        else:
            bad("Invalid selection.")

if __name__ == "__main__":
    main()
