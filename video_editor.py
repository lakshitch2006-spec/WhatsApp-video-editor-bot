import subprocess
import whisper

def edit_video_pro(input_path, output_path, aspect="9:16"):
    # Transcribe (for future captions)
    try:
        model = whisper.load_model("base")
        result = model.transcribe(input_path)
        print(result["text"][:200])
    except Exception as e:
        print("Whisper error:", e)

    if aspect == "16:9":
        vf = "hqdn3d=1.5:1.5:6:6,eq=contrast=1.08:brightness=0.02:saturation=1.15,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
    else:
        vf = "hqdn3d=1.5:1.5:6:6,eq=contrast=1.08:brightness=0.02:saturation=1.15,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"

    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vf", vf,
        "-af", "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11,volume=1.2",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k",
        output_path
    ]
    subprocess.run(cmd, check=True)
    return output_path
