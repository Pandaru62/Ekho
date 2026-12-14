import hashlib
import json


def compute_audio_hash(
    *,
    text: str,
    provider: str,
    voice: str,
    rate_percent: int,
) -> str:

    audio_json = json.dumps(
        {
            "text": text,
            "provider": provider,
            "voice": voice,
            "rate_percent": rate_percent,
        },
        sort_keys=True,
        ensure_ascii=False,
        separators=(",",":")
    )

    encoded_params = audio_json.encode("utf-8")

    result = hashlib.sha256(encoded_params)

    return result.hexdigest()