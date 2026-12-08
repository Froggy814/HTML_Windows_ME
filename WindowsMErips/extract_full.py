#!/usr/bin/env python3
import sys, os, re, shutil, hashlib, subprocess

if len(sys.argv) < 3:
    print("Usage: python3 ~/Windows_Assets_Master/extract_full.py <path_to.iso> <Output_Folder_Name>")
    sys.exit(1)

iso_path = os.path.expanduser(sys.argv[1])
build_name = sys.argv[2]
master_root = os.path.expanduser("~/Windows_Assets_Master")
out_dir = os.path.join(master_root, build_name)
work_dir = f"/tmp/work_{build_name}"

shutil.rmtree(work_dir, ignore_errors=True)
shutil.rmtree(out_dir, ignore_errors=True)

sys_dir = os.path.join(out_dir, "System_Files")
iso_raw = os.path.join(sys_dir, "CD_Root_ISO")
cab_raw = os.path.join(sys_dir, "Unpacked_System_CABs")
res_raw = os.path.join(work_dir, "ripped_resources")
ani_dir = os.path.join(work_dir, "ani_frames")
fnt_dir = os.path.join(work_dir, "font_glyphs")
tmp_conv = os.path.join(work_dir, "converted")

for d in [iso_raw, cab_raw, res_raw, ani_dir, fnt_dir, tmp_conv]:
    os.makedirs(d, exist_ok=True)

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def route_icon(fname):
    low = fname.lower()
    if any(k in low for k in ["shell32", "explorer", "mydocs", "syncui", "user.", "gdi.", "desk.", "rundll", "comctl", "comdlg"]):
        return "01_Shell_and_Desktop"
    if ".cpl" in low or any(k in low for k in ["sysdm", "mmsys", "intl", "main.", "powercfg", "access", "timedate", "modem", "netcpl", "sticpl", "appwiz", "devmgr", "msconfig", "regedit", "scandsk", "defrag"]):
        return "02_Control_Panel_and_Sys"
    if any(k in low for k in ["iexplore", "shdocvw", "msimn", "msoeres", "msmsgs", "conf.", "icw", "inet", "url.", "mshtml", "wab", "dialer", "rnaapp", "wupdmgr", "msn"]):
        return "03_Internet_and_Mail"
    if any(k in low for k in ["wmplayer", "mplayer", "moviemk", "sndrec", "sndvol", "cdplayer", "sol.", "freecell", "winmine", "spider", "pinball", "hearts", "bckg", "chkr", "rvse", "shvl", "amovie", "quartz"]):
        return "04_Media_and_Games"
    if any(k in low for k in ["mspaint", "notepad", "calc.", "wordpad", "write.", "charmap", "clipbrd", "imaging", "kodak", "wang", "hh.", "winhlp", "tour", "pbrush", "hypertrm", "backup"]):
        return "05_Accessories_and_Tools"
    return "06_Drivers_and_Misc"

def route_gfx(fname):
    low = fname.lower()
    if any(k in low for k in ["setup", "winbrand", "msgina", "welcome", "logo", "sulogo", "coll", "win800", "win1024", "win640", "suback"]):
        return "01_Setup_and_Boot"
    if any(k in low for k in ["shell32", "explorer", "comctl", "wizard", "wiz", "shdocvw", "mydocs"]):
        return "02_Shell_and_Wizards"
    if any(k in low for k in ["wmplayer", "moviemk", "msimn", "msoeres", "mspaint", "tour", "plus", "theme"]):
        return "03_Apps_and_Media"
    return "04_Other_Graphics"

def route_cursor(fname):
    low = fname.lower()
    if "_frame" in low or low.endswith(".ani"):
        return "04_Animated_Frames"
    if re.search(r"(_i|_rm|_rl|3d|^[lmr](arrow|beam|busy|cross|help|move|no|pen|size|up|wait))", low):
        return "02_Inverted_and_3D"
    if any(k in low for k in ["baseb", "dange", "insid", "jungl", "leona", "myste", "natur", "scien", "space", "trave", "globe", "thego", "morew", "sport", "the60", "under", "dinosau", "conduct", "piano", "drum", "horse", "banana"]):
        return "03_Plus_Themes"
    return "01_Standard_Pointers"

print(f"[1/4] Unpacking {os.path.basename(iso_path)} and all CABs...")
subprocess.run(["7z", "x", "-y", f"-o{iso_raw}", iso_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

unpacked_cabs = set()
for _ in range(4):
    new_found = False
    for search_root in [iso_raw, cab_raw]:
        for r, _, fs in os.walk(search_root):
            for f in fs:
                if f.lower().endswith(".cab"):
                    cp = os.path.join(r, f)
                    if cp not in unpacked_cabs:
                        unpacked_cabs.add(cp)
                        new_found = True
                        subprocess.run(["7z", "x", "-y", f"-o{cab_raw}", cp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not new_found:
        break

print(f"[2/4] Ripping all embedded resources from every binary...")
BIN_EXTS = (".exe", ".dll", ".cpl", ".ocx", ".scr", ".drv", ".sys", ".fon")
for search_root in [iso_raw, cab_raw]:
    for r, _, fs in os.walk(search_root):
        for f in sorted(fs):
            if f.lower().endswith(BIN_EXTS):
                subprocess.run(["wrestool", "-x", "--all", os.path.join(r, f), "-o", res_raw], stderr=subprocess.DEVNULL)

print(f"[3/4] Unpacking .ani cursor frames and .ttf font glyphs...")
for search_root in [iso_raw, cab_raw]:
    for r, _, fs in os.walk(search_root):
        for f in sorted(fs):
            low = f.lower()
            src = os.path.join(r, f)
            stem = os.path.splitext(f)[0]
            if low.endswith(".ani"):
                subprocess.run(["magick", src, os.path.join(ani_dir, f"{stem}_frame%02d.png")], stderr=subprocess.DEVNULL)
            elif low.endswith(".ttf") and any(k in low for k in ["marlett", "wingding", "webdings", "symbol"]):
                for code in range(33, 127):
                    out_g = os.path.join(fnt_dir, f"{stem}_{code:04d}.png")
                    subprocess.run(["magick", "-background", "none", "-fill", "black", "-font", src, "-pointsize", "24", f"label:{chr(code)}", "-trim", "+repage", out_g], stderr=subprocess.DEVNULL)

print(f"[4/4] Converting, making transparent, and sorting into clean 2-level folders...")
seen_hashes = {}

def save_asset(src_path, top_cat, sub_cat, out_fname):
    h = sha256(src_path)
    if (top_cat, h) in seen_hashes:
        return False
    seen_hashes[(top_cat, h)] = True
    dest_dir = os.path.join(out_dir, top_cat, sub_cat)
    os.makedirs(dest_dir, exist_ok=True)
    dst = os.path.join(dest_dir, out_fname)
    if not os.path.exists(dst):
        shutil.copy2(src_path, dst)
    return True

def make_transparent(in_png, out_png):
    info = subprocess.run(["magick", in_png, "-format", "%w %h %[opaque]", "info:"], capture_output=True, text=True).stdout.strip().split()
    if len(info) == 3 and info[2].lower() == "true":
        w, h = int(info[0]), int(info[1])
        subprocess.run([
            "magick", in_png, "-alpha", "set", "-fuzz", "0%", "-fill", "none",
            "-draw", "color 0,0 floodfill",
            "-draw", f"color {w-1},0 floodfill",
            "-draw", f"color 0,{h-1} floodfill",
            "-draw", f"color {w-1},{h-1} floodfill",
            out_png
        ], stderr=subprocess.DEVNULL)
    else:
        shutil.copy2(in_png, out_png)

for search_root in [res_raw, ani_dir, fnt_dir, cab_raw, iso_raw]:
    for r, _, fs in os.walk(search_root):
        for f in sorted(fs):
            src = os.path.join(r, f)
            if not os.path.isfile(src) or os.path.getsize(src) == 0:
                continue
            low = f.lower()
            stem = os.path.splitext(f)[0]

            if search_root == fnt_dir or low.endswith((".ttf", ".fon")):
                save_asset(src, "Sounds", "03_Fonts_and_Glyphs", f)
            elif search_root == ani_dir:
                save_asset(src, "Cursors", "04_Animated_Frames", f)
            elif low.endswith((".mid", ".rmi")):
                save_asset(src, "Sounds", "02_Music_MIDIs", f)
            elif low.endswith((".wav", ".mp3")):
                save_asset(src, "Sounds", "01_System_WAVs", f)
            elif low.endswith((".cur", ".ani")):
                sub = route_cursor(f)
                save_asset(src, "Cursors", sub, f)
                p_out = os.path.join(tmp_conv, f"{stem}.png")
                if subprocess.run(["magick", f"{src}[0]", p_out], stderr=subprocess.DEVNULL).returncode == 0 and os.path.exists(p_out):
                    save_asset(p_out, "Cursors", sub, f"{stem}.png")
            elif low.endswith((".ico", ".bmp", ".jpg", ".jpeg", ".gif", ".png", ".bin")):
                p_out = os.path.join(tmp_conv, f"{stem}.png")
                if subprocess.run(["magick", src, p_out], stderr=subprocess.DEVNULL).returncode == 0 and os.path.exists(p_out) and os.path.getsize(p_out) > 0:
                    dim = subprocess.run(["magick", "identify", "-format", "%w %h", p_out], capture_output=True, text=True).stdout.strip().split()
                    if len(dim) == 2 and dim[0].isdigit() and dim[1].isdigit():
                        w, h = int(dim[0]), int(dim[1])
                        if w >= 640 and h >= 480:
                            save_asset(p_out, "Wallpapers", "01_Full_Screen", f"{stem}.png")
                        elif w <= 64 and h <= 64:
                            t_out = os.path.join(tmp_conv, f"{stem}_tr.png")
                            make_transparent(p_out, t_out)
                            save_asset(t_out, "Icons", route_icon(f), f"{stem}.png")
                        else:
                            t_out = os.path.join(tmp_conv, f"{stem}_tr.png")
                            make_transparent(p_out, t_out)
                            save_asset(t_out, "Graphics", route_gfx(f), f"{stem}.png")

shutil.rmtree(work_dir, ignore_errors=True)
print(f"\nDone! Clean 2-level archive created at {out_dir}")
