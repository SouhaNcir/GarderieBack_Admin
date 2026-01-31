from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from datetime import datetime, timedelta
from .models import ChildAttendance, StaffAttendance
from .serializers import ChildAttendanceSerializer, StaffAttendanceSerializer


class ChildAttendanceViewSet(viewsets.ModelViewSet):
    queryset = ChildAttendance.objects.all()
    serializer_class = ChildAttendanceSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['child', 'date', 'status']
    ordering_fields = ['date', 'child']
    ordering = ['-date']
    
    @action(detail=False, methods=['get'])
    def calendar(self, request):
        """Get attendance data for calendar view"""
        month = request.query_params.get('month')
        year = request.query_params.get('year')
        child_id = request.query_params.get('child_id')
        
        if not month or not year:
            return Response(
                {'error': 'month and year parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            month = int(month)
            year = int(year)
        except ValueError:
            return Response(
                {'error': 'month and year must be integers'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get first and last day of month
        first_day = datetime(year, month, 1).date()
        if month == 12:
            last_day = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            last_day = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        query = Q(date__gte=first_day) & Q(date__lte=last_day)
        if child_id:
            query &= Q(child_id=child_id)
        
        attendances = ChildAttendance.objects.filter(query)
        serializer = self.get_serializer(attendances, many=True)
        
        return Response({
            'month': month,
            'year': year,
            'attendances': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def by_date(self, request):
        """Get attendance for a specific date"""
        date = request.query_params.get('date')
        
        if not date:
            return Response(
                {'error': 'date parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            date = datetime.strptime(date, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'date must be in YYYY-MM-DD format'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        attendances = ChildAttendance.objects.filter(date=date)
        serializer = self.get_serializer(attendances, many=True)
        
        return Response({
            'date': date,
            'attendances': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get attendance statistics"""
        child_id = request.query_params.get('child_id')
        month = request.query_params.get('month')
        year = request.query_params.get('year')
        
        query = ChildAttendance.objects.all()
        
        if child_id:
            query = query.filter(child_id=child_id)
        if month and year:
            try:
                month = int(month)
                year = int(year)
                query = query.filter(date__month=month, date__year=year)
            except ValueError:
                pass
        
        stats = {
            'present': query.filter(status='present').count(),
            'absent': query.filter(status='absent').count(),
            'late': query.filter(status='late').count(),
            'early_departure': query.filter(status='early_departure').count(),
            'total': query.count(),
        }
        
        return Response(stats)


class StaffAttendanceViewSet(viewsets.ModelViewSet):
    queryset = StaffAttendance.objects.all()
    serializer_class = StaffAttendanceSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['staff', 'date', 'status']
    ordering_fields = ['date', 'staff']
    ordering = ['-date']
    
    @action(detail=False, methods=['get'])
    def calendar(self, request):
        """Get attendance data for calendar view"""
        month = request.query_params.get('month')
        year = request.query_params.get('year')
        staff_id = request.query_params.get('staff_id')
        
        if not month or not year:
            return Response(
                {'error': 'month and year parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            month = int(month)
            year = int(year)
        except ValueError:
            return Response(
                {'error': 'month and year must be integers'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get first and last day of month
        first_day = datetime(year, month, 1).date()
        if month == 12:
            last_day = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            last_day = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        query = Q(date__gte=first_day) & Q(date__lte=last_day)
        if staff_id:
            query &= Q(staff_id=staff_id)
        
        attendances = StaffAttendance.objects.filter(query)
        serializer = self.get_serializer(attendances, many=True)
        
        return Response({
            'month': month,
            'year': year,
            'attendances': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def by_date(self, request):
        """Get attendance for a specific date"""
        date = request.query_params.get('date')
        
        if not date:
            return Response(
                {'error': 'date parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            date = datetime.strptime(date, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'date must be in YYYY-MM-DD format'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        attendances = StaffAttendance.objects.filter(date=date)
        serializer = self.get_serializer(attendances, many=True)
        
        return Response({
            'date': date,
            'attendances': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get attendance statistics"""
        staff_id = request.query_params.get('staff_id')
        month = request.query_params.get('month')
        year = request.query_params.get('year')
        
        query = StaffAttendance.objects.all()
        
        if staff_id:
            query = query.filter(staff_id=staff_id)
        if month and year:
            try:
                month = int(month)
                year = int(year)
                query = query.filter(date__month=month, date__year=year)
            except ValueError:
                pass
        
        stats = {
            'present': query.filter(status='present').count(),
            'absent': query.filter(status='absent').count(),
            'late': query.filter(status='late').count(),
            'early_departure': query.filter(status='early_departure').count(),
            'total': query.count(),
        }
        
        return Response(stats)
