# -*- coding: utf-8 -*-
from pathlib import Path
from tempfile import NamedTemporaryFile

from rest_framework import serializers

from . import defaults
from .validators import UploadedFileValidator


class UploadFileField(serializers.FileField):
    """FileField that applies the DJVUE_UPLOAD_* size and type limits."""

    default_validators = [UploadedFileValidator()]


class FileUploadSerializer(serializers.Serializer):
    """
    Uploads a file to a temporary directory and
    returns the absolute path and original file name
    """

    file = UploadFileField(style={"base_template": "file.html"})

    def create(self, validated_data):
        uploaded_file = validated_data["file"]
        path = defaults.upload_dir()
        Path(path).mkdir(parents=True, exist_ok=True)
        # NamedTemporaryFile picks a random name (no user input in the stored
        # path) and creates the file with 0600 permissions.
        with NamedTemporaryFile(delete=False, dir=path) as temp_file:
            for chunk in uploaded_file.chunks():
                temp_file.write(chunk)
        return {"path": temp_file.name, "filename": uploaded_file.name}
