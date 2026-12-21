import re

import pytest

from ekho.utils.hashing import compute_audio_hash


@pytest.fixture
def audio_params() -> dict[str, str | int]:
    return {
        "text": "Το σπίτι",
        "provider": "edge-tts",
        "voice": "el-GR-NestorasNeural",
        "rate_percent": -30,
    }

def test_hash_with_same_params(audio_params) -> None:    
    params_randomized = {
        "voice": "el-GR-NestorasNeural",
        "rate_percent": -30,
        "provider": "edge-tts",
        "text": "Το σπίτι",
    }
    
    reference_hash = compute_audio_hash(**audio_params)
    reference_randomized_hash = compute_audio_hash(**params_randomized)
    
    assert reference_hash == reference_randomized_hash
    
@pytest.mark.parametrize(
    "field, value",
    [
        ("text", "Ο σκύλος"),
        ("provider", "provider-2"),
        ("voice", "el-GR-AthinaNeural"),
        ("rate_percent", -10),
    ],
)
def test_hash_with_diff_params(audio_params, field:str, value:str | int) -> None:
    modified_params = {
        **audio_params,
        field: value,
    }
    
    reference_hash = compute_audio_hash(**audio_params)
    modified_hash = compute_audio_hash(**modified_params)
    
    assert reference_hash != modified_hash

def test_hash_format(audio_params) -> None:

    reference_hash = compute_audio_hash(**audio_params)
    print("🚀 ~ test_hash_format ~ reference_hash:", reference_hash)
    assert len(reference_hash) == 64
    assert re.fullmatch(r"[0-9a-f]{64}", reference_hash)