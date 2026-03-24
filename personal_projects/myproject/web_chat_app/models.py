from django.db import models
from django.contrib.auth.hashers import make_password

class UserProfile(models.Model):
    username = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=255)  # Hashed password
    name=models.CharField(max_length=255,default='',null=True)
    email = models.EmailField(default='',null=True)
    phone_number = models.CharField(max_length=15, null=True, blank=True)
    profile_picture=models.CharField(max_length=100,default='',null=True)


    def __str__(self):
        return self.username
    

# Room Table
class Room(models.Model):
    name = models.CharField(max_length=255, unique=True)

# Messages Table
class Message(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    caption = models.TextField(blank=True, null=True)
    delivered = models.BooleanField(default=False)
    seen = models.BooleanField(default=False)

# User Rooms Table
class UserRoom(models.Model):
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="sent_rooms")
    receiver = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="received_rooms")
    created_at = models.DateTimeField(auto_now_add=True)

# User Requests Table (Friend Requests)
class UserRequest(models.Model):
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="sent_requests")
    receiver = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="received_requests")
    status = models.CharField(max_length=20, default="pending")

# Groups Table
class Group(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    group_picture = models.TextField(null=True, blank=True)  # Store image URL/path

# Group Members Table
class GroupMember(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

# Group Messages Table
class GroupMessage(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    sender = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    caption = models.TextField(blank=True, null=True)
    delivered = models.BooleanField(default=False)
