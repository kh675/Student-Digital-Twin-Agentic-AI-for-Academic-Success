from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shutil
import struct
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict

import requests


MESHY_IMAGE_TO_3D_URL = "https://api.meshy.ai/openapi/v1/image-to-3d"
MESHY_AVATAR_SPEC_VERSION = "student-avatar-meshy-v1"
DEFAULT_TIMEOUT_SECONDS = 900
DEFAULT_POLL_INTERVAL_SECONDS = 4
PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_GENERATED_AVATAR_DIR = PROJECT_ROOT / "frontend" / "mvc" / "DigitalTwinMVC" / "WebApplication1" / "wwwroot" / "generated-avatars"
GENERATED_AVATAR_URL_PREFIX = "/generated-avatars"
FALLBACK_AVATAR_URL_PREFIX = "/digital-twin-avatar/models"
MALE_FALLBACK_AVATAR_URL = f"{FALLBACK_AVATAR_URL_PREFIX}/male-fallback.glb"
FEMALE_FALLBACK_AVATAR_URL = f"{FALLBACK_AVATAR_URL_PREFIX}/female-fallback.glb"


def build_meshy_avatar(
    student: Dict[str, Any],
    existing_avatar: Dict[str, Any] | None = None,
    on_update: Callable[[Dict[str, Any]], None] | None = None,
) -> Dict[str, Any]:
    """Generate or reuse a Meshy GLB avatar without blocking the normal fallback flow."""

    existing_avatar = existing_avatar if isinstance(existing_avatar, dict) else {}
    input_hash = _avatar_input_hash(student)
    student_id = _safe_student_id(student)
    api_key = os.environ.get("MESHY_API_KEY", "").strip()
    reusable = _reusable_avatar(existing_avatar, input_hash, student_id)
    if reusable:
        return reusable
    localized = _localize_existing_avatar(existing_avatar, student, input_hash)
    if localized:
        _notify_update(on_update, localized)
        return localized
    refreshed = _refresh_reusable_avatar(existing_avatar, student, input_hash, api_key)
    if refreshed:
        _notify_update(on_update, refreshed)
        return refreshed
    fallback_reuse = _reuse_fallback_avatar(existing_avatar, student, input_hash, api_key)
    if fallback_reuse:
        return fallback_reuse

    if not _generation_enabled():
        local_avatar = _local_generated_avatar(input_hash)
        if local_avatar:
            return local_avatar
        return _fallback_result(input_hash, "Meshy generation is disabled to protect credits.", student=student)

    if not api_key:
        return _fallback_result(input_hash, "MESHY_API_KEY is not configured.", student=student)

    image_url = _student_photo_data_url(student)
    if not image_url:
        return _fallback_result(input_hash, "Student photo is missing.", student=student)

    timeout_seconds = _positive_int(os.environ.get("MESHY_TIMEOUT_SECONDS"), DEFAULT_TIMEOUT_SECONDS)
    poll_interval = _positive_int(os.environ.get("MESHY_POLL_INTERVAL_SECONDS"), DEFAULT_POLL_INTERVAL_SECONDS)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    existing_task_id = str(existing_avatar.get("task_id") or "").strip()
    if (
        existing_avatar.get("provider") == "meshy"
        and existing_avatar.get("status") == "pending"
        and existing_task_id
    ):
        return _poll_meshy_task(existing_task_id, student, input_hash, headers, timeout_seconds, poll_interval, on_update)

    request_payload = {
        "image_url": image_url,
        "ai_model": "latest",
        "model_type": "standard",
        "hd_texture": True,
        "enable_pbr": True,
        "target_formats": ["glb"],
        "auto_size": True,
        "origin_at": "bottom",
        "should_texture": True,
        "should_remesh": False,
        "image_enhancement": False,
        "remove_lighting": True,
        "texture_prompt": _texture_prompt(student),
    }

    try:
        created = requests.post(MESHY_IMAGE_TO_3D_URL, json=request_payload, headers=headers, timeout=30)
        if not created.ok:
            return _fallback_result(input_hash, f"Meshy create failed with status {created.status_code}.", student=student)

        task_id = (created.json() or {}).get("result")
        if not task_id:
            return _fallback_result(input_hash, "Meshy did not return a task id.", student=student)

        _notify_update(on_update, _pending_result(input_hash, task_id, 0, student=student))
        return _poll_meshy_task(task_id, student, input_hash, headers, timeout_seconds, poll_interval, on_update)
    except requests.RequestException as exc:
        return _fallback_result(input_hash, f"Meshy request failed: {exc.__class__.__name__}.", student=student)
    except ValueError:
        return _fallback_result(input_hash, "Meshy returned an invalid JSON response.", student=student)


def _poll_meshy_task(
    task_id: str,
    student: Dict[str, Any],
    input_hash: str,
    headers: Dict[str, str],
    timeout_seconds: int,
    poll_interval: int,
    on_update: Callable[[Dict[str, Any]], None] | None = None,
) -> Dict[str, Any]:
    deadline = time.monotonic() + timeout_seconds
    last_task: Dict[str, Any] = {"id": task_id, "status": "PENDING", "progress": 0}

    while time.monotonic() < deadline:
        try:
            task_response = requests.get(f"{MESHY_IMAGE_TO_3D_URL}/{task_id}", headers=headers, timeout=30)
            if not task_response.ok:
                return _fallback_result(input_hash, f"Meshy task lookup failed with status {task_response.status_code}.", task_id, student=student)
            last_task = task_response.json() or last_task
        except requests.RequestException as exc:
            return _fallback_result(input_hash, f"Meshy task lookup failed: {exc.__class__.__name__}.", task_id, last_task, student=student)
        except ValueError:
            return _fallback_result(input_hash, "Meshy returned an invalid task response.", task_id, last_task, student=student)

        status = str(last_task.get("status") or "").upper()
        progress = _safe_progress(last_task.get("progress"), 1)
        _notify_update(on_update, _pending_result(input_hash, task_id, progress, status, student=student))
        model_urls = last_task.get("model_urls") if isinstance(last_task.get("model_urls"), dict) else {}
        glb_url = str(model_urls.get("glb") or "").strip()

        if status == "SUCCEEDED" and glb_url:
            result = {
                "provider": "meshy",
                "status": "succeeded",
                "input_hash": input_hash,
                "task_id": task_id,
                "model_url": glb_url,
                "model_urls": model_urls,
                "thumbnail_url": last_task.get("thumbnail_url"),
                "expires_at": last_task.get("expires_at"),
                "progress": int(last_task.get("progress") or 100),
                "generated_at": datetime.utcnow().isoformat(),
                "spec_version": MESHY_AVATAR_SPEC_VERSION,
            }
            result = _localize_meshy_result(result, student, input_hash)
            _notify_update(on_update, result)
            return result

        if status in {"FAILED", "CANCELED"}:
            error = last_task.get("task_error") if isinstance(last_task.get("task_error"), dict) else {}
            message = error.get("message") or f"Meshy task ended with status {status}."
            result = _fallback_result(input_hash, str(message), task_id, last_task, student=student)
            _notify_update(on_update, result)
            return result

        time.sleep(poll_interval)

    result = _fallback_result(input_hash, "Meshy generation timed out.", task_id, last_task, student=student)
    _notify_update(on_update, result)
    return result


def _reusable_avatar(existing_avatar: Dict[str, Any], input_hash: str, student_id: str) -> Dict[str, Any] | None:
    if not _has_confirmed_generated_model(existing_avatar):
        return None

    model_url = _avatar_model_url(existing_avatar)
    if _local_model_exists(model_url):
        reused = dict(existing_avatar)
        reused["reused"] = True
        reused["single_avatar_per_student"] = True
        return reused

    if student_id:
        generated = _student_generated_avatar_url(student_id)
        if _local_model_exists(generated):
            reused = dict(existing_avatar)
            reused["model_url"] = generated
            reused["model_urls"] = {"glb": generated}
            reused["thumbnail_url"] = _student_generated_thumbnail_url(student_id)
            reused["reused"] = True
            reused["local_cached"] = True
            reused["single_avatar_per_student"] = True
            return reused

    if (
        existing_avatar.get("input_hash") == input_hash
        and model_url
        and not _is_expired(existing_avatar.get("expires_at"))
    ):
        reused = dict(existing_avatar)
        reused["reused"] = True
        return reused
    return None


def _refresh_reusable_avatar(existing_avatar: Dict[str, Any], student: Dict[str, Any], input_hash: str, api_key: str) -> Dict[str, Any] | None:
    task_id = str(existing_avatar.get("task_id") or "").strip()
    if (
        not api_key
        or not task_id
        or existing_avatar.get("provider") != "meshy"
        or existing_avatar.get("status") != "succeeded"
    ):
        return None

    try:
        response = requests.get(
            f"{MESHY_IMAGE_TO_3D_URL}/{task_id}",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=30,
        )
        if not response.ok:
            return None
        task = response.json() or {}
        model_urls = task.get("model_urls") if isinstance(task.get("model_urls"), dict) else {}
        glb_url = str(model_urls.get("glb") or "").strip()
        if str(task.get("status") or "").upper() != "SUCCEEDED" or not glb_url:
            return None
        refreshed = dict(existing_avatar)
        refreshed.update(
            {
                "model_url": glb_url,
                "model_urls": model_urls,
                "thumbnail_url": task.get("thumbnail_url") or existing_avatar.get("thumbnail_url"),
                "expires_at": task.get("expires_at"),
                "progress": int(task.get("progress") or 100),
                "reused": True,
                "refreshed": True,
            }
        )
        return _localize_meshy_result(refreshed, student, input_hash)
    except (requests.RequestException, ValueError):
        return None


def _reuse_fallback_avatar(existing_avatar: Dict[str, Any], student: Dict[str, Any], input_hash: str, api_key: str) -> Dict[str, Any] | None:
    if (
        existing_avatar.get("provider") != "meshy"
        or existing_avatar.get("status") != "fallback"
        or existing_avatar.get("input_hash") != input_hash
    ):
        return None

    task_id = str(existing_avatar.get("task_id") or "").strip()
    if task_id and api_key:
        refreshed = _refresh_task_as_avatar(task_id, student, input_hash, api_key)
        if refreshed:
            return refreshed

    if existing_avatar.get("fallback_reason") == "MESHY_API_KEY is not configured." and api_key:
        return None

    reused = dict(existing_avatar)
    reused["reused"] = True
    return _with_official_fallback(reused, student)


def _refresh_task_as_avatar(task_id: str, student: Dict[str, Any], input_hash: str, api_key: str) -> Dict[str, Any] | None:
    try:
        response = requests.get(
            f"{MESHY_IMAGE_TO_3D_URL}/{task_id}",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=30,
        )
        if not response.ok:
            return None
        task = response.json() or {}
        model_urls = task.get("model_urls") if isinstance(task.get("model_urls"), dict) else {}
        glb_url = str(model_urls.get("glb") or "").strip()
        if str(task.get("status") or "").upper() != "SUCCEEDED" or not glb_url:
            return None
        result = {
            "provider": "meshy",
            "status": "succeeded",
            "input_hash": input_hash,
            "task_id": task_id,
            "model_url": glb_url,
            "model_urls": model_urls,
            "thumbnail_url": task.get("thumbnail_url"),
            "expires_at": task.get("expires_at"),
            "progress": int(task.get("progress") or 100),
            "generated_at": datetime.utcnow().isoformat(),
            "spec_version": MESHY_AVATAR_SPEC_VERSION,
            "reused": True,
            "refreshed": True,
        }
        return _localize_meshy_result(result, student, input_hash)
    except (requests.RequestException, ValueError):
        return None


def _localize_existing_avatar(existing_avatar: Dict[str, Any], student: Dict[str, Any], input_hash: str) -> Dict[str, Any] | None:
    if not _has_confirmed_generated_model(existing_avatar):
        return None
    if _is_expired(existing_avatar.get("expires_at")):
        return None

    model_url = _avatar_model_url(existing_avatar)
    if not model_url or _local_model_exists(model_url):
        return None

    return _localize_meshy_result(dict(existing_avatar), student, input_hash)


def _localize_meshy_result(result: Dict[str, Any], student: Dict[str, Any], input_hash: str) -> Dict[str, Any]:
    student_id = _safe_student_id(student)
    if not student_id:
        return result

    source_model_url = _avatar_model_url(result)
    if not source_model_url:
        return result

    output_dir = _generated_avatar_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    original_path = output_dir / f"{student_id}_meshy_avatar.glb"
    web_path = output_dir / f"{student_id}_meshy_avatar_web.glb"
    thumbnail_path = output_dir / f"{student_id}_meshy_preview.png"

    try:
        source_model_path = _resolve_or_download_file(source_model_url, original_path, max_bytes=_max_download_bytes())
        optimized_path = _optimize_glb_for_web(source_model_path, web_path)
        local_model_path = optimized_path if optimized_path.exists() else source_model_path
        local_thumbnail_url = _localize_thumbnail(result, thumbnail_path)

        model_url = _public_generated_url(local_model_path)
        original_model_url = _public_generated_url(source_model_path)
        fallback_model_url = _fallback_model_url_for_student(student)
        localized = dict(result)
        localized.update(
            {
                "provider": "meshy",
                "status": "succeeded",
                "input_hash": input_hash,
                "model_url": model_url,
                "model_urls": {"glb": model_url},
                "fallback_model_url": fallback_model_url,
                "source_model_url": source_model_url,
                "local_model_path": str(local_model_path),
                "original_model_url": original_model_url,
                "local_saved": True,
                "optimized_for_web": local_model_path == web_path,
                "web_texture_max_size": _web_texture_max_size(),
                "single_avatar_per_student": True,
            }
        )
        if local_thumbnail_url:
            localized["thumbnail_url"] = local_thumbnail_url
            localized["fallback_thumbnail_url"] = local_thumbnail_url
        return localized
    except Exception as exc:
        fallback = dict(result)
        fallback["local_save_error"] = exc.__class__.__name__
        fallback["local_save_failed"] = True
        return fallback


def _localize_thumbnail(result: Dict[str, Any], thumbnail_path: Path) -> str:
    thumbnail_url = str(result.get("thumbnail_url") or result.get("thumbnailUrl") or "").strip()
    if not thumbnail_url:
        return ""

    try:
        local_path = _resolve_or_download_file(thumbnail_url, thumbnail_path, max_bytes=20 * 1024 * 1024)
        return _public_generated_url(local_path)
    except Exception:
        return thumbnail_url if thumbnail_url.startswith(GENERATED_AVATAR_URL_PREFIX + "/") else ""


def _resolve_or_download_file(url: str, destination: Path, max_bytes: int) -> Path:
    if url.startswith(GENERATED_AVATAR_URL_PREFIX + "/"):
        local_path = _generated_avatar_dir() / Path(url).name
        if local_path.exists():
            return local_path

    if url.startswith("data:"):
        comma = url.find(",")
        if comma < 0:
            raise ValueError("Invalid data URL")
        raw = url[(comma + 1):]
        data = __import__("base64").b64decode(raw)
        if len(data) > max_bytes:
            raise ValueError("Downloaded file is too large")
        destination.write_bytes(data)
        return destination

    with requests.get(url, stream=True, timeout=120) as response:
        response.raise_for_status()
        temp_path = destination.with_suffix(destination.suffix + ".tmp")
        total = 0
        with temp_path.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                total += len(chunk)
                if total > max_bytes:
                    handle.close()
                    temp_path.unlink(missing_ok=True)
                    raise ValueError("Downloaded file is too large")
                handle.write(chunk)
        temp_path.replace(destination)
    return destination


def _optimize_glb_for_web(source_path: Path, destination_path: Path) -> Path:
    try:
        from PIL import Image
    except Exception:
        if source_path != destination_path:
            shutil.copyfile(source_path, destination_path)
        return destination_path

    data = source_path.read_bytes()
    if len(data) < 28:
        raise ValueError("Invalid GLB file")

    magic, version, _ = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2:
        raise ValueError("Invalid GLB header")

    json_length, json_type = struct.unpack_from("<I4s", data, 12)
    if json_type != b"JSON":
        raise ValueError("GLB JSON chunk is missing")

    json_start = 20
    json_end = json_start + json_length
    document = json.loads(data[json_start:json_end].decode("utf-8").rstrip("\x00 \t\r\n"))
    bin_header = json_end
    bin_length, bin_type = struct.unpack_from("<I4s", data, bin_header)
    if bin_type != b"BIN\x00":
        raise ValueError("GLB BIN chunk is missing")

    bin_start = bin_header + 8
    bin_data = data[bin_start:bin_start + bin_length]
    replacements: Dict[int, bytes] = {}
    max_size = _web_texture_max_size()
    quality = _web_texture_quality()

    for image in document.get("images", []):
        buffer_view_index = image.get("bufferView")
        if buffer_view_index is None:
            continue
        view = document["bufferViews"][buffer_view_index]
        start = int(view.get("byteOffset", 0))
        end = start + int(view["byteLength"])
        original = bin_data[start:end]
        with Image.open(io.BytesIO(original)) as picture:
            has_alpha = picture.mode in {"RGBA", "LA"} or "transparency" in picture.info
            if max(picture.size) > max_size:
                picture.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            output = io.BytesIO()
            if has_alpha:
                picture.save(output, format="PNG", optimize=True)
                image["mimeType"] = "image/png"
            else:
                picture.convert("RGB").save(output, format="JPEG", quality=quality, optimize=True)
                image["mimeType"] = "image/jpeg"
            replacements[int(buffer_view_index)] = output.getvalue()

    if not replacements:
        if source_path != destination_path:
            shutil.copyfile(source_path, destination_path)
        return destination_path

    new_bin = bytearray()
    for index, view in enumerate(document.get("bufferViews", [])):
        old_start = int(view.get("byteOffset", 0))
        old_end = old_start + int(view["byteLength"])
        blob = replacements.get(index, bin_data[old_start:old_end])
        while len(new_bin) % 4:
            new_bin.append(0)
        view["byteOffset"] = len(new_bin)
        view["byteLength"] = len(blob)
        new_bin.extend(blob)

    while len(new_bin) % 4:
        new_bin.append(0)

    document["buffers"][0]["byteLength"] = len(new_bin)
    json_bytes = json.dumps(document, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "

    total_length = 12 + 8 + len(json_bytes) + 8 + len(new_bin)
    output_data = bytearray()
    output_data.extend(struct.pack("<4sII", b"glTF", 2, total_length))
    output_data.extend(struct.pack("<I4s", len(json_bytes), b"JSON"))
    output_data.extend(json_bytes)
    output_data.extend(struct.pack("<I4s", len(new_bin), b"BIN\x00"))
    output_data.extend(new_bin)
    destination_path.write_bytes(output_data)
    return destination_path


def _is_expired(expires_at: Any) -> bool:
    try:
        expires_ms = int(expires_at)
    except (TypeError, ValueError):
        return False
    return expires_ms <= int(time.time() * 1000) + 300_000


def _fallback_result(
    input_hash: str,
    reason: str,
    task_id: str | None = None,
    task: Dict[str, Any] | None = None,
    student: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    result: Dict[str, Any] = {
        "provider": "meshy",
        "status": "fallback",
        "input_hash": input_hash,
        "fallback_reason": reason,
        "fallback_model_url": _fallback_model_url_for_student(student),
        "fallback_model_urls": {"glb": _fallback_model_url_for_student(student)},
        "fallback_gender": _fallback_gender(student),
        "fallback_provider": "bundled-glb",
        "generated_at": datetime.utcnow().isoformat(),
        "spec_version": MESHY_AVATAR_SPEC_VERSION,
    }
    if task_id:
        result["task_id"] = task_id
    if task:
        result["progress"] = task.get("progress")
        result["task_status"] = task.get("status")
    return result


def _pending_result(
    input_hash: str,
    task_id: str,
    progress: Any = 0,
    task_status: str = "PENDING",
    student: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    return {
        "provider": "meshy",
        "status": "pending",
        "input_hash": input_hash,
        "task_id": task_id,
        "task_status": task_status,
        "progress": _safe_progress(progress, 0),
        "fallback_model_url": _fallback_model_url_for_student(student),
        "fallback_model_urls": {"glb": _fallback_model_url_for_student(student)},
        "fallback_gender": _fallback_gender(student),
        "fallback_provider": "bundled-glb",
        "generated_at": datetime.utcnow().isoformat(),
        "spec_version": MESHY_AVATAR_SPEC_VERSION,
    }


def _with_official_fallback(avatar: Dict[str, Any], student: Dict[str, Any] | None) -> Dict[str, Any]:
    fallback_url = _fallback_model_url_for_student(student)
    avatar["fallback_model_url"] = fallback_url
    avatar["fallback_model_urls"] = {"glb": avatar["fallback_model_url"]}
    avatar["fallback_gender"] = _fallback_gender(student)
    avatar["fallback_provider"] = "bundled-glb"
    return avatar


def _notify_update(
    callback: Callable[[Dict[str, Any]], None] | None,
    avatar: Dict[str, Any],
) -> None:
    if not callback:
        return

    try:
        callback(dict(avatar))
    except Exception:
        pass


def _safe_progress(value: Any, default: int = 0) -> int:
    try:
        progress = int(float(str(value)))
    except (TypeError, ValueError):
        progress = default
    return max(0, min(100, progress))


def _generation_enabled() -> bool:
    value = os.environ.get("MESHY_GENERATION_ENABLED", "false").strip().lower()
    return value in {"1", "true", "yes", "on"}


def _safe_student_id(student: Dict[str, Any]) -> str:
    raw = str(student.get("student_id") or "").strip()
    safe = re.sub(r"[^A-Za-z0-9_-]+", "", raw)
    if safe:
        return safe[:48]
    input_hash = _avatar_input_hash(student)
    return f"student_{input_hash[:12]}"


def _generated_avatar_dir() -> Path:
    configured = os.environ.get("MESHY_GENERATED_AVATAR_DIR", "").strip()
    return Path(configured).resolve() if configured else DEFAULT_GENERATED_AVATAR_DIR.resolve()


def _public_generated_url(path: Path) -> str:
    return f"{GENERATED_AVATAR_URL_PREFIX}/{path.name}"


def _local_model_exists(url: str) -> bool:
    if not url.startswith(GENERATED_AVATAR_URL_PREFIX + "/"):
        return False
    return (_generated_avatar_dir() / Path(url).name).exists()


def _student_generated_avatar_url(student_id: str) -> str:
    return f"{GENERATED_AVATAR_URL_PREFIX}/{student_id}_meshy_avatar_web.glb"


def _student_generated_thumbnail_url(student_id: str) -> str:
    return f"{GENERATED_AVATAR_URL_PREFIX}/{student_id}_meshy_preview.png"


def _fallback_gender(student: Dict[str, Any] | None) -> str:
    if not isinstance(student, dict):
        return "male"
    appearance = student.get("appearance") if isinstance(student.get("appearance"), dict) else {}
    avatar_payload = student.get("avatar_payload") if isinstance(student.get("avatar_payload"), dict) else {}
    raw = str(student.get("gender") or appearance.get("gender") or avatar_payload.get("gender") or "").strip().casefold()
    return "female" if raw == "female" else "male"


def _fallback_model_url_for_student(student: Dict[str, Any] | None) -> str:
    return FEMALE_FALLBACK_AVATAR_URL if _fallback_gender(student) == "female" else MALE_FALLBACK_AVATAR_URL


def _is_local_cached_avatar_override(avatar: Dict[str, Any]) -> bool:
    return str(avatar.get("task_id") or avatar.get("taskId") or "").strip() == "local-cached-model"


def _has_confirmed_generated_model(avatar: Dict[str, Any]) -> bool:
    if avatar.get("provider") != "meshy" or _is_local_cached_avatar_override(avatar):
        return False
    if _is_avatar_pending_or_failed(avatar.get("status")):
        return False

    model_url = _avatar_model_url(avatar)
    return bool(model_url) and not model_url.startswith(FALLBACK_AVATAR_URL_PREFIX + "/")


def _avatar_model_url(avatar: Dict[str, Any]) -> str:
    model_urls = avatar.get("model_urls") if isinstance(avatar.get("model_urls"), dict) else {}
    camel_model_urls = avatar.get("modelUrls") if isinstance(avatar.get("modelUrls"), dict) else {}
    return str(
        avatar.get("model_url")
        or avatar.get("modelUrl")
        or model_urls.get("glb")
        or camel_model_urls.get("glb")
        or avatar.get("url")
        or ""
    ).strip()


def _is_avatar_pending_or_failed(status: Any) -> bool:
    return str(status or "").strip().lower() in {
        "failed",
        "failure",
        "error",
        "cancelled",
        "canceled",
        "pending",
        "queued",
        "processing",
        "generating",
        "in_progress",
        "running",
    }


def _web_texture_max_size() -> int:
    return _positive_int(os.environ.get("MESHY_WEB_TEXTURE_MAX_SIZE"), 1024)


def _web_texture_quality() -> int:
    value = _positive_int(os.environ.get("MESHY_WEB_TEXTURE_QUALITY"), 88)
    return max(50, min(95, value))


def _max_download_bytes() -> int:
    megabytes = _positive_int(os.environ.get("MESHY_MAX_DOWNLOAD_MB"), 260)
    return megabytes * 1024 * 1024


def delete_meshy_avatar_storage(student_ids: Any) -> None:
    output_dir = _generated_avatar_dir()
    if not output_dir.exists():
        return

    for raw_student_id in student_ids or []:
        student_id = re.sub(r"[^A-Za-z0-9_-]+", "", str(raw_student_id or "").strip())[:48]
        if not student_id:
            continue
        for path in output_dir.glob(f"{student_id}_meshy_*"):
            if path.is_file():
                try:
                    path.unlink()
                except OSError:
                    pass


def _local_generated_avatar(input_hash: str) -> Dict[str, Any] | None:
    local_path = os.environ.get("MESHY_LOCAL_MODEL_URL", "").strip()
    if not local_path or local_path.startswith(GENERATED_AVATAR_URL_PREFIX + "/"):
        return None

    return {
        "provider": "meshy",
        "status": "succeeded",
        "input_hash": input_hash,
        "task_id": "local-cached-model",
        "model_url": local_path,
        "model_urls": {"glb": local_path},
        "thumbnail_url": os.environ.get("MESHY_LOCAL_THUMBNAIL_URL", "").strip(),
        "progress": 100,
        "generated_at": datetime.utcnow().isoformat(),
        "spec_version": MESHY_AVATAR_SPEC_VERSION,
        "reused": True,
        "local_cached": True,
        "credit_safe": True,
    }


def _avatar_input_hash(student: Dict[str, Any]) -> str:
    parts = [
        MESHY_AVATAR_SPEC_VERSION,
        _student_photo_data_url(student),
        str(student.get("gender") or ""),
        str(student.get("height_cm") or ""),
        str(student.get("weight_kg") or ""),
        str(student.get("hair_style") or ""),
        str(student.get("hair_color") or ""),
        str(student.get("eye_color") or ""),
        str(student.get("skin_tone") or ""),
        "realistic full-body student avatar white shirt black pants holding laptop",
    ]
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def _student_photo_data_url(student: Dict[str, Any]) -> str:
    photo = student.get("student_photo")
    if not isinstance(photo, dict):
        avatar_payload = student.get("avatar_payload")
        if isinstance(avatar_payload, dict):
            photo = avatar_payload.get("student_photo")
    if isinstance(photo, dict):
        return str(photo.get("data_url") or "").strip()
    return ""


def _texture_prompt(student: Dict[str, Any]) -> str:
    values = {
        "gender": student.get("gender") or "student",
        "height": student.get("height_cm") or "not specified",
        "weight": student.get("weight_kg") or "not specified",
        "hair_style": student.get("hair_style") or "natural",
        "hair_color": student.get("hair_color") or "natural",
        "eye_color": student.get("eye_color") or "natural",
        "skin_tone": student.get("skin_tone") or "natural",
    }
    prompt = (
        "Realistic full-body university student avatar based on the reference photo. "
        "Highest priority: preserve face identity, facial proportions, expression, and likeness from the photo. "
        "White shirt, black pants, holding a laptop. "
        f"Appearance: {values['gender']}, height {values['height']} cm, weight {values['weight']} kg, "
        f"{values['hair_style']} {values['hair_color']} hair, {values['eye_color']} eyes, {values['skin_tone']} skin tone. "
        "Natural realistic skin, detailed face, clean professional student look."
    )
    return prompt[:600]


def _positive_int(value: Any, default: int) -> int:
    try:
        number = int(value)
        return number if number > 0 else default
    except (TypeError, ValueError):
        return default
