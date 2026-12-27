#!/usr/bin/env python3
"""Packs scenes and sends them to the clock over Wi-Fi. Needs node, ffmpeg and gifsicle.

    python3 send_scene.py octopus-family beach-to-volcano-half    check, pack and send, replacing ones with the same name
    python3 send_scene.py --list                                  what's on the clock
    python3 send_scene.py --delete octopus-family
    python3 send_scene.py --pack-only FOLDER octopus-family       pack into FOLDER, without the clock
"""
import argparse, json, re, shutil, socket, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPARE = 150_000                      # Bytes to leave free on the clock


def die(why):
    sys.exit(f"{why}")


def stored(folder):                  # The clock keeps files in 4 KB blocks
    return sum(-(-f.stat().st_size // 4096) * 4096 for f in folder.iterdir()) + 8192


def pack(name, out):
    """Stills become one-frame GIFs, which are smaller, and the only kind of picture the clock's player reads"""
    source, out = HERE / "scenes" / name, out / name
    if not (source / "scene.txt").is_file():
        die(f"There's no scene called {name}")
    if not re.fullmatch(r"[a-z0-9_-]{1,24}", name):
        die(f"{name}: the clock needs lower case letters, digits, - and _, at most 24 of them")
    if subprocess.run(["node", str(HERE / "check_scene.mjs"), str(source)]).returncode:
        die(f"{name} has errors, so it wasn't packed")
    out.mkdir(parents=True)
    gifs, stills, lines = set(), set(), []
    for line in (source / "scene.txt").read_text().splitlines():
        words = line.split("#")[0].lower().split()
        if not words or words[0].lower() == "name":
            continue
        if words[1:2] == ["lights"]:
            pass
        elif len(words) > 4 and words[3] == "show":
            stills.add(words[4])
            words[4] = "still-" + Path(words[4]).stem + ".gif"
        elif len(words) > 4:
            gifs.add(words[4])
        lines.append(" ".join(words))
    (out / "scene.txt").write_text("\n".join(lines) + "\n")
    for f in gifs:
        shutil.copyfile(source / f, out / f)

    def still(f):
        target = out / ("still-" + Path(f).stem + ".gif")
        raw = out / (target.stem + ".raw")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(source / f), "-filter_complex",
                        "split[a][b];[a]palettegen=max_colors=256:reserve_transparent=0[p];[b][p]paletteuse=dither=none",
                        "-frames:v", "1", "-f", "gif", str(raw)], check=True)
        subprocess.run(["gifsicle", "-O3", str(raw), "-o", str(target)], check=True)
        raw.unlink()
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(still, sorted(stills)))
    for f in out.iterdir():
        if not re.fullmatch(r"[a-z0-9_-]{1,40}\.(gif|txt)", f.name):
            die(f"{f.name}: the clock needs lower case letters, digits, - and _ in file names")
    return out


class Clock:
    def __init__(self, host):
        try:
            self.base = "http://" + socket.gethostbyname(host)
        except OSError:
            die(f"Can't find the clock at {host}. Is it on, and on the same Wi-Fi? Or use --host with its address.")

    def ask(self, path, data=None, headers={}, tries=5):
        for left in range(tries, 0, -1):
            try:
                with urllib.request.urlopen(urllib.request.Request(self.base + path, data, headers), timeout=30) as r:
                    return r.read()
            except urllib.error.HTTPError as e:
                why = e.read().decode(errors="replace").strip()
                if e.code != 409 or left == 1:          # 409: a scene's still closing its files
                    die(f"The clock refused {path.split('?')[0]}: {e.code} {why}")
            except OSError as e:
                if left == 1:
                    die(f"Lost touch with the clock: {e}")
            time.sleep(1)

    def info(self):
        return json.loads(self.ask("/scene_list"))

    def delete(self, name):
        while b"more" in self.ask("/scene_delete", urllib.parse.urlencode({"scene": name}).encode()):
            pass

    def upload(self, name, file):
        body, mark = file.read_bytes(), uuid.uuid4().hex
        data = (f'--{mark}\r\nContent-Disposition: form-data; name="file"; filename="{file.name}"\r\n'
                f"Content-Type: application/octet-stream\r\n\r\n").encode() + body + f"\r\n--{mark}--\r\n".encode()
        for _ in range(3):
            self.ask(f"/scene_file?scene={name}", data, {"Content-Type": f"multipart/form-data; boundary={mark}"})
            if self.ask(f"/scenes/{name}/{file.name}") == body:
                return
        die(f"{file.name} didn't arrive intact")


def show(info):
    print(f"On the clock: {', '.join(info['scenes']) or 'no scenes'}. {info['free'] / 1e6:.2f} MB free.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("scenes", nargs="*")
    p.add_argument("--host", default="ipstubegen3.local")
    p.add_argument("--list", action="store_true")
    p.add_argument("--delete", action="store_true")
    p.add_argument("--pack-only", metavar="FOLDER")
    a = p.parse_args()
    if a.pack_only:
        for name in a.scenes:
            print(f"{name}: {stored(pack(name, Path(a.pack_only))) / 1e6:.2f} MB")
        return
    if not a.scenes and not a.list:
        p.error("name a scene, or use --list")
    clock = Clock(a.host)
    if a.list:
        return show(clock.info())
    if a.delete:
        for name in a.scenes:
            if name not in clock.info()["scenes"]:
                die(f"{name} isn't on the clock")
            clock.delete(name)
        clock.ask("/scene_release", b"")
        return show(clock.info())

    with tempfile.TemporaryDirectory() as t:
        packed = [pack(name, Path(t)) for name in a.scenes]
        info = clock.info()
        for f in packed:
            if re.search(r"^\S+ lights ", (f / "scene.txt").read_text(), re.M) and not info.get("lights"):
                die(f"{f.name} has lights, which the clock's firmware is too old for. Nothing was changed.")
            if re.search(r"^(climax|warning) ", (f / "scene.txt").read_text(), re.M) and not info.get("climax"):
                die(f"{f.name} has a climax or a warning, which the clock's firmware is too old for. Nothing was changed.")
        need = sum(map(stored, packed))
        sizes = dict(zip(info["scenes"], info["sizes"]))
        for f in packed:
            print(f"{f.name}: {stored(f) / 1e6:.2f} MB, {len(list(f.iterdir()))} files{' (replaces the one on the clock)' if f.name in sizes else ''}")
        room = info["free"] + sum(sizes.get(f.name, 0) for f in packed) - SPARE
        if need > room:
            die(f"That needs {need / 1e6:.2f} MB and there's room for {room / 1e6:.2f} MB. Nothing was changed.")
        for f in packed:
            clock.delete(f.name)     # Also clears up after a send that was cut short
        for f in packed:
            # The script goes last, as the clock ignores a scene without one
            files = sorted(f.glob("*.gif")) + [f / "scene.txt"]
            for n, file in enumerate(files, 1):
                print(f"\r{f.name}: sending {n} of {len(files)} ", end="", flush=True)
                clock.upload(f.name, file)
            print(f"\r{f.name}: sent and checked      ")
        clock.ask("/scene_release", b"")
        show(clock.info())


if __name__ == "__main__":
    main()
