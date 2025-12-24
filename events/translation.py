from modeltranslation.translator import translator, TranslationOptions
from .models import Event, Theme


class EventTranslationOptions(TranslationOptions):
    fields = ('name', 'description', 'venue', 'venue_address', 'dress_code')


class ThemeTranslationOptions(TranslationOptions):
    fields = ('display_name', 'description')


translator.register(Event, EventTranslationOptions)
translator.register(Theme, ThemeTranslationOptions)
