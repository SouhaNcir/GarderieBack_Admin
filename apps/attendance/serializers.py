from rest_framework import serializers
from .models import ChildAttendance, StaffAttendance


class ChildAttendanceSerializer(serializers.ModelSerializer):
    child_name = serializers.SerializerMethodField()
    
    class Meta:
        model = ChildAttendance
        fields = [
            'id',
            'child',
            'child_name',
            'date',
            'status',
            'arrival_time',
            'departure_time',
            'absence_reason',
            'notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_child_name(self, obj):
        return f"{obj.child.first_name} {obj.child.last_name}"


class StaffAttendanceSerializer(serializers.ModelSerializer):
    staff_name = serializers.SerializerMethodField()
    
    class Meta:
        model = StaffAttendance
        fields = [
            'id',
            'staff',
            'staff_name',
            'date',
            'status',
            'arrival_time',
            'departure_time',
            'absence_reason',
            'notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_staff_name(self, obj):
        return f"{obj.staff.first_name} {obj.staff.last_name}"
