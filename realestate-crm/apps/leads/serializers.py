from rest_framework import serializers
from .models import Lead, ALLOWED_TRANSITIONS


class LeadSerializer(serializers.ModelSerializer):

    class Meta:
        model = Lead
        fields = ['id', 'name', 'phone', 'email', 'status', 'assigned_to', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_status(self, new_status):

        instance = self.instance

        if instance:
            current = instance.status
            allowed = ALLOWED_TRANSITIONS.get(current, [])

            if new_status not in allowed:
                raise serializers.ValidationError(
                    f"Invalid transition from {current} to {new_status}"
                )
        else:
            if new_status != Lead.STATUS_NEW:
                raise serializers.ValidationError("New leads must start in NEW status.")

        return new_status

    def create(self, validated_data):
        validated_data["status"] = Lead.STATUS_NEW
        return super().create(validated_data)
