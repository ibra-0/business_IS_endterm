from rest_framework.generics import RetrieveAPIView
from rest_framework.serializers import ModelSerializer

from accounts.models import User
from config.serializers import LowercaseChoiceField


class CurrentUserSerializer(ModelSerializer):
    role = LowercaseChoiceField(User.Role.values)

    class Meta:
        model = User
        fields = ["id", "username", "full_name", "role"]


class CurrentUserView(RetrieveAPIView):
    serializer_class = CurrentUserSerializer

    def get_object(self):
        return self.request.user
