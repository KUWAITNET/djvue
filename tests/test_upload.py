import os

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse

from djvue import defaults

UPLOAD_URL = reverse("djvue:file_upload")
JSON = "application/json"


def upload(client, name="report.txt", content=b"hello", content_type="text/plain", url=UPLOAD_URL):
    return client.post(url, {"file": SimpleUploadedFile(name, content, content_type=content_type)}, HTTP_ACCEPT=JSON)


def test_upload_stores_file_in_upload_dir(client):
    response = upload(client)
    assert response.status_code == 201, response.content
    data = response.json()
    assert data["filename"] == "report.txt"
    upload_dir = os.path.realpath(defaults.upload_dir())
    assert os.path.dirname(os.path.realpath(data["path"])) == upload_dir
    with open(data["path"], "rb") as fh:
        assert fh.read() == b"hello"


def test_upload_large_file_is_streamed_to_disk(client):
    content = os.urandom(3 * 1024 * 1024)  # above FILE_UPLOAD_MAX_MEMORY_SIZE
    data = upload(client, name="big.bin", content=content, content_type="application/octet-stream").json()
    assert os.path.getsize(data["path"]) == len(content)


def test_upload_without_file_is_a_400_not_a_500(client):
    response = client.post(UPLOAD_URL, {}, HTTP_ACCEPT=JSON)
    assert response.status_code == 400
    assert "file" in response.json()


def test_stored_name_ignores_client_filename(client):
    response = upload(client, name="../../../etc/evil.txt")
    assert response.status_code == 201
    data = response.json()
    assert data["filename"] == "evil.txt"
    assert os.path.dirname(os.path.realpath(data["path"])) == os.path.realpath(defaults.upload_dir())
    assert "evil" not in os.path.basename(data["path"])


def test_upload_size_limit(client, settings):
    settings.DJVUE_UPLOAD_MAX_SIZE = 10
    response = upload(client, content=b"x" * 11)
    assert response.status_code == 400
    assert "too large" in response.json()["file"][0]
    assert upload(client, content=b"x" * 10).status_code == 201


def test_upload_size_limit_can_be_disabled(client, settings):
    settings.DJVUE_UPLOAD_MAX_SIZE = None
    assert upload(client, content=b"x" * (defaults.UPLOAD_MAX_SIZE + 1)).status_code == 201


def test_default_size_limit_is_enforced(client):
    response = upload(client, content=b"x" * (defaults.UPLOAD_MAX_SIZE + 1))
    assert response.status_code == 400


@pytest.mark.parametrize("name", ["x.html", "x.HTM", "x.svg", "x.php", "x.js", ".htaccess", "x.exe"])
def test_dangerous_extensions_are_rejected(client, name):
    response = upload(client, name=name, content_type="application/octet-stream")
    assert response.status_code == 400
    assert response.json()["file"] == ["This file type is not allowed."]


@pytest.mark.parametrize("content_type", ["text/html", "image/svg+xml", "text/html; charset=utf-8"])
def test_dangerous_content_types_are_rejected(client, content_type):
    assert upload(client, name="x.txt", content_type=content_type).status_code == 400


def test_allowed_extensions_setting(client, settings):
    settings.DJVUE_UPLOAD_ALLOWED_EXTENSIONS = ["pdf", ".PNG"]
    assert upload(client, name="x.txt").status_code == 400
    assert upload(client, name="x.pdf", content_type="application/pdf").status_code == 201
    assert upload(client, name="x.png", content_type="image/png").status_code == 201


def test_denied_extensions_setting_overrides_default(client, settings):
    settings.DJVUE_UPLOAD_DENIED_EXTENSIONS = ["txt"]
    assert upload(client, name="x.txt").status_code == 400
    assert upload(client, name="x.svg", content_type="application/octet-stream").status_code == 201


def test_subclassed_upload_view_keeps_its_own_validators(client):
    url = reverse("example:pdf_upload")
    assert upload(client, name="x.txt", url=url).status_code == 400
    assert upload(client, name="x.pdf", content_type="application/pdf", url=url).status_code == 201
    # base limits still apply to subclasses
    assert upload(client, name="x.html", url=url).status_code == 400


@pytest.mark.django_db
def test_csrf_enforced_for_session_authenticated_uploads():
    user = get_user_model().objects.create_user("alice", password="pw-123456")
    client = Client(enforce_csrf_checks=True)
    client.force_login(user)
    response = upload(client)
    assert response.status_code == 403
    assert "CSRF" in response.json()["detail"]

    token = "a" * 32  # an unmasked secret is accepted by Django 3.2-6.1
    client.cookies["csrftoken"] = token
    response = client.post(
        UPLOAD_URL,
        {"file": SimpleUploadedFile("a.txt", b"a", content_type="text/plain")},
        HTTP_X_CSRFTOKEN=token,
        HTTP_ACCEPT=JSON,
    )
    assert response.status_code == 201
