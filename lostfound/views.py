from django.shortcuts import render
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import BasePermission, SAFE_METHODS
from django.db.models import Q
from rest_framework.generics import ListAPIView, UpdateAPIView
from .matching import find_matches
from django.shortcuts import get_object_or_404


from .models import *
from .serializers import *

# Create your views here.

# Accounts

class RegisterView(CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class ProfileView(RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profile, created = Profile.objects.get_or_create(user=self.request.user)
        return profile    

class LogoutView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.auth.delete()
        return Response({"message": "Logged out"})


class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or obj.owner == request.user


class ItemListView(ListCreateAPIView):
    serializer_class = ItemSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        items = Item.objects.filter(is_hidden=False)
        params = self.request.query_params

        if params.get('report_type'):
            items = items.filter(report_type=params['report_type'])
        if params.get('category'):
            items = items.filter(category=params['category'])
        if params.get('location'):
            items = items.filter(location__icontains=params['location'])
        if params.get('date'):
            items = items.filter(date=params['date'])
        return items

    def perform_create(self, serializer):
        item = serializer.save(owner=self.request.user)
        find_matches(item)


class ItemDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Item.objects.filter(is_hidden=False)
    serializer_class = ItemSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def perform_update(self, serializer):
        old_status = serializer.instance.status
        item = serializer.save()

        if item.status != old_status:
            matches = Match.objects.filter(
                Q(lost_item=item) | Q(found_item=item)).exclude(status='dismissed')
            for match in matches:
                notify_other(match, self.request.user, f"{item.name} is now {item.status}")  


def notify_other(match, sender, text):
    other = match.lost_item.owner
    if other == sender:
        other = match.found_item.owner
    Notification.objects.create(user=other, text=text)


class MatchListView(ListAPIView):
    serializer_class = MatchSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Match.objects.filter(
            Q(lost_item__owner=user) | Q(found_item__owner=user))


class MatchUpdateView(UpdateAPIView, MatchListView):
    def perform_update(self, serializer):
        match = serializer.save()
        notify_other(match, self.request.user, f"A match was {match.status}")


class MessageView(ListCreateAPIView):
    serializer_class = MessageSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get_match(self):
        user = self.request.user
        my_matches = Match.objects.filter(
            Q(lost_item__owner=user) | Q(found_item__owner=user))
        return get_object_or_404(my_matches, pk=self.kwargs['pk'])

    def get_queryset(self):
        return Message.objects.filter(match=self.get_match()).order_by('created_at')

    def perform_create(self, serializer):
        match = self.get_match()
        serializer.save(match=match, sender=self.request.user)
        notify_other(match, self.request.user, "You have a new message")


class NotificationListView(ListAPIView):
    serializer_class = NotificationSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')


class NotificationUpdateView(UpdateAPIView, NotificationListView):
    pass



class ChangePasswordView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        old = request.data.get('old_password', '')
        new = request.data.get('new_password', '')

        if not request.user.check_password(old):
            return Response({"error": "Old password is wrong"}, status=400)
        if len(new) < 8:
            return Response({"error": "New password is too short"}, status=400)

        request.user.set_password(new)
        request.user.save()
        return Response({"message": "Password changed"})


class MyItemsView(ListAPIView):
    serializer_class = ItemSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Item.objects.filter(owner=self.request.user)


# testuser 92b3b740ff857604018f8197bbb1a16b58846de9

# user1 b0975df6a689a1ea15f2f667a6f48decbe66df68