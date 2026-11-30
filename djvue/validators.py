import os

from django.template.defaultfilters import filesizeformat
from django.utils.translation import gettext as _

from rest_framework.exceptions import ValidationError

from . import defaults


class RequiredFileValidator:
    requires_context = True

    def __call__(self, value, serializer_field):
        if serializer_field.required and isinstance(value, dict) and not all(list(value.values())):
            raise ValidationError(_("This field is required."))

        if serializer_field.required and isinstance(value, list) and len(value) == 0:
            raise ValidationError(_("This field is required."))


def _normalize_extensions(extensions):
    return {ext.lower().lstrip(".") for ext in extensions or ()}


class UploadedFileValidator:
    """
    Validates a file posted to the upload view: size limit, denied
    extensions / content types and, optionally, an allow-list of extensions.
    Limits come from the DJVUE_UPLOAD_* settings (see djvue.defaults).
    """

    def __call__(self, uploaded_file):
        max_size = defaults.upload_max_size()
        size = getattr(uploaded_file, "size", None)
        if max_size is not None and size is not None and size > max_size:
            raise ValidationError(
                _("File too large. The maximum size is %(max)s.") % {"max": filesizeformat(max_size)}
            )

        name = (getattr(uploaded_file, "name", "") or "").lower()
        ext = name.rsplit(".", 1)[-1] if "." in name else ""  # ".htaccess" -> "htaccess"
        content_type = (getattr(uploaded_file, "content_type", "") or "").split(";")[0].strip().lower()

        allowed = defaults.upload_allowed_extensions()
        if allowed is not None and ext not in _normalize_extensions(allowed):
            raise ValidationError(_("This file type is not allowed."))

        denied_types = {t.lower() for t in defaults.upload_denied_content_types() or ()}
        if ext in _normalize_extensions(defaults.upload_denied_extensions()) or content_type in denied_types:
            raise ValidationError(_("This file type is not allowed."))


def validate_uploaded_path(path):
    """
    Reject a client supplied "path" that points outside DJVUE_FILE_PATH_ROOT
    (MEDIA_ROOT by default). The upload view returns absolute paths in the
    upload directory; without this check a client could send any server path
    (e.g. /etc/passwd or ../../settings.py) and have the consuming serializer
    open it. Relative paths (storage keys) are resolved against the root too.
    """
    if not isinstance(path, str) or "\x00" in path:
        raise ValidationError(_("Invalid file path."))
    root = os.path.realpath(defaults.file_path_root() or os.curdir)
    resolved = os.path.realpath(os.path.join(root, path))
    if os.path.commonpath([root, resolved]) != root:
        raise ValidationError(_("Invalid file path."))
