from channels.generic.websocket import AsyncWebsocketConsumer
import json

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope['user']
        if user.is_authenticated:
            self.groupName = f'user_{user.id}'
            await self.channel_layer.group_add(self.groupName, self.channel_name)
            await self.accept()
        else:
            await self.close()
    async def disconnect(self, closeCode):
        user = self.scope['user']
        if user.is_authenticated:
            await self.channel_layer.group_discard(self.groupName, self.channel_name)
    async def receive(self, textData):
        pass
    async def send_notification(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
        }))
from django.urls import re_path
websocketUrlPatterns = [
    re_path(r'ws/notifications/$', NotificationConsumer.as_asgi()),
]
