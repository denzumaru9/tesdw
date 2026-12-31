"""Local text-to-speech adapter using the Kokoro package."""
import argparse
from pathlib import Path


def synthesize(text: str, output: str, voice: str = "af_heart",
               language: str = "a", speed: float = 1.0) -> str:
    if not text.strip():
        raise ValueError("text must not be empty")
    if not 0.5 <= speed <= 2.0:
        raise ValueError("speed must be between 0.5 and 2.0")
    try:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
    except ImportError as exc:
        raise RuntimeError("Install optional dependency: pip install -r requirements-capabilities.txt") from exc
    pipeline = KPipeline(lang_code=language)
    chunks = []
    sample_rate = 24000
    for _, _, audio in pipeline(text, voice=voice, speed=speed):
        chunks.append(np.asarray(audio, dtype=np.float32))
    if not chunks:
        raise RuntimeError("Kokoro produced no audio")
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(target), np.concatenate(chunks), sample_rate)
    return str(target)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("text")
    p.add_argument("--output", default="dw_speech.wav")
    p.add_argument("--voice", default="af_heart")
    p.add_argument("--language", default="a")
    p.add_argument("--speed", type=float, default=1.0)
    a = p.parse_args()
    print(synthesize(a.text, a.output, a.voice, a.language, a.speed))


if __name__ == "__main__":
    main()
