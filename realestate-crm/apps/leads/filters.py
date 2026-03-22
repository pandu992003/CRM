from django_filters import rest_framework as filters
from .models import Lead


class LeadFilter(filters.FilterSet):
    """
    Filter for Lead model supporting search and filtering
    """
    # Search fields
    name = filters.CharFilter(lookup_expr='icontains')
    email = filters.CharFilter(lookup_expr='icontains')
    phone = filters.CharFilter(lookup_expr='icontains')
    
    # Exact match filters
    status = filters.ChoiceFilter(choices=Lead.STATUS_CHOICES)
    assigned_to = filters.NumberFilter(field_name='assigned_to__id')
    
    # Date range filters
    created_after = filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    
    class Meta:
        model = Lead
        fields = ['name', 'email', 'phone', 'status', 'assigned_to', 'created_at']
