"""Prepare one lecture from permitted, ordered preview streams."""

import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path


def binary():
    path = os.getenv("FFMPEG") or shutil.which("ffmpeg")
    if path:
        return path
    local = Path.home() / ".local/share/feishu-course-minutes/bin/ffmpeg"
    if local.is_file():
        return str(local)
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise RuntimeError("请安装 FFmpeg 或在当前 Python 环境安装 imageio-ffmpeg")


def ff(*args, cwd=None):
    p = subprocess.run(
        [binary(), "-hide_banner", "-nostdin", *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if p.returncode or p.stderr.strip():
        raise RuntimeError(p.stderr[-500:])
    return p.stdout.strip()


def probe(path):
    p = subprocess.run(
        [binary(), "-hide_banner", "-i", str(path)],
        check=False,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    text = p.stderr
    duration = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text)
    video = re.search(r"Video: h264[^\n]*? (\d+x\d+)[^\n]*? ([\d.]+[kM]?) tbn", text)
    audio = re.search(r"Audio: aac[^\n]*? (\d+) Hz, ([^,\n]+)", text)
    if not (duration and video and audio):
        raise ValueError("无法确认 MP4 时长或 H.264/AAC 轨道，请检查文件")
    h, m, s = map(float, duration.groups())
    return h * 3600 + m * 60 + s, video.groups() + audio.groups()


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            sha.update(block)
    return sha.hexdigest()


def merge(parts, target):
    inspected = [probe(p) for p in parts]
    if not parts or len({fmt for _, fmt in inspected}) != 1:
        raise ValueError("各段编码、分辨率或时基不一致，停止拼接")
    hashes = [
        ff(
            "-v",
            "error",
            "-i",
            str(p),
            "-map",
            "0:a:0",
            "-c",
            "copy",
            "-f",
            "hash",
            "-",
        )
        for p in parts
    ]
    if len(set(hashes)) != len(parts):
        raise ValueError("不同段包含相同音频，请排除重复段后再运行")
    if len(parts) == 1:
        parts[0].rename(target)
    else:
        listing = target.parent / "order.txt"
        if any(
            p.parent != target.parent or not re.fullmatch(r"\d+\.mp4", p.name)
            for p in parts
        ):
            raise ValueError("拼接只接受本次工作目录中的数字文件名")
        listing.write_text(
            "".join(f"file '{p.name}'\n" for p in parts), encoding="ascii"
        )
        # AAC priming may overlap at joins. Let the muxer adjust packet times,
        # then strictly read back the complete output below.
        ff(
            "-v",
            "error",
            "-n",
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            listing.name,
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-c",
            "copy",
            target.name,
            cwd=target.parent,
        )
    seconds = [s for s, _ in inspected]
    total, _ = probe(target)
    if (
        abs(sum(seconds) - total) > 1.2
        or not 10 < total <= 21600
        or target.stat().st_size > 6_000_000_000
    ):
        raise ValueError("时长、文件大小或分段合计异常，未上传")
    ff(
        "-v",
        "error",
        "-xerror",
        "-i",
        str(target),
        "-map",
        "0:v:0",
        "-map",
        "0:a:0",
        "-c",
        "copy",
        "-f",
        "null",
        "-",
    )
    return {
        "seconds": seconds,
        "duration": total,
        "bytes": target.stat().st_size,
        "sha256": digest(target),
        "audio": hashes,
    }


def prepare(tokens, work, call, ranged=None):
    binary()
    parts = []
    for n, token in enumerate(tokens):
        opts = call("drive", "+preview", "--file-token", token, "--list-only")
        if not any(
            i.get("downloadable") is True
            and i.get("type") == "mp4_360p"
            and i.get("status") == "READY"
            for i in opts["candidates"]
        ):
            raise PermissionError("没有可下载的 360p 预览，保留缺项")
        name = f"{n:04}.mp4"
        result = call(
            "drive",
            "+preview",
            "--file-token",
            token,
            "--type",
            "mp4_360p",
            "--output",
            name,
            cwd=work,
            exe=ranged,
        )
        part = work / name
        if (
            result.get("selected_type") != "mp4_360p"
            or result.get("file_token") != token
            or result.get("size_bytes") != part.stat().st_size
            or result.get("status") != "READY"
        ):
            raise ValueError("预览回执或字节数不匹配")
        parts.append(part)
    return merge(parts, work / "lesson.mp4")
