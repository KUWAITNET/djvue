import os

from django.conf import settings


def _get(key, default):
    return getattr(settings, key, default)


VV_LOCALE_PATH = _get("DJVUE_VV_LOCALE_PATH", "djvue.vv_locale.vv_locale")

# Upload limits used by djvue.serializers.FileUploadSerializer. Every value can
# be overridden with the matching DJVUE_* setting; they are read at request
# time so override_settings() works in tests.
UPLOAD_MAX_SIZE = 25 * 1024 * 1024  # bytes; DJVUE_UPLOAD_MAX_SIZE = None disables

# Types that enable stored XSS or code execution when served back.
UPLOAD_DENIED_EXTENSIONS = (
    "svg", "svgz", "html", "htm", "xhtml", "shtml", "xml", "js", "mjs", "swf",
    "php", "phtml", "phar", "py", "pyc", "pl", "cgi", "rb", "sh", "bash",
    "exe", "bat", "cmd", "com", "msi", "jar", "dll", "so", "htaccess",
)
UPLOAD_DENIED_CONTENT_TYPES = (
    "image/svg+xml", "text/html", "application/xhtml+xml", "application/xml",
    "text/xml", "text/javascript", "application/javascript",
    "application/x-shockwave-flash",
)

UPLOAD_DIR = "tmp/uploaded_files"  # relative to MEDIA_ROOT


def upload_max_size():
    return _get("DJVUE_UPLOAD_MAX_SIZE", UPLOAD_MAX_SIZE)


def upload_allowed_extensions():
    """None (the default) means any extension that is not denied."""
    return _get("DJVUE_UPLOAD_ALLOWED_EXTENSIONS", None)


def upload_denied_extensions():
    return _get("DJVUE_UPLOAD_DENIED_EXTENSIONS", UPLOAD_DENIED_EXTENSIONS)


def upload_denied_content_types():
    return _get("DJVUE_UPLOAD_DENIED_CONTENT_TYPES", UPLOAD_DENIED_CONTENT_TYPES)


def upload_dir():
    return os.path.join(settings.MEDIA_ROOT, _get("DJVUE_UPLOAD_DIR", UPLOAD_DIR))


def file_path_root():
    """Directory that FileField / ListFileField "path" values must stay inside."""
    return _get("DJVUE_FILE_PATH_ROOT", settings.MEDIA_ROOT)
