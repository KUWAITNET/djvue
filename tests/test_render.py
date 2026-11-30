import re

import pytest
from django.template import Context, Template
from django.urls import reverse
from rest_framework import serializers

from djvue.fields import FileField

from .serializers import AllFieldsSerializer


def render(source, **context):
    return Template("{% load vue_tags %}" + source).render(Context(context))


@pytest.fixture
def form_html():
    return render("{% render_vue_form serializer %}", serializer=AllFieldsSerializer())


def test_render_vue_form_renders_every_field_type(form_html):
    expected = {
        "char": 'type="text"',
        "email": 'type="email"',
        "url": 'type="url"',
        "password": 'type="password"',
        "integer": 'type="number"',
        "decimal": 'type="text"',  # DRF renders decimals as text inputs
        "date": 'type="date"',
    }
    for name, input_type in expected.items():
        assert re.search(r'<input name="%s"\s+%s' % (name, input_type), form_html), name
    assert 'type="checkbox"' in form_html and 'v-model="form.boolean"' in form_html
    assert re.search(r'<select class="form-control"\s+name="choice"', form_html)
    assert 'type="radio"' in form_html and 'v-model="form.radio"' in form_html
    assert re.search(r'<select multiple\s+class="form-control"\s+name="multiple_choice"', form_html)
    assert 'name="checkbox_multiple"' in form_html
    assert re.search(r'<textarea name="textarea"[^>]*rows="4"', form_html, re.S)
    # nested serializer -> fieldset with a validation-observer per fieldset
    assert '<validation-observer ref="nested">' in form_html
    assert 'v-model="form.nested.job"' in form_html
    assert "Lists are not currently supported in HTML input." in form_html
    assert "Dictionaries are not currently supported in HTML input." in form_html


def test_file_fields_render_upload_inputs(form_html):
    assert re.search(r'name="file"\s+type="file"\s', form_html)
    assert "@change=\"uploadFile($event, '')\"" in form_html
    assert "@change=\"uploadFile($event, '/custom\\u002Dupload/')\"" in form_html
    assert re.search(r'name="multiple_file"\s+type="file" multiple', form_html)
    assert "@change=\"uploadFile($event, '', true)\"" in form_html
    assert 'v-for="file in files.multiple_file"' in form_html


def test_render_vue_field_single_field():
    serializer = AllFieldsSerializer()
    html = render("{% render_vue_field serializer.char %}", serializer=serializer)
    assert 'name="char"' in html
    assert "Char label" in html and "Char help" in html
    assert 'name="email"' not in html


def test_render_vue_field_does_not_mutate_caller_style():
    style = {"foo": "bar"}
    render("{% render_vue_field serializer.char style=style %}", serializer=AllFieldsSerializer(), style=style)
    assert style == {"foo": "bar"}


def test_vue_starter(client):
    html = render("{% vue_starter %}")
    assert "let uploadURL = '/hcfljiqzeb/'" in html
    assert "vue/js/vue.js" in html and "vue/js/script.js" in html
    # locale dict is emitted as JSON, not a Python repr
    assert 'VeeValidate.localize({"en": {"messages":' in html
    assert "VeeValidate.localize('en\\u002Dus')" in html


def test_vue_starter_without_locale(settings):
    settings.LANGUAGE_CODE = "fr"
    from django.utils import translation

    with translation.override("fr"):
        html = render("{% vue_starter %}")
    assert "VeeValidate.localize({" not in html
    assert "VeeValidate.localize('fr')" in html


EVIL_LOCALE = {"en-us": {"en": {"messages": {"required": "</script><script>alert(1)</script>"}}}}


def test_vue_starter_escapes_locale_json(monkeypatch):
    monkeypatch.setattr("djvue.templatetags.vue_tags.VV_LOCALE_PATH", "tests.test_render.EVIL_LOCALE")
    html = render("{% vue_starter %}")
    assert "</script><script>alert(1)" not in html
    assert "\\u003C/script\\u003E" in html


class EvilSerializer(serializers.Serializer):
    name = serializers.CharField(label="{( constructor.constructor('alert(1)')() )}")
    choice = serializers.ChoiceField(choices=(("x", "<b>{( 1 )}</b>"),))
    radio = serializers.ChoiceField(choices=(("x", "{( 1 )}"),), style={"base_template": "radio.html"})
    upload = FileField(style={"upload_url": "');alert(1);('"})


def test_server_text_is_html_escaped_and_not_compiled_by_vue():
    html = render("{% render_vue_form serializer %}", serializer=EvilSerializer())
    # labels / choice text are wrapped in v-pre so Vue never evaluates {( ... )}
    assert "<span v-pre>{( constructor.constructor(&#x27;alert(1)&#x27;)() )}</span>" in html
    assert re.search(r"<option v-pre value=\"x\"[^>]*>&lt;b&gt;\{\( 1 \)\}&lt;/b&gt;</option>", html, re.S)
    assert "<span v-pre>{( 1 )}</span>" in html
    # upload_url cannot break out of the JS string in @change
    assert "');alert(1);('" not in html
    assert "\\u0027)\\u003Balert(1)\\u003B(\\u0027" in html


@pytest.mark.django_db
@pytest.mark.parametrize("url_name", ["example:login", "example:profile"])
def test_example_pages_render(client, url_name):
    response = client.get(reverse(url_name))
    assert response.status_code == 200
    content = response.content.decode()
    assert "djVueMixin" in content and "{% " not in content
    if url_name == "example:profile":
        assert 'name="multiple_file"' in content and 'name="file"' in content


def test_textarea_does_not_render_bound_value_into_vue_template():
    class Notes(serializers.Serializer):
        notes = serializers.CharField(style={"base_template": "textarea.html"})

    s = Notes(data={"notes": "{( constructor.constructor('alert(1)')() )}"})
    s.is_valid()
    html = render("{% render_vue_form serializer %}", serializer=s)
    assert "constructor" not in html
    assert re.search(r'<textarea name="notes"', html)
