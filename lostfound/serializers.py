from rest_framework import serializers
from django.contrib.auth.models import User
from datetime import date
from .models import *


# Accounts
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    phone = serializers.CharField(write_only=True, required=False, max_length=15)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'phone']

    def create(self, validated_data):
        phone = validated_data.pop('phone', '')
        user = User.objects.create_user(**validated_data)
        Profile.objects.create(user=user, phone=phone)
        return user

class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = Profile
        fields = ['username', 'email', 'phone']    

class ItemSerializer(serializers.ModelSerializer):
    owner = serializers.CharField(source='owner.username', read_only=True)

    class Meta:
        model = Item
        fields = ['id', 'owner', 'category', 'report_type', 'name',
                  'description', 'location', 'date', 'image', 'status']

    def validate_date(self, value):
        if value > date.today():
            raise serializers.ValidationError("Date cannot be in the future")
        return value

class MatchSerializer(serializers.ModelSerializer):
    lost_item = ItemSerializer(read_only=True)
    found_item = ItemSerializer(read_only=True)

    class Meta:
        model = Match
        fields = ['id', 'lost_item', 'found_item', 'status']

class MessageSerializer(serializers.ModelSerializer):
    sender = serializers.CharField(source='sender.username', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'sender', 'text', 'created_at']

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'text', 'is_read', 'created_at']
        read_only_fields = ['text']                            