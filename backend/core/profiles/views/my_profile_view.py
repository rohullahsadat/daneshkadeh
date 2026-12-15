from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from core.profiles.serializers import ProfileSerializer
from core.profiles.services import create_profile
class MyProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "put", "patch", "head", "options"]
    def get_object(self):
        return create_profile(user=self.request.user)
