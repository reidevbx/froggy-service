from django.contrib import admin
from django.forms import TextInput, ModelForm
from .models import MarqueeMessage


class MarqueeMessageForm(ModelForm):
    class Meta:
        widgets = {
            'message': TextInput(),
        }


class MarqueeMessageAdmin(admin.ModelAdmin):
    # 原本用 suit 的 SortableModelAdmin 提供拖曳排序，拆除 suit 後改用原生 admin。
    # order 仍可在列表頁透過 list_editable 直接編輯數字排序。
    form = MarqueeMessageForm
    list_editable = ('display', 'order')
    list_display = ('message', 'display', 'order')
    ordering = ('order',)


admin.site.register(MarqueeMessage, MarqueeMessageAdmin)
