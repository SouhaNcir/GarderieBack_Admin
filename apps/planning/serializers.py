from rest_framework import serializers
from .models import Assignment
from apps.rooms.models import Room


class AssignmentSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source="staff.get_full_name", read_only=True)
    room_name = serializers.CharField(write_only=True, required=False)
    room = serializers.PrimaryKeyRelatedField(queryset=Room.objects.all(), write_only=True, required=False)
    room_display = serializers.SerializerMethodField(read_only=True, source="room")

    class Meta:
        model = Assignment
        fields = [
            "id",
            "staff",
            "staff_name",
            "room",
            "room_name",
            "room_display",
            "day",
            "start",
            "end",
            "role",
            "group",
            "activities",
            "created_at",
            "updated_at",
        ]

    def get_room_display(self, obj):
        """Return room name for display"""
        return obj.room.name if obj.room else None

    def to_representation(self, instance):
        """Customize output - return room as name string"""
        data = super().to_representation(instance)
        data['room'] = data.pop('room_display', None)
        return data

    def create(self, validated_data):
        """Handle room creation - accept room name and convert to Room object"""
        room_name = validated_data.pop('room_name', None)
        
        if room_name:
            # Find room by name
            try:
                room = Room.objects.get(name=room_name)
                validated_data['room'] = room
            except Room.DoesNotExist:
                raise serializers.ValidationError({"room": f"Salle '{room_name}' n'existe pas."})
        
        return super().create(validated_data)

    def update(self, instance, validated_data):
        """Handle room update - accept room name and convert to Room object"""
        room_name = validated_data.pop('room_name', None)
        
        if room_name:
            try:
                room = Room.objects.get(name=room_name)
                validated_data['room'] = room
            except Room.DoesNotExist:
                raise serializers.ValidationError({"room": f"Salle '{room_name}' n'existe pas."})
        
        return super().update(instance, validated_data)
