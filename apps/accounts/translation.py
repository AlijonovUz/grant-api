from modeltranslation.translator import register, TranslationOptions

from .models import Education


@register(Education)
class EducationTranslationOptions(TranslationOptions):
    fields = ("name",)
