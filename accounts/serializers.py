from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


# ─── JWT ─────────────────────────────────────────────────────────────────────

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Extend JWT payload with user info."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["name"] = user.name
        token["email"] = user.email
        token["role"] = user.role
        token["company_id"] = user.company_id
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = {
            "id": self.user.id,
            "name": self.user.name,
            "email": self.user.email,
            "role": self.user.role,
            "company_id": self.user.company_id,
        }
        return data


# ─── User Serializers ─────────────────────────────────────────────────────────

class UserListSerializer(serializers.ModelSerializer):
    """Compact serializer for listing users/managers."""
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "name", "email", "role", "company", "company_name",
                  "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]


class CreateManagerSerializer(serializers.ModelSerializer):
    """Admin creates a Manager and optionally assigns a company."""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "name", "email", "password", "password_confirm", "company",
                  "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password_confirm"):
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data["role"] = User.Role.MANAGER
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UpdateManagerSerializer(serializers.ModelSerializer):
    """Admin updates a Manager."""
    password = serializers.CharField(write_only=True, required=False,
                                     validators=[validate_password])

    class Meta:
        model = User
        fields = ["id", "name", "email", "password", "company", "is_active"]
        read_only_fields = ["id"]

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class AssignCompanySerializer(serializers.ModelSerializer):
    """Assign or reassign a Manager to a Company."""

    class Meta:
        model = User
        fields = ["company"]

    def validate_company(self, value):
        if value is None:
            raise serializers.ValidationError("Company cannot be null for a manager.")
        return value


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({"new_password_confirm": "Passwords do not match."})
        return attrs


class ProfileSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "name", "email", "role", "company", "company_name",
                  "is_active", "created_at"]
        read_only_fields = fields
