from django.contrib import admin
from .models import Item
from django.contrib.admin import SimpleListFilter
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
import json

class UsernameFilter(SimpleListFilter):
    title = 'username'
    parameter_name = 'username'
    def lookups(self, request, modelAdmin):
        return []
    def queryset(self, request, queryset):
        value = self.value()
        if value:
            return queryset.filter(itemUser__username__icontains=value)
        return queryset

class NameFilter(SimpleListFilter):
    title = 'name'
    parameter_name = 'name'
    def lookups(self, request, modelAdmin):
        return []
    def queryset(self, request, queryset):
        value = self.value()
        if value:
            return queryset.filter(itemName__icontains=value)
        return queryset

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'itemName', 'itemUser', 'itemDescription')
    list_filter = (UsernameFilter, NameFilter, 'itemUser')
    search_fields = ('itemName', 'itemUser__username')
    change_list_template = 'admin/testzadanie/item/change_list.html'
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(itemUser=request.user)
    def save_model(self, request, obj, form, change):
        channelLayer = get_channel_layer()
        oldUser = None
        if change:
            oldObj = Item.objects.get(pk=obj.pk)
            oldUser = oldObj.itemUser
        super().save_model(request, obj, form, change)
        async_to_sync(channelLayer.group_send)(
            f'user_{obj.itemUser.id}',
            {
                'type': 'send_notification',
                'message': f'Ваша запись "{obj.itemName}" была изменена.'
            }
        )
        if change and oldUser and oldUser != obj.itemUser:
            async_to_sync(channelLayer.group_send)(
                f'user_{oldUser.id}',
                {
                    'type': 'send_notification',
                    'message': f'Вы больше не владелец записи "{obj.itemName}".'
                }
            )
            async_to_sync(channelLayer.group_send)(
                f'user_{obj.itemUser.id}',
                {
                    'type': 'send_notification',
                    'message': f'Теперь вы владелец записи "{obj.itemName}".'
                }
            )
    class Media:
        js = ('admin/js/item_notifications.js',)
    def changelist_view(self, request, extraContext=None):
        extraContext = extraContext or {}
        extraContext['USER_ID'] = request.user.id
        return super().changelist_view(request, extra_context=extraContext)
