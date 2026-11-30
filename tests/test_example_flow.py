"""End-to-end: upload files, then submit the example profile form with them."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from example.models import Profile


def upload(client, url, name, content_type):
    response = client.post(
        url, {"file": SimpleUploadedFile(name, b"%PDF-1.4 " + name.encode(), content_type)}, HTTP_ACCEPT="application/json"
    )
    assert response.status_code == 201, response.content
    return response.json()


@pytest.mark.django_db
def test_profile_submit_with_single_and_multiple_files(client):
    generic = reverse("djvue:file_upload")
    pdf = reverse("example:pdf_upload")
    payload = {
        "username": "alice",
        "email": "alice@example.com",
        "password1": "secret",
        "password2": "secret",
        "file": upload(client, pdf, "cv.pdf", "application/pdf"),
        "multiple_file": [upload(client, generic, "a.txt", "text/plain"), upload(client, generic, "b.txt", "text/plain")],
        "multiple_pdf": [upload(client, pdf, "c.pdf", "application/pdf")],
        "working_place": {"job": "cc", "position": "dev"},
    }
    response = client.post(reverse("example:profile"), payload, content_type="application/json", HTTP_ACCEPT="application/json")
    assert response.status_code == 201, response.content
    profile = Profile.objects.get()
    assert profile.file.name.startswith("profiles/cv")
    assert sorted(a.file.name.split("/")[-1][:1] for a in profile.profileattachment_set.all()) == ["a", "b", "c"]


@pytest.mark.django_db
def test_profile_submit_rejects_foreign_server_path(client):
    payload = {
        "username": "mallory",
        "email": "m@example.com",
        "password1": "x",
        "password2": "x",
        "file": {"path": "/etc/passwd", "filename": "passwd.pdf"},
        "multiple_file": [{"path": "/etc/hostname", "filename": "h.txt"}],
        "working_place": {"job": "cc"},
    }
    response = client.post(reverse("example:profile"), payload, content_type="application/json", HTTP_ACCEPT="application/json")
    assert response.status_code == 400
    body = response.json()
    assert body["file"] == ["Invalid file path."]
    assert "multiple_file" in body
    assert not Profile.objects.exists()


@pytest.mark.django_db
def test_options_metadata_for_vue_mixin(client):
    """script.js calls OPTIONS on actionURL and reads actions.POST."""
    response = client.options(reverse("example:profile"), HTTP_ACCEPT="application/json")
    assert response.status_code == 200
    assert "multiple_file" in response.json()["actions"]["POST"]
