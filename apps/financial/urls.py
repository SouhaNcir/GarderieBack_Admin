from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ExpenseViewSet, IncomeViewSet, FinancialSummaryViewSet, ProfitViewSet

router = DefaultRouter()
router.register(r'expenses', ExpenseViewSet, basename='expense')
router.register(r'income', IncomeViewSet, basename='income')
router.register(r'summary', FinancialSummaryViewSet, basename='financial-summary')
router.register(r'profits', ProfitViewSet, basename='profit')

urlpatterns = [
    path('', include(router.urls)),
]
