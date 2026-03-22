from django.db import transaction
from django.db.models import Count, Q, F, Value, FloatField, Case, When, ExpressionWrapper
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

from rest_framework.generics import ListCreateAPIView, RetrieveUpdateAPIView, CreateAPIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView

from apps.users.models import User
from .models import Lead
from .serializers import LeadSerializer
from .utils import get_agent_with_least_leads
from .permissions import IsAdminUserRole
from .filters import LeadFilter



class LeadListCreateAPIView(ListCreateAPIView):
    serializer_class = LeadSerializer
    filterset_class = LeadFilter  # Enable filtering and search

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        # Use active_objects to exclude soft-deleted leads
        queryset = Lead.active_objects.all()

        # RBAC
        if user.role != "ADMIN":
            queryset = queryset.filter(assigned_to=user)

        # Filtering
        status_param = self.request.query_params.get("status")
        assigned_to = self.request.query_params.get("assigned_to")

        if status_param:
            queryset = queryset.filter(status=status_param)

        if assigned_to:
            queryset = queryset.filter(assigned_to=assigned_to)

        return queryset


    def perform_create(self, serializer):
        with transaction.atomic():
            agent = get_agent_with_least_leads()

            if not agent:
                raise ValidationError("No agents available")

            serializer.save(assigned_to=agent)


class PublicLeadCreateAPIView(CreateAPIView):
    serializer_class = LeadSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        with transaction.atomic():
            agent = get_agent_with_least_leads()

            if not agent:
                raise ValidationError("No agents available")

            serializer.save(assigned_to=agent)


class LeadDetailAPIView(RetrieveUpdateAPIView):
    serializer_class = LeadSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Use active_objects to exclude soft-deleted leads
        queryset = Lead.active_objects.all()
        user = self.request.user

        if user.role != "ADMIN":
            queryset = queryset.filter(assigned_to=user)

        return queryset




class LeadReassignAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def patch(self, request, pk):

        lead = get_object_or_404(Lead, pk=pk)

        agent_id = request.data.get("assigned_to")

        if not agent_id:
            return Response(
                {"error": "assigned_to is required"},
                status=400,
            )

        agent = get_object_or_404(User, id=agent_id, role="AGENT")

        lead.assigned_to = agent
        lead.save()

        return Response(
            {
                "message": "Lead reassigned successfully",
                "lead_id": lead.id,
                "assigned_to": agent.username,
            }
        )


class DashboardStatsAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    @method_decorator(cache_page(60))  # Cache for 60 seconds
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get(self, request):

        # Use active_objects to exclude soft-deleted leads
        total = Lead.active_objects.count()

        status_counts = Lead.active_objects.values("status").annotate(
            count=Count("status")
        )

        stats = {
            "total_leads": total,
            "new": 0,
            "contacted": 0,
            "qualified": 0,
            "closed": 0,
        }

        for item in status_counts:
            stats[item["status"].lower()] = item["count"]

        return Response(stats)


class AgentAnalyticsAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get(self, request):
        total_leads_all = Lead.active_objects.count()
        total_leads_value = Value(float(total_leads_all), output_field=FloatField())

        agents = (
            User.objects
            .filter(role="AGENT")
            .annotate(
                total_leads=Count("leads", filter=Q(leads__is_deleted=False)),
                new=Count(
                    "leads",
                    filter=Q(leads__is_deleted=False, leads__status=Lead.STATUS_NEW),
                ),
                contacted=Count(
                    "leads",
                    filter=Q(leads__is_deleted=False, leads__status=Lead.STATUS_CONTACTED),
                ),
                qualified=Count(
                    "leads",
                    filter=Q(leads__is_deleted=False, leads__status=Lead.STATUS_QUALIFIED),
                ),
                closed=Count(
                    "leads",
                    filter=Q(leads__is_deleted=False, leads__status=Lead.STATUS_CLOSED),
                ),
            )
            .annotate(
                conversion_rate=Case(
                    When(
                        total_leads__gt=0,
                        then=ExpressionWrapper(
                            F("closed") * Value(100.0) / F("total_leads"),
                            output_field=FloatField(),
                        ),
                    ),
                    default=Value(0.0),
                    output_field=FloatField(),
                ),
            )
            .order_by("username")
        )

        if total_leads_all > 0:
            agents = agents.annotate(
                workload_percent=ExpressionWrapper(
                    F("total_leads") * Value(100.0) / total_leads_value,
                    output_field=FloatField(),
                )
            )
        else:
            agents = agents.annotate(workload_percent=Value(0.0, output_field=FloatField()))

        data = [
            {
                "agent": agent.username,
                "total_leads": agent.total_leads,
                "new": agent.new,
                "contacted": agent.contacted,
                "qualified": agent.qualified,
                "closed": agent.closed,
                "conversion_rate": round(agent.conversion_rate, 2),
                "workload_percent": round(agent.workload_percent, 2),
            }
            for agent in agents
        ]

        return Response(data)
