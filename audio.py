import pathlib
import shutil
import subprocess
import sys
import pygame

if getattr(sys, "frozen", False):
    BASE_DIR = pathlib.Path(sys.executable).resolve().parent
else:
    BASE_DIR = pathlib.Path(__file__).resolve().parent
MUSIC_DIR = BASE_DIR / "music"
PLAYABLE = (".ogg", ".wav", ".mp3", ".flac")
CONVERT_FROM = (".m4a", ".aac", ".wma")


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    for p in (r"C:\ffmpeg\bin\ffmpeg.exe",
              r"C:\Program Files\ffmpeg\bin\ffmpeg.exe"):
        if pathlib.Path(p).is_file():
            return p
    return None


def _stale(src, dst):
    return (not dst.exists()) or dst.stat().st_mtime < src.stat().st_mtime


def preconvert_all():
    """启动时调一次：把 music/ 里的 m4a 批量转成 ogg。已转过的跳过。"""
    if not MUSIC_DIR.is_dir():
        print("[audio] 音乐目录不存在:", MUSIC_DIR)
        return
    todo = []
    for src in sorted(MUSIC_DIR.iterdir()):
        if src.suffix.lower() in CONVERT_FROM:
            dst = src.with_suffix(".ogg")
            if _stale(src, dst):
                todo.append((src, dst))
    if not todo:
        return
    ffmpeg = find_ffmpeg()
    if ffmpeg is None:
        print("[audio] 找不到 ffmpeg，跳过转码")
        return
    print("[audio] 需要转码", len(todo), "个文件")
    for i, (src, dst) in enumerate(todo, 1):
        print("  [%d/%d] %s" % (i, len(todo), src.name))
        try:
            subprocess.run(
                [ffmpeg, "-y", "-nostdin", "-hide_banner", "-loglevel", "error",
                 "-i", str(src), "-vn", "-c:a", "libvorbis", "-q:a", "5", str(dst)],
                check=True,
            )
        except subprocess.CalledProcessError as e:
            print("    失败 (exit %s)，保留原文件" % e.returncode)
        except OSError as e:
            print("    无法启动 ffmpeg:", e)


def resolve(stem):
    """名字 -> 可播放的文件路径；没有就返回 None。"""
    if not stem:
        return None
    for ext in PLAYABLE:
        p = MUSIC_DIR / (stem + ext)
        if p.exists():
            return p
    return None


class Bgm:
    def __init__(self, volume=0.6):
        self.volume = volume
        self.current = None
        self.ok = False
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.ok = True
        except pygame.error as e:
            print("[audio] 音频设备初始化失败，静音运行:", e)

    def play(self, stem, loops=-1, fade_ms=800):
        if stem == self.current:          # 同一首，不重复切
            return
        self.current = stem
        if not self.ok or not stem:
            return
        path = resolve(stem)
        if path is None:
            print("[audio] 没有这首:", stem)
            return
        pygame.mixer.music.stop()
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(self.volume)
        pygame.mixer.music.play(loops, fade_ms=fade_ms)

    def stop(self, fade_ms=800):
        self.current = None
        if not self.ok:
            return
        if fade_ms > 0:
            pygame.mixer.music.fadeout(fade_ms)
        else:
            pygame.mixer.music.stop()

    def close(self):
        if self.ok:
            pygame.mixer.quit()