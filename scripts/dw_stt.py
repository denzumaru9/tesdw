"""Offline speech-to-text adapter using faster-whisper."""
import argparse, json
from pathlib import Path


def transcribe(audio_path: str, model_size: str = "base", device: str = "cpu",
               compute_type: str = "int8", language: str | None = None) -> dict:
    path = Path(audio_path)
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("Install optional dependency: pip install -r requirements-capabilities.txt") from exc
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segments, info = model.transcribe(str(path), language=language, vad_filter=True)
    rows = [{"start": s.start, "end": s.end, "text": s.text.strip()} for s in segments]
    return {"language": info.language, "language_probability": info.language_probability,
            "duration": info.duration, "segments": rows, "text": " ".join(x["text"] for x in rows)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("audio")
    p.add_argument("--model", default="base")
    p.add_argument("--language")
    p.add_argument("--device", default="cpu")
    p.add_argument("--compute-type", default="int8")
    a = p.parse_args()
    print(json.dumps(transcribe(a.audio, a.model, a.device, a.compute_type, a.language),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
