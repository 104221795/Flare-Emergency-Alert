import json
from collections import OrderedDict
from threading import Lock
from typing import List, Optional, Tuple

from backend.logger import get_logger
import backend.config as config

logger = get_logger(__name__)
EMBEDDING_CACHE_MAX_ITEMS = 256

_embedding_cache: OrderedDict[
    tuple[str, str, Optional[int], str],
    List[float],
] = OrderedDict()
_embedding_cache_lock = Lock()


def _get_cached_embedding(cache_key):
    with _embedding_cache_lock:
        cached = _embedding_cache.get(cache_key)

        if cached is not None:
            _embedding_cache.move_to_end(cache_key)

        return cached


def _store_cached_embedding(cache_key, embedding):
    with _embedding_cache_lock:
        _embedding_cache[cache_key] = embedding
        _embedding_cache.move_to_end(cache_key)

        while len(_embedding_cache) > EMBEDDING_CACHE_MAX_ITEMS:
            _embedding_cache.popitem(last=False)


def _call_ollama_http(model: str, url: str, prompt: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        import httpx
    except Exception as e:
        logger.debug("httpx not available for Ollama: %s", e)
        return None, f"httpx not available: {e}"

    endpoint = url.rstrip("/") + "/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "temperature": 0.0,
    }

    try:
        resp = httpx.post(endpoint, json=payload, timeout=30.0)
    except Exception as e:
        logger.info("Ollama HTTP request error: %s", e)
        return None, str(e)

    try:
        data = resp.json()
        if isinstance(data, dict):
            if data.get("response"):
                return str(data["response"]).strip(), None
            if data.get("text"):
                return str(data["text"]).strip(), None
            if data.get("output"):
                return str(data["output"]).strip(), None
    except Exception:
        pass

    text = (resp.text or "").strip()
    if text:
        parts = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue

            if isinstance(obj, dict):
                chunk = obj.get("response") or obj.get("text") or obj.get("output") or obj.get("content")
                if chunk and not isinstance(chunk, (list, dict)):
                    parts.append(str(chunk))

        if parts:
            return "".join(parts).strip(), None

    if resp.status_code == 200 and text:
        return text, None

    return None, f"status {resp.status_code}"


def _call_ollama_cli(model: str, prompt: str) -> Tuple[Optional[str], Optional[str]]:
    import subprocess

    try:
        proc = subprocess.run(
            ["ollama", "run", model],
            input=prompt,
            capture_output=True,
            text=True,
            timeout=45,
        )

        if proc.returncode == 0 and proc.stdout:
            return proc.stdout.strip(), None

        return None, f"Ollama CLI failed code={proc.returncode} stderr={proc.stderr.strip()}"

    except FileNotFoundError:
        return None, "ollama binary not found"

    except Exception as e:
        return None, str(e)


def _call_ollama(prompt: str) -> Tuple[Optional[str], Optional[str]]:
    model = getattr(config, "OLLAMA_MODEL", None)
    url = getattr(config, "OLLAMA_URL", None)

    if not model or not url:
        return None, "OLLAMA_MODEL or OLLAMA_URL not configured"

    text, err = _call_ollama_http(model, url, prompt)
    if text:
        return text, None

    logger.info("Ollama HTTP failed, falling back to CLI: %s", err)
    return _call_ollama_cli(model, prompt)


def _call_gemini(prompt: str) -> Tuple[Optional[str], Optional[str]]:
    api_key = getattr(config, "GEMINI_API_KEY", None)
    model = getattr(config, "GEMINI_MODEL", None)

    if not api_key or not model:
        return None, "GEMINI_API_KEY or GEMINI_MODEL not configured"

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=prompt,
        )

        if hasattr(response, "text") and response.text:
            return response.text, None

        if hasattr(response, "candidates") and response.candidates:
            parts = response.candidates[0].content.parts
            if parts and hasattr(parts[0], "text"):
                return parts[0].text, None

        return None, "Gemini returned no text content"

    except Exception as e:
        return None, str(e)


def _call_openai(prompt: str) -> Tuple[Optional[str], Optional[str]]:
    api_key = getattr(config, "OPENAI_API_KEY", None)
    model = getattr(config, "OPENAI_MODEL", None)

    if not api_key or not model:
        return None, "OPENAI_API_KEY or OPENAI_MODEL not configured"

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=model,
            input=prompt,
        )

        text = getattr(response, "output_text", None)
        if text:
            return text, None

        return None, "OpenAI returned no text content"

    except Exception as e:
        return None, str(e)


def _optional_int(value) -> Optional[int]:
    if value in (None, ""):
        return None

    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return None

    return parsed if parsed > 0 else None


def _normalize_vector(value) -> Optional[List[float]]:
    if not isinstance(value, list) or not value:
        return None

    try:
        return [float(item) for item in value]
    except (TypeError, ValueError):
        return None


def _embedding_dimensions_for(provider: str) -> Optional[int]:
    provider = (provider or "").lower()

    if provider == "openai":
        return _optional_int(
            getattr(config, "OPENAI_EMBEDDING_DIMENSIONS", None)
        )

    if provider == "gemini":
        return _optional_int(
            getattr(config, "GEMINI_EMBEDDING_DIMENSIONS", None)
        )

    return None


def _embedding_cache_key(
    provider: str,
    model: str,
    dimensions: Optional[int],
    text: str,
):
    return (provider, model, dimensions, text)


def _call_openai_embedding(
    text: str,
) -> Tuple[Optional[List[float]], Optional[str]]:
    api_key = getattr(config, "OPENAI_API_KEY", None)
    model = getattr(config, "OPENAI_EMBEDDING_MODEL", None)
    dimensions = _embedding_dimensions_for("openai")

    if not api_key or not model:
        return None, "OPENAI_API_KEY or OPENAI_EMBEDDING_MODEL not configured"

    cache_key = _embedding_cache_key(
        "openai",
        model,
        dimensions,
        text,
    )

    cached = _get_cached_embedding(cache_key)
    if cached is not None:
        return cached, None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)

        payload = {
            "model": model,
            "input": text,
        }

        if dimensions is not None:
            payload["dimensions"] = dimensions

        response = client.embeddings.create(**payload)

        data = getattr(response, "data", None)
        if data and len(data) > 0:
            embedding = _normalize_vector(
                getattr(data[0], "embedding", None)
            )

            if embedding:
                _store_cached_embedding(cache_key, embedding)

                return embedding, None

        return None, "OpenAI returned no embedding"

    except Exception as e:
        return None, str(e)


def _call_gemini_embedding(
    text: str,
) -> Tuple[Optional[List[float]], Optional[str]]:
    api_key = getattr(config, "GEMINI_API_KEY", None)
    model = getattr(config, "GEMINI_EMBEDDING_MODEL", None)
    dimensions = _embedding_dimensions_for("gemini")

    if not api_key or not model:
        return None, "GEMINI_API_KEY or GEMINI_EMBEDDING_MODEL not configured"

    cache_key = _embedding_cache_key(
        "gemini",
        model,
        dimensions,
        text,
    )

    cached = _get_cached_embedding(cache_key)
    if cached is not None:
        return cached, None

    try:
        from google import genai

        client = genai.Client(api_key=api_key)

        kwargs = {
            "model": model,
            "contents": text,
        }

        if dimensions is not None:
            from google.genai.types import EmbedContentConfig

            kwargs["config"] = EmbedContentConfig(
                output_dimensionality=dimensions,
            )

        response = client.models.embed_content(**kwargs)

        embeddings = getattr(response, "embeddings", None)
        if embeddings and len(embeddings) > 0:
            embedding = _normalize_vector(
                getattr(embeddings[0], "values", None)
            )

            if embedding:
                _store_cached_embedding(cache_key, embedding)

                return embedding, None

        return None, "Gemini returned no embedding"

    except Exception as e:
        return None, str(e)


def _call_ollama_embedding_http(
    model: str,
    url: str,
    text: str,
) -> Tuple[Optional[List[float]], Optional[str]]:
    try:
        import httpx
    except Exception as e:
        logger.debug("httpx not available for Ollama embeddings: %s", e)
        return None, f"httpx not available: {e}"

    endpoint = url.rstrip("/") + "/api/embed"

    payload = {
        "model": model,
        "input": text,
    }

    try:
        resp = httpx.post(endpoint, json=payload, timeout=45.0)
    except Exception as e:
        logger.info("Ollama embedding HTTP request error: %s", e)
        return None, str(e)

    if resp.status_code >= 400:
        return None, f"status {resp.status_code}: {resp.text[:300]}"

    try:
        data = resp.json()
    except Exception as e:
        return None, f"invalid JSON from Ollama embedding endpoint: {e}"

    embeddings = data.get("embeddings") if isinstance(data, dict) else None

    if embeddings and isinstance(embeddings, list):
        first = embeddings[0] if embeddings else None
        embedding = _normalize_vector(first)

        if embedding:
            return embedding, None

    return None, "Ollama returned no embedding"


def _call_ollama_embedding_cli(
    model: str,
    text: str,
) -> Tuple[Optional[List[float]], Optional[str]]:
    import subprocess

    try:
        proc = subprocess.run(
            ["ollama", "run", model],
            input=text,
            capture_output=True,
            text=True,
            timeout=45,
        )

    except FileNotFoundError:
        return None, "ollama binary not found"

    except Exception as e:
        return None, str(e)

    if proc.returncode != 0:
        return (
            None,
            f"Ollama embedding CLI failed code={proc.returncode} "
            f"stderr={proc.stderr.strip()}",
        )

    output = (proc.stdout or "").strip()

    if not output:
        return None, "Ollama embedding CLI returned no output"

    try:
        parsed = json.loads(output)
    except Exception as e:
        return None, f"Ollama embedding CLI returned non-JSON output: {e}"

    embedding = _normalize_vector(parsed)

    if embedding:
        return embedding, None

    return None, "Ollama embedding CLI output was not a vector"


def _call_ollama_embedding(
    text: str,
) -> Tuple[Optional[List[float]], Optional[str]]:
    model = getattr(config, "OLLAMA_EMBEDDING_MODEL", None)
    url = getattr(config, "OLLAMA_URL", None)

    if not model:
        return None, "OLLAMA_EMBEDDING_MODEL not configured"

    cache_key = _embedding_cache_key(
        "ollama",
        model,
        None,
        text,
    )

    cached = _get_cached_embedding(cache_key)
    if cached is not None:
        return cached, None

    if url:
        vector, err = _call_ollama_embedding_http(model, url, text)

        if vector:
            _store_cached_embedding(cache_key, vector)

            return vector, None

        logger.info("Ollama embedding HTTP failed, falling back to CLI: %s", err)

    vector, err = _call_ollama_embedding_cli(model, text)

    if vector:
        _store_cached_embedding(cache_key, vector)

        return vector, None

    return None, err


def _embedding_provider_order(
    backend: str,
    allow_fallback: bool = True,
) -> list[str]:
    backend = (backend or "auto").lower().strip()

    if backend == "auto" and getattr(config, "DEFAULT_BACKEND", None):
        backend = str(config.DEFAULT_BACKEND).lower().strip() or "auto"

    if backend == "auto":
        return ["gemini", "openai", "ollama"] if allow_fallback else []

    known_orders = {
        "ollama": ["ollama", "gemini", "openai"],
        "gemini": ["gemini", "openai", "ollama"],
        "openai": ["openai", "gemini", "ollama"],
        "solar": ["ollama", "gemini", "openai"],
    }

    order = known_orders.get(
        backend,
        [backend, "gemini", "openai", "ollama"],
    )

    if not allow_fallback:
        return order[:1]

    return order


def call_embedding(
    text: str,
    backend: str = "auto",
    allow_fallback: bool = True,
) -> Tuple[Optional[List[float]], Optional[str]]:
    """
    Returns (embedding_vector, provider_name).

    The provider order follows DEFAULT_BACKEND when backend="auto".
    Set allow_fallback=False when comparing vectors that must come from the
    same embedding model/provider.
    """

    text = str(text or "").strip()

    if not text:
        raise RuntimeError("Cannot embed empty text")

    errors = []

    for provider in _embedding_provider_order(
        backend,
        allow_fallback=allow_fallback,
    ):
        if provider == "openai":
            vector, err = _call_openai_embedding(text)

        elif provider == "gemini":
            vector, err = _call_gemini_embedding(text)

        elif provider == "ollama":
            vector, err = _call_ollama_embedding(text)

        else:
            err = f"Unknown embedding provider: {provider}"
            vector = None

        if vector:
            logger.info(
                "Embedding provider succeeded: %s dim=%s",
                provider,
                len(vector),
            )

            return vector, provider

        logger.info("Embedding provider failed: %s | %s", provider, err)
        errors.append(f"{provider}: {err or 'unknown error'}")

    raise RuntimeError(
        "All embedding providers failed: " + " | ".join(errors)
    )


def call_llm(prompt: str, backend: str = "auto", mode: str = "default") -> Tuple[Optional[str], Optional[str]]:
    """
    Returns (text, provider_name).
    Raises RuntimeError if all providers fail.
    """
    backend = (backend or "auto").lower()

    if backend == "auto":
        if config.DEFAULT_BACKEND and config.DEFAULT_BACKEND != "auto":
            backend = config.DEFAULT_BACKEND.lower()

    if backend != "auto":
        if backend == "ollama":
            order = ["ollama", "gemini", "openai"]
        elif backend == "gemini":
            order = ["gemini", "openai", "ollama"]
        elif backend == "openai":
            order = ["openai", "gemini", "ollama"]
        elif backend == "solar":
            if mode == "translation":
                order = ["openai", "gemini", "ollama"]
            else:
                order = ["ollama", "gemini", "openai"]
        else:
            order = ["ollama", "gemini", "openai"]

    else:
        # AUTO MODE → decide based on task type
        if mode == "translation":
            order = ["gemini", "openai", "ollama"]
        else:
            # default (drafting, etc.)
            order = ["ollama", "gemini", "openai"]

    errors = []

    for provider in order:
        if provider == "ollama":
            text, err = _call_ollama(prompt)
        elif provider == "gemini":
            text, err = _call_gemini(prompt)
        else:
            text, err = _call_openai(prompt)

        if text:
            logger.info("LLM provider succeeded: %s", provider)
            return text, provider

        logger.info("LLM provider failed: %s | %s", provider, err)
        errors.append(f"{provider}: {err or 'unknown error'}")

    raise RuntimeError("All LLM providers failed: " + " | ".join(errors))