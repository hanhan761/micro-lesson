"""Build a storyboard, subtitles, and optionally a narrated still-image lesson."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def stamp(ms):
    seconds, millis = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def asset(root, name, allowed):
    p = (root / name).resolve()
    if root not in p.parents or p.suffix.lower() not in allowed or not p.is_file():
        raise ValueError(f"Expected a local lesson asset: {name}")
    return p


def run(cmd):
    subprocess.run(cmd, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def render(root, shots, out, voice, ms):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    base = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin"]
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        playlist = folder / "shots.txt"
        entries = []
        for i, shot in enumerate(shots):
            image = asset(root, shot["image"], {".png", ".jpg", ".jpeg"})
            # A controlled file name keeps user input out of the concat manifest.
            name = f"frame{i}.png"
            run(base + ["-protocol_whitelist", "file", "-i", str(image), "-vf",
                        "scale=1280:720:force_original_aspect_ratio=decrease,"
                        "pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,format=rgb24",
                        "-frames:v", "1", str(folder / name)])
            entries.extend([f"file '{name}'", f"duration {shot['ms']/1000:.3f}"])
        entries.append(f"file '{name}'")
        playlist.write_text("\n".join(entries)+"\n", encoding="utf8")
        cmd = base + ["-f", "concat", "-safe", "1", "-i", str(playlist)]
        if voice:
            cmd += ["-i", str(asset(root, voice, {".wav", ".mp3", ".m4a"}))]
        cmd += ["-i", str(out / "lesson.srt"), "-map", "0:v"]
        if voice:
            cmd += ["-map", "1:a", "-c:a", "aac"]
        run(cmd + ["-map", "2:s" if voice else "1:s", "-c:s", "mov_text",
                   "-vf", "fps=25",
                   "-t", str(ms/1000), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                   "-movflags", "+faststart", str(out / "lesson.mp4")])


def build(src, out, video=False):
    doc = json.loads(src.read_text(encoding="utf-8-sig"))
    shots = doc["shots"]
    if not shots:
        raise ValueError("No shots")
    t, subs = 0, []
    md = [f"# {doc['title']}", doc["goal"], "依据："+doc["source"]]
    for i, shot in enumerate(shots, 1):
        duration = shot["ms"]
        if type(duration) is not int or not 40 <= duration <= 600000:
            raise ValueError(f"Shot {i}: expected 40..600000 ms")
        text = " ".join(shot["speech"].split())
        if not text or not shot["visual"].strip():
            raise ValueError(f"Missing narration or action in shot {i}")
        span = f"{stamp(t)} --> {stamp(t+duration)}"
        subs.append(f"{i}\n{span}\n{text}\n\n")
        md.append(f"## {i}. {span}\n\n画面：{shot['visual']}\n\n口播：{text}")
        if len(text)*1000 > duration*6:
            md.append("复核：语速可能过快，请试读。")
        t += duration
    md.extend(["## 迁移练习", doc["exercise"], "教师核对："+doc["answer"]])
    out.mkdir(parents=True, exist_ok=False)
    (out/"storyboard.md").write_text("\n\n".join(md), encoding="utf8")
    (out/"lesson.srt").write_text("".join(subs), encoding="utf8")
    if video:
        render(src.resolve().parent, shots, out, doc.get("voice"), t)
    print(f"{len(shots)} shots, {t} ms")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--video", action="store_true")
    args = p.parse_args()
    build(args.source, args.output, args.video)
