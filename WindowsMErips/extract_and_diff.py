#!/usr/bin/env python3
import sys, os, re, shutil, hashlib, subprocess

if len(sys.argv) < 3:
    print("Usage: python3 ~/Windows_Assets_Master/extract_and_diff.py <path_to_new.iso> <Output_Folder_Name>")
    sys.exit(1)

iso_path = os.path.expanduser(sys.argv[1])
build_name = sys.argv[2]
master_root = os.path.expanduser("~/Windows_Assets_Master")
baseline_dir = os.path.join(master_root, "WinMe_Retail_RTM")
out_dir = os.path.join(master_root, build_name)
work_dir = f"/tmp/work_{build_name}"

shutil.rmtree(work_dir, ignore_errors=True)
shutil.rmtree(out_dir, ignore_errors=True)

DIRS = {
    "icons":      os.path.join(out_dir, "Icons"),
    "icons_tr":   os.path.join(out_dir, "Icons_Transparent"),
    "gfx":        os.path.join(out_dir, "Graphics"),
    "gfx_tr":     os.path.join(out_dir, "Graphics_Transparent"),
    "cursors":    os.path.join(out_dir, "Cursors"),
    "wallpapers": os.path.join(out_dir, "Wallpapers"),
    "sounds":     os.path.join(out_dir, "Sounds"),
    "fonts":      os.path.join(out_dir, "Fonts"),
    "sys":        os.path.join(out_dir, "System_Files"),
}
for d in DIRS.values():
    os.makedirs(d, exist_ok=True)

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

print(f"[1/4] Indexing baseline hashes from {baseline_dir}...")
known_hashes = set()
if os.path.isdir(baseline_dir):
    for r, _, fs in os.walk(baseline_dir):
        if "System_Files" in r:
            continue
        for f in fs:
            known_hashes.add(sha256(os.path.join(r, f)))
print(f"      Loaded {len(known_hashes):,} baseline asset hashes.")

print(f"[2/4] Unpacking {os.path.basename(iso_path)} and all CABs...")
iso_raw = os.path.join(work_dir, "iso_root")
cab_raw = os.path.join(work_dir, "unpacked_cabs")
res_raw = os.path.join(work_dir, "ripped_resources")
os.makedirs(iso_raw, exist_ok=True)
os.makedirs(cab_raw, exist_ok=True)
os.makedirs(res_raw, exist_ok=True)

subprocess.run(["7z", "x", iso_path, f"-o{iso_raw}", "-y"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

unpacked_cabs = set()
for _ in range(3):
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

print(f"[3/4] Ripping icons, bitmaps, cursors, and sounds from binaries...")
BIN_EXTS = (".exe", ".dll", ".cpl", ".ocx", ".scr", ".drv", ".sys", ".fon")
for search_root in [iso_raw, cab_raw]:
    for r, _, fs in os.walk(search_root):
        for f in fs:
            low = f.lower()
            src = os.path.join(r, f)
            if low.endswith(BIN_EXTS):
                subprocess.run(["wrestool", "-x", "--all", src, "-o", res_raw], stderr=subprocess.DEVNULL)

print(f"[4/4] Converting, filtering out WinMe RTM duplicates, and organizing...")
UNPACKED_BIN_PAT = re.compile(r"^([^_]+\.(dll|exe|cpl|ocx|drv|scr|sys|fon|ttf|ani|bin))_", re.I)

def save_unique(src_path, category_root, out_fname):
    h = sha256(src_path)
    if h in known_hashes:
        return False
    known_hashes.add(h)
    m = UNPACKED_BIN_PAT.match(out_fname)
    dest_dir = os.path.join(category_root, f"{m.group(1).lower()}_unpacked") if m else category_root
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

tmp_conv = os.path.join(work_dir, "converted")
os.makedirs(tmp_conv, exist_ok=True)

for search_root in [res_raw, cab_raw, iso_raw]:
    for r, _, fs in os.walk(search_root):
        for f in sorted(fs):
            src = os.path.join(r, f)
            if not os.path.isfile(src) or os.path.getsize(src) == 0:
                continue
            low = f.lower()
            stem = os.path.splitext(f)[0]

            if low.endswith((".wav", ".mid", ".rmi", ".mp3")):
                save_unique(src, DIRS["sounds"], f)
            elif low.endswith((".ttf", ".fon")):
                save_unique(src, DIRS["fonts"], f)
            elif low.endswith((".cur", ".ani")):
                save_unique(src, DIRS["cursors"], f)
                p_out = os.path.join(tmp_conv, f"{stem}.png")
                if subprocess.run(["magick", f"{src}[0]", p_out], stderr=subprocess.DEVNULL).returncode == 0 and os.path.exists(p_out):
                    save_unique(p_out, DIRS["cursors"], f"{stem}.png")
            elif low.endswith((".ico", ".bmp", ".jpg", ".jpeg", ".gif", ".png", ".bin")):
                p_out = os.path.join(tmp_conv, f"{stem}.png")
                if subprocess.run(["magick", src, p_out], stderr=subprocess.DEVNULL).returncode == 0 and os.path.exists(p_out) and os.path.getsize(p_out) > 0:
                    dim = subprocess.run(["magick", "identify", "-format", "%w %h", p_out], capture_output=True, text=True).stdout.strip().split()
                    if len(dim) == 2 and dim[0].isdigit() and dim[1].isdigit():
                        w, h = int(dim[0]), int(dim[1])
                        if w >= 640 and h >= 480:
                            save_unique(p_out, DIRS["wallpapers"], f"{stem}.png")
                        elif w <= 64 and h <= 64:
                            if save_unique(p_out, DIRS["icons"], f"{stem}.png"):
                                t_out = os.path.join(tmp_conv, f"{stem}_tr.png")
                                make_transparent(p_out, t_out)
                                save_unique(t_out, DIRS["icons_tr"], f"{stem}.png")
                        else:
                            if save_unique(p_out, DIRS["gfx"], f"{stem}.png"):
                                t_out = os.path.join(tmp_conv, f"{stem}_tr.png")
                                make_transparent(p_out, t_out)
                                save_unique(t_out, DIRS["gfx_tr"], f"{stem}.png")

for cat_dir in DIRS.values():
    for item in sorted(os.listdir(cat_dir)):
        sub = os.path.join(cat_dir, item)
        if os.path.isdir(sub) and len(os.listdir(sub)) == 1:
            only = os.listdir(sub)[0]
            dst = os.path.join(cat_dir, only)
            if not os.path.exists(dst):
                shutil.move(os.path.join(sub, only), dst)
            shutil.rmtree(sub, ignore_errors=True)

shutil.rmtree(work_dir, ignore_errors=True)

print(f"\nDone! Saved ONLY new/unique assets from {build_name} to {out_dir}:")
for name in sorted(os.listdir(out_dir)):
    fp = os.path.join(out_dir, name)
    c = sum(len(fs) for _, _, fs in os.walk(fp))
    print(f"  {name:<22}: {c:,} unique files")
