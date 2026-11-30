import os

import pytest
from rest_framework import serializers

from djvue import defaults
from djvue.fields import FileField, ListFileField


class DocSerializer(serializers.Serializer):
    file = FileField(required=True)
    files = ListFileField(required=False)


def make_upload(media_root, name="tmpabc123"):
    path = os.path.join(defaults.upload_dir(), name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(b"data")
    return path


def test_accepts_path_returned_by_upload_view(media_root):
    path = make_upload(media_root)
    s = DocSerializer(data={"file": {"path": path, "filename": "a.pdf"}, "files": [{"path": path, "filename": "b.pdf"}]})
    assert s.is_valid(), s.errors
    assert s.validated_data["file"] == {"path": path, "filename": "a.pdf"}


def test_accepts_dict_without_path():
    """Projects with their own upload view send e.g. {"filename", "temp_file_obj_id"}."""
    s = DocSerializer(data={"file": {"filename": "a.pdf", "temp_file_obj_id": 5}})
    assert s.is_valid(), s.errors


def test_accepts_relative_storage_key(media_root):
    s = DocSerializer(data={"file": {"path": "tmp_uploaded_files/a.pdf", "filename": "a.pdf"}})
    assert s.is_valid(), s.errors


@pytest.mark.parametrize(
    "path",
    [
        "/etc/passwd",
        "../../etc/passwd",
        "tmp/uploaded_files/../../../settings.py",
        "/tmp/../etc/shadow",
        "tmp/uploaded_files/a\x00.pdf",
    ],
)
def test_rejects_paths_outside_media_root(path):
    s = DocSerializer(data={"file": {"path": path, "filename": "a.pdf"}, "files": []})
    assert not s.is_valid()
    assert s.errors["file"] == ["Invalid file path."]


def test_rejects_symlink_escaping_media_root(media_root, tmp_path):
    os.makedirs(media_root, exist_ok=True)
    outside = tmp_path / "secret.txt"
    outside.write_text("secret")
    link = os.path.join(media_root, "link.txt")
    os.symlink(str(outside), link)
    s = DocSerializer(data={"file": {"path": link, "filename": "a.pdf"}})
    assert not s.is_valid()


def test_list_file_field_rejects_any_bad_item(media_root):
    good = make_upload(media_root)
    s = DocSerializer(
        data={
            "file": {"path": good, "filename": "a.pdf"},
            "files": [{"path": good, "filename": "a"}, {"path": "/etc/passwd", "filename": "b"}],
        }
    )
    assert not s.is_valid()
    assert "files" in s.errors


def test_filename_is_reduced_to_base_name(media_root):
    path = make_upload(media_root)
    s = DocSerializer(data={"file": {"path": path, "filename": "../../x/..\\evil.pdf"}})
    assert s.is_valid(), s.errors
    assert s.validated_data["file"]["filename"] == "evil.pdf"


def test_file_path_root_setting(settings, tmp_path):
    root = tmp_path / "uploads"
    root.mkdir()
    settings.DJVUE_FILE_PATH_ROOT = str(root)
    assert DocSerializer(data={"file": {"path": str(root / "x"), "filename": "x"}}).is_valid()
    assert not DocSerializer(data={"file": {"path": settings.MEDIA_ROOT + "/x", "filename": "x"}}).is_valid()


def test_required_validators():
    s = DocSerializer(data={"file": {"path": "", "filename": ""}})
    assert not s.is_valid()
    assert s.errors["file"] == ["This field is required."]

    class Many(serializers.Serializer):
        files = ListFileField(required=True)

    s = Many(data={"files": []})
    assert not s.is_valid()
    assert s.errors["files"] == ["This field is required."]


class FakeFile:
    def __init__(self, name, url=None):
        self.name = name
        if url:
            self.url = url


def test_to_representation(settings, rf):
    field = FileField()
    field.bind("file", serializers.Serializer(context={"request": rf.get("/")}))
    assert field.to_representation(None) is None
    assert field.to_representation(FakeFile("a.pdf", "/media/a.pdf")) == "http://testserver/media/a.pdf"
    assert field.to_representation(FakeFile("a.pdf")) is None
    field.use_url = False
    assert field.to_representation(FakeFile("a.pdf", "/media/a.pdf")) == "a.pdf"
