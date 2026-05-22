import arabic_reshaper
from bidi.algorithm import get_display


def _(text):
    if text is None:
        return ''
    return get_display(arabic_reshaper.reshape(str(text)))
