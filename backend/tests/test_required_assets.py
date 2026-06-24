from pathlib import Path


def test_required_prompt_assets_exist():
    """The runtime draft and translation paths depend on these prompt/template files."""
    backend_dir = Path(__file__).resolve().parents[1]

    required = [
        backend_dir / "prompts" / "drafter_prompt.txt",
        backend_dir / "prompts" / "translator_prompt.txt",
        backend_dir / "prompts" / "templates" / "general_notice.txt",
        backend_dir / "prompts" / "templates" / "fire_smoke.txt",
        backend_dir / "prompts" / "templates" / "weather_flooding.txt",
        backend_dir / "prompts" / "templates" / "security_lockdown.txt",
        backend_dir / "prompts" / "templates" / "health_medical.txt",
        backend_dir / "prompts" / "templates" / "transport_delay.txt",
    ]

    missing = [str(path.relative_to(backend_dir)) for path in required if not path.exists()]

    assert not missing, f"Missing required backend prompt/template assets: {missing}"
