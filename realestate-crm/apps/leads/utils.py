from django.db.models import Count, OuterRef, Subquery, IntegerField, Value
from django.db.models.functions import Coalesce
from apps.users.models import User
from .models import Lead


def get_agent_with_least_leads():
    active_leads = (
        Lead.objects
        .filter(assigned_to=OuterRef("pk"), is_deleted=False)
        .exclude(status=Lead.STATUS_CLOSED)
        .values("assigned_to")
        .annotate(c=Count("id"))
        .values("c")
    )

    agents = (
        User.objects
        .filter(role="AGENT")
        .select_for_update()
        .annotate(
            lead_count=Coalesce(Subquery(active_leads, output_field=IntegerField()), Value(0))
        )
        .order_by("lead_count")
    )

    return agents.first()
