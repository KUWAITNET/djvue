#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import re
import sys

from setuptools import setup


def get_version(*file_paths):
    """Retrieves the version from djvue/__init__.py"""
    filename = os.path.join(os.path.dirname(__file__), *file_paths)
    with open(filename, encoding="utf-8") as fh:
        version_file = fh.read()
    version_match = re.search(r"^__version__ = ['\"]([^'\"]*)['\"]",
                              version_file, re.M)
    if version_match:
        return version_match.group(1)
    raise RuntimeError('Unable to find version string.')


version = get_version("djvue", "__init__.py")


if sys.argv[-1] == 'publish':
    try:
        import wheel
        print("Wheel version: ", wheel.__version__)
    except ImportError:
        print('Wheel library missing. Please run "pip install wheel"')
        sys.exit()
    os.system('python setup.py sdist upload')
    os.system('python setup.py bdist_wheel upload')
    sys.exit()

if sys.argv[-1] == 'tag':
    print("Tagging the version on git:")
    os.system("git tag -a %s -m 'version %s'" % (version, version))
    os.system("git push --tags")
    sys.exit()

with open('README.rst', encoding='utf-8') as fh:
    readme = fh.read()
with open('HISTORY.rst', encoding='utf-8') as fh:
    history = fh.read().replace('.. :changelog:', '')

setup(
    name='djvue',
    version=version,
    description=""" Mix Vue.js with DRF form renderer in Django templates""",
    long_description=readme + '\n\n' + history,
    long_description_content_type='text/x-rst',
    author='Dacian Popute',
    author_email='dacian@kuwaitnet.com',
    url='https://github.com/KuwaitNET/djvue',
    packages=[
        'djvue',
    ],
    include_package_data=True,
    python_requires='>=3.9',
    # Lower bounds only: pip picks the DRF release that matches the installed
    # Django (3.11.1+ on Django 3.2, 3.18+ on Django 6.1).
    install_requires=[
        'Django>=3.2',
        'djangorestframework>=3.11.1',
    ],
    license="MIT",
    zip_safe=False,
    keywords='djvue',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Environment :: Web Environment',
        'Framework :: Django',
        'Framework :: Django :: 3.2',
        'Framework :: Django :: 4.0',
        'Framework :: Django :: 4.1',
        'Framework :: Django :: 4.2',
        'Framework :: Django :: 5.0',
        'Framework :: Django :: 5.1',
        'Framework :: Django :: 5.2',
        'Framework :: Django :: 6.0',
        'Framework :: Django :: 6.1',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Natural Language :: English',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3 :: Only',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3.14',
    ],
)
