from django.urls import path
from .views import LeadListCreateAPIView, PublicLeadCreateAPIView, AgentAnalyticsAPIView
from .views import LeadDetailAPIView
from .views import LeadReassignAPIView
from .views import DashboardStatsAPIView



urlpatterns = [
    path("leads/", LeadListCreateAPIView.as_view(), name='lead_list_create'),
    path("public/lead/", PublicLeadCreateAPIView.as_view(), name='public_lead_create'),
    path("leads/<int:pk>/", LeadDetailAPIView.as_view(), name='lead_detail'),
    path("leads/<int:pk>/reassign/", LeadReassignAPIView.as_view(), name='lead_reassign'),
    path("dashboard/", DashboardStatsAPIView.as_view(), name='dashboard_stats'),
    path("admin/agent-analytics/", AgentAnalyticsAPIView.as_view(), name='agent_analytics'),

]
