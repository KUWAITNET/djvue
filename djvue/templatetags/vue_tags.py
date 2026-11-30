import json

from django import template
from django.utils.module_loading import import_string
from django.utils.safestring import mark_safe
from django.utils.translation import get_language

from rest_framework.renderers import HTMLFormRenderer

from djvue.defaults import VV_LOCALE_PATH

register = template.Library()

# Same escaping as Django's json_script: makes JSON safe to embed in <script>.
_JSON_SCRIPT_ESCAPES = {
    ord(">"): "\\u003E",
    ord("<"): "\\u003C",
    ord("&"): "\\u0026",
    ord(" "): "\\u2028",
    ord(" "): "\\u2029",
}


def _js_json(value):
    return mark_safe(json.dumps(value, ensure_ascii=False).translate(_JSON_SCRIPT_ESCAPES))


@register.simple_tag
def render_vue_field(field, style=None, template_pack="vue/default/"):
    # copy: the caller's dict (e.g. the parent fieldset style) must not change
    style = {} if style is None else dict(style)
    if template_pack:
        style["template_pack"] = template_pack
    renderer = style.get("renderer", HTMLFormRenderer())
    return renderer.render_field(field, style)


@register.simple_tag
def render_vue_form(serializer, template_pack=None):
    style = {"template_pack": template_pack or "vue/default"}
    renderer = HTMLFormRenderer()
    return renderer.render(serializer.data, None, {"style": style})


@register.inclusion_tag("vue/starter.html")
def vue_starter():
    vv_locale = import_string(VV_LOCALE_PATH)
    lang = get_language()
    ret = {
        "vv_language": lang,
    }
    try:
        ret["vv_locale"] = vv_locale[lang]
    except KeyError:
        pass
    else:
        ret["vv_locale_json"] = _js_json(ret["vv_locale"])
    return ret
