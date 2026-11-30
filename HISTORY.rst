.. :changelog:

=======
History
=======

******************
0.3.0 (2026-11-30)
******************

Compatibility

* Supports Python 3.9 - 3.14 and Django 3.2 - 6.1 (every feature release),
  tested with a tox matrix. Dropped Python 2 and Django 2.2.
* Declares its dependencies: ``Django>=3.2``, ``djangorestframework>=3.11.1``.
* Example project: ``url()`` replaced with ``path()``, ``USE_L10N`` removed,
  ``DEFAULT_AUTO_FIELD`` set; ``multiple_pdf`` is now saved.
* ``setup.py`` no longer falls back to ``distutils``.

Security

* Upload view: size limit (25 MB), denied dangerous extensions and content
  types, optional allow-list, all configurable via ``DJVUE_UPLOAD_*``
  settings. A POST without a file returns 400 instead of 500. Uploads are
  streamed to disk.
* ``FileField`` / ``ListFileField`` reject a submitted ``path`` outside
  ``MEDIA_ROOT`` (``DJVUE_FILE_PATH_ROOT``) and reduce ``filename`` to its
  base name.
* Templates: VeeValidate locale emitted as script-safe JSON; ``escapejs`` for
  values inside JavaScript; server-rendered text wrapped in ``v-pre`` so Vue
  does not evaluate ``{( ... )}`` in labels, choices or help text; no bound
  value inside ``<textarea v-model>``.

Other

* ``render_vue_field`` no longer mutates the style dict it receives.
* Added a pytest-django test suite.

******************
0.2.1 (2020-11-07)
******************

* File upload now supports `multiple` via `ListFileField`
* Ability to define different upload URL for each file input
* Small bugs.

******************
0.1.1 (2020-08-01)
******************

* Reactive files object
* Add docs for render_vue_field
* Small bugs.

******************
0.1.0 (2020-07-21)
******************

* First release on PyPI.
