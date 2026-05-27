"""Django 相容性 shim。

部分無維護的第三方套件（例如 django-fsm-admin 1.2.4）仍使用 Django 4.0
已移除的別名 `ugettext` / `ugettext_lazy` / `force_text` / `smart_text`。
這些別名只是改名，行為與新名稱完全一致。

在任何 app 載入前注入這些別名，使該類套件無需修改即可在 Django 4.2 執行。
本專案自身的程式碼已全面改用新名稱，此 shim 僅為相容第三方套件。
"""
from django.utils import translation, encoding


def apply():
    # translation：u-prefix 版本於 Django 4.0 移除
    if not hasattr(translation, 'ugettext'):
        translation.ugettext = translation.gettext
    if not hasattr(translation, 'ugettext_lazy'):
        translation.ugettext_lazy = translation.gettext_lazy
    if not hasattr(translation, 'ugettext_noop'):
        translation.ugettext_noop = translation.gettext_noop
    if not hasattr(translation, 'ungettext'):
        translation.ungettext = translation.ngettext
    if not hasattr(translation, 'ungettext_lazy'):
        translation.ungettext_lazy = translation.ngettext_lazy

    # encoding：force_text / smart_text 於 Django 4.0 移除
    if not hasattr(encoding, 'force_text'):
        encoding.force_text = encoding.force_str
    if not hasattr(encoding, 'smart_text'):
        encoding.smart_text = encoding.smart_str
