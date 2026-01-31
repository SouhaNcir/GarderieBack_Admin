from rest_framework import serializers
from .models import Event, EventReminder


class EventReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventReminder
        fields = [
            'id',
            'reminder_period',
            'reminder_time',
            'is_enabled',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class EventSerializer(serializers.ModelSerializer):
    reminder = EventReminderSerializer(read_only=True)
    poster_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Event
        fields = [
            'id',
            'title',
            'description',
            'event_date',
            'event_time',
            'location',
            'category',
            'frequency',
            'status',
            'participation_type',
            'price_per_child',
            'max_participants',
            'target_audience',
            'send_email_notification',
            'send_sms_notification',
            'additional_notes',
            'poster',
            'poster_url',
            'reminder',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'poster_url']
    
    def get_poster_url(self, obj):
        if obj.poster:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.poster.url)
        return None
