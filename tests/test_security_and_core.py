"""Tests unitarios de seguridad, autenticación, caché y modo solo lectura para uji-mcp-pack."""

from __future__ import annotations

import base64
import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

# Asegura poder importar los módulos desde la raíz del repositorio
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import aulavirtual_server as av  # noqa: E402
import gtasks_server as gt  # noqa: E402


# ---------------------------------------------------------------------------
# 1. Validación de URLs de descarga (_validate_download_url)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        "https://aulavirtual.uji.es/webservice/pluginfile.php/123/mod_resource/content/1/tema1.pdf",
        "https://docs.google.com/presentation/d/abc123/edit",
        "https://docs.google.com/document/d/xyz789/edit",
        "https://drive.google.com/file/d/file123/view",
        "https://colab.research.google.com/drive/nb123",
    ],
)
def test_validate_download_url_permite_hosts_autorizados(url: str) -> None:
    av._validate_download_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "http://aulavirtual.uji.es/file.pdf",
        "https://evil.example/payload.sh",
        "https://aulavirtual.uji.es.evil.example/file.pdf",
        "file:///etc/passwd",
        "javascript:alert(1)",
        "",
    ],
)
def test_validate_download_url_bloquea_urls_inseguras(url: str) -> None:
    with pytest.raises(ValueError, match="URL bloqueada"):
        av._validate_download_url(url)


# ---------------------------------------------------------------------------
# 2. Sanitización de nombres de archivo (_sanitize_filename)
# ---------------------------------------------------------------------------


def test_sanitize_filename_elimina_path_traversal_y_caracteres_invalidos() -> None:
    assert av._sanitize_filename("../../etc/passwd") == "passwd"
    assert av._sanitize_filename('tema 1: "intro"?.pdf') == "tema 1_ _intro__.pdf"


@pytest.mark.parametrize("bad_name", ["", "   ", ".", ".."])
def test_sanitize_filename_rechaza_nombres_vacios_o_relativos(bad_name: str) -> None:
    with pytest.raises(ValueError, match="Nombre de archivo inválido"):
        av._sanitize_filename(bad_name)


# ---------------------------------------------------------------------------
# 3. Autenticación flexible (process_auth_input) sin contaminar os.environ
# ---------------------------------------------------------------------------


def test_process_auth_input_decodifica_moodlemobile_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    token_file = tmp_path / "token.json"
    monkeypatch.setattr(av, "TOKEN_FILE", token_file)
    monkeypatch.delenv("MOODLE_TOKEN", raising=False)

    valid_token = "a" * 32
    payload = base64.b64encode(f"sig:::{valid_token}".encode("utf-8")).decode("utf-8")
    raw_url = f"moodlemobile://token={payload}"

    with patch.object(
        av,
        "call_moodle_api",
        return_value={"username": "al123456", "fullname": "Estudiante Prueba", "userid": 42},
    ) as mock_api:
        av.process_auth_input(raw_url)

    mock_api.assert_called_once_with("core_webservice_get_site_info", _token=valid_token)
    assert token_file.exists()
    assert valid_token in token_file.read_text(encoding="utf-8")
    assert "MOODLE_TOKEN" not in os.environ


def test_process_auth_input_acepta_wstoken_hex_directo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    token_file = tmp_path / "token.json"
    monkeypatch.setattr(av, "TOKEN_FILE", token_file)
    monkeypatch.delenv("MOODLE_TOKEN", raising=False)

    valid_token = "0123456789abcdef0123456789abcdef"
    with patch.object(
        av,
        "call_moodle_api",
        return_value={"username": "al123456", "fullname": "Estudiante Prueba", "userid": 42},
    ) as mock_api:
        av.process_auth_input(valid_token)

    mock_api.assert_called_once_with("core_webservice_get_site_info", _token=valid_token)
    assert token_file.exists()


def test_process_auth_input_falla_sin_contaminar_entorno_y_cae_a_cookie(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MOODLE_TOKEN", raising=False)
    hex_like_cookie = "f" * 32

    with (
        patch.object(av, "call_moodle_api", side_effect=RuntimeError("invalidtoken")),
        patch.object(av, "login_flow_from_cookie") as mock_cookie_flow,
    ):
        av.process_auth_input(hex_like_cookie)

    mock_cookie_flow.assert_called_once_with(hex_like_cookie)
    assert "MOODLE_TOKEN" not in os.environ


# ---------------------------------------------------------------------------
# 4. Caché de list_courses() e invalidación al guardar token
# ---------------------------------------------------------------------------


def test_list_courses_usa_cache_y_se_invalida_al_guardar_token(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(av, "TOKEN_FILE", tmp_path / "token.json")
    monkeypatch.setattr(av, "_courses_cache", None)
    monkeypatch.setenv("AULAVIRTUAL_WORKSPACE", str(tmp_path))

    fake_courses = [
        {"id": 101, "shortname": "SJK004-2026/2027", "fullname": "SJK004 - Big Data (2026/2027)"}
    ]

    with (
        patch.object(av, "get_user_profile", return_value={"userid": 7}) as mock_profile,
        patch.object(av, "call_moodle_api", return_value=fake_courses) as mock_api,
    ):
        first = av.list_courses()
        second = av.list_courses()

        assert first == second
        assert first[0]["code"] == "SJK004"
        assert mock_profile.call_count == 1
        assert mock_api.call_count == 1

        # Guardar un nuevo token debe invalidar la caché
        av.save_token("b" * 32, {"username": "nuevo"})
        av.list_courses()
        assert mock_api.call_count == 2


# ---------------------------------------------------------------------------
# 5. Modo solo lectura (UJI_MCP_READONLY=1)
# ---------------------------------------------------------------------------


def test_check_new_materials_bloquea_descarga_en_modo_readonly(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(av, "READ_ONLY", True)
    with pytest.raises(PermissionError, match="Modo solo lectura"):
        av.check_new_materials(download=True)


# ---------------------------------------------------------------------------
# 6. Normalización de fechas en Google Tasks
# ---------------------------------------------------------------------------


def test_gtasks_normalize_due() -> None:
    assert gt._normalize_due("2026-12-15") == "2026-12-15T00:00:00.000Z"
    assert gt._normalize_due("2026-12-15T18:30:00.000Z") == "2026-12-15T18:30:00.000Z"
    assert gt._normalize_due("") is None
    assert gt._normalize_due(None) is None
