from django.contrib.auth import get_user_model
from rest_framework import serializers
from contractors.models import Contractor

User = get_user_model()


class UserListSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)
    contractor_name = serializers.CharField(source="contractor.name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "email", "name", "role", "role_display", "contractor", "contractor_name", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    contractor_id = serializers.PrimaryKeyRelatedField(
        queryset=Contractor.objects.all(),
        source="contractor",
        required=False,
        allow_null=True
    )

    class Meta:
        model = User
        fields = ["email", "name", "role", "password", "is_active", "contractor_id"]

    def validate(self, attrs):
        role = attrs.get("role")
        contractor = attrs.get("contractor")

        if role == "supervisor":
            if not contractor:
                raise serializers.ValidationError({"contractor_id": "المقاول مطلوب عند اختيار دور 'مشرف'."})
            # Check if assigned already (OneToOne will handle DB level, but we add clear message)
            if User.objects.filter(contractor=contractor).exists():
                raise serializers.ValidationError({"contractor_id": "هذا المقاول مرتبط بمشرف آخر بالفعل."})
        else:
            if contractor:
                raise serializers.ValidationError({"contractor_id": "لا يمكن ربط مقاول إلا عند اختيار دور 'مشرف'."})

        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserUpdateSerializer(serializers.ModelSerializer):
    contractor_id = serializers.PrimaryKeyRelatedField(
        queryset=Contractor.objects.all(),
        source="contractor",
        required=False,
        allow_null=True
    )

    class Meta:
        model = User
        fields = ["name", "role", "is_active", "contractor_id"]

    def validate(self, attrs):
        # Handle partial updates
        instance = self.instance
        role = attrs.get("role", instance.role)
        contractor = attrs.get("contractor", instance.contractor)

        if role == "supervisor":
            if not contractor:
                raise serializers.ValidationError({"contractor_id": "المقاول مطلوب عند اختيار دور 'مشرف'."})
            if User.objects.filter(contractor=contractor).exclude(id=instance.id).exists():
                raise serializers.ValidationError({"contractor_id": "هذا المقاول مرتبط بمشرف آخر بالفعل."})
        else:
            if contractor:
                raise serializers.ValidationError({"contractor_id": "لا يمكن ربط مقاول إلا عند اختيار دور 'مشرف'."})

        return attrs
