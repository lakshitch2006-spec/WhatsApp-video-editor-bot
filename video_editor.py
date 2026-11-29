import subprocess

FILTERS = {
    "9:16": "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
    "16:9": "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
}
COLOR = "eq=contrast=1.08:brightness=0.02:saturation=1.15"


def edit_video_pro(input_path, output_path, aspect="9:16"):
    vf = f"{COLOR},{FILTERS.get(aspect, FILTERS['9:16'])},format=yuv420p"

    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-map", "0:v:0", "-map", "0:a:0?",
        "-vf", vf,
        "-af", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
        "-maxrate", "2500k", "-bufsize", "5000k",
        "-profile:v", "high", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "128k",
        "-threads", "2",
        output_path,
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True,
                       text=True, timeout=600)
    except subprocess.CalledProcessError as e:
        print("ffmpeg error:", e.stderr[-1500:])
        raise
    return output_path
