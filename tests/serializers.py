"""A serializer that uses every field type the djvue template pack renders."""
from rest_framework import serializers

from djvue.fields import FileField, ListFileField

CHOICES = (("a", "Alpha"), ("b", "Beta"))


class NestedSerializer(serializers.Serializer):
    job = serializers.ChoiceField(choices=CHOICES)
    position = serializers.CharField(required=False)


class AllFieldsSerializer(serializers.Serializer):
    char = serializers.CharField(label="Char label", help_text="Char help", max_length=10)
    email = serializers.EmailField()
    url = serializers.URLField()
    password = serializers.CharField(style={"input_type": "password"})
    integer = serializers.IntegerField()
    decimal = serializers.DecimalField(max_digits=5, decimal_places=2)
    date = serializers.DateField()
    boolean = serializers.BooleanField()
    choice = serializers.ChoiceField(choices=CHOICES)
    radio = serializers.ChoiceField(choices=CHOICES, style={"base_template": "radio.html"})
    multiple_choice = serializers.MultipleChoiceField(choices=CHOICES)
    checkbox_multiple = serializers.MultipleChoiceField(
        choices=CHOICES, style={"base_template": "checkbox_multiple.html"}
    )
    textarea = serializers.CharField(style={"base_template": "textarea.html", "rows": 4})
    nested = NestedSerializer()
    nested_many = NestedSerializer(many=True)
    list_field = serializers.ListField(child=serializers.CharField())
    dict_field = serializers.DictField()
    file = FileField(required=True)
    custom_upload_file = FileField(style={"upload_url": "/custom-upload/"})
    multiple_file = ListFileField(required=True)
