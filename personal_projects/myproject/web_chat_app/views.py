from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
import json
from django.db.models import Q 
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.db import connection
from .models import UserProfile, Room, Message, UserRoom, UserRequest, Group, GroupMember
from django.contrib.auth.hashers import check_password  # Import check_password
from django.db.models import F
from django.db import IntegrityError
# from .utils import hash_password, get_user_by_username, get_db  # Create utility functions as needed

def home(request):
    if 'username' in request.session:
        return redirect('chat_rooms')
    return redirect('login_page')

@csrf_exempt
def login_page(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        print("password-:",password)
        
        user = get_user_by_username(username)
        print("users data-:",user)
        print(user['password'])
        
        if user and password:  # Assuming user has a password attribute
            print("inside if")
            password = user['password']
            request.session['username'] = user['username']
            request.session['user_id'] = user['id']
            next_url = request.POST.get('next', 'chat_rooms')
            return redirect(next_url)
        else:
            print('inside else')
            messages.error(request, "Invalid login credentials")
            return redirect('login_page')
    
    return render(request, 'login_page.html')

@csrf_exempt
def signup(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        
        if get_user_by_username(username):
            messages.error(request, "Username already taken")
            return redirect('signup')
        
        UserProfile.objects.create(username=username, password=password)  # Adjust according to your User model
        return redirect('login_page')
    
    return render(request, 'signup.html')

@csrf_exempt
def chat_rooms(request):
    if 'username' not in request.session:
        return redirect('login_page')  

    username = request.session['username']
    user = UserProfile.objects.filter(username=username).first() 
    
    if not user:
        messages.error(request, "User not found.")
        return redirect('login_page')

    user_id = user.id 
    print(user_id)

    users = UserProfile.objects.exclude(username=username) 
    user_data = []

    for user in users:
        sender_profile = UserProfile.objects.get(username=username)
        print("sender-:",sender_profile)
        receiver_profile = user  
        print("receiver-:",receiver_profile)

        request_count = UserRequest.objects.filter(
        Q(sender=sender_profile, receiver=receiver_profile) |
        Q(sender=receiver_profile, receiver=sender_profile)
        )


        if not request_count.exists():
            user_data.append({
                'username': user.username,
                'request_status': 'No request sent',
                'sender_id': None,
                'receiver_id': None,
                'action': 'none',
                'profile_picture': user.profile_picture
            })
        else:
            for user_request in request_count:
                user_data.append({
                    'username': user.username,
                    'request_status': user_request.status,
                    'sender_id': user_request.sender.username,
                    'receiver_id': user_request.receiver.username,
                    'action': 'sender' if user_request.sender.username == username else 'receiver',
                    'profile_picture': user.profile_picture
                })

    group_memberships = GroupMember.objects.filter(user_id=user_id)
    print(group_memberships)

        # Prepare a list to hold group details
    groups_data = []

    for membership in group_memberships:
        print(membership)
        group = membership.group  # Get the group associated with this membership
        print(group)
        members = group.groupmember_set.all()  # Get all members of the group
        print(members)

        # Prepare member names
        member_names = [member.user.username for member in members]
        print(member_names)

        # Append group details to the list
        groups_data.append({
            'group_id': group.id,
            'group_name': group.name,
            'created_by': group.created_by.username,  # Assuming created_by is a UserProfile
            'members': member_names
        })

    print(groups_data)
    print("users_data-:",user_data)
    return render(request, 'chat_list.html', {'groups':groups_data,'current_user': username, 'users_data':user_data, 'profile_pic': user.profile_picture})  # Access profile_picture directly

@csrf_exempt
def send_request(request):
    if 'username' not in request.session:
        return redirect('login_page')
    
    data = json.loads(request.body) 
    print("data-:",data)
    sender_id = request.session['username']
    receiver_id = data['receiver_id']
    
    existing_request = UserRequest.objects.filter(sender__username=sender_id, receiver__username=receiver_id).first()

    if not existing_request:
        UserRequest.objects.create(sender=UserProfile.objects.get(username=sender_id), receiver=UserProfile.objects.get(username=receiver_id), status='pending')
        # Emit socket notification here if using Django Channels

    messages.success(request, f'You sent a request to {receiver_id}!')
    return JsonResponse({'message': 'Request sent successfully'}, status=200)

@csrf_exempt
def accept_request(request):
    if 'username' not in request.session:
        return redirect('login_page')
    
    data = json.loads(request.body) 
    print("DATA-:",data)
    sender_id = data['sender_id']
    receiver_id = data['receiver_id']

    username = request.session['username'] 

    existing_room = UserRoom.objects.filter(sender__username=sender_id, receiver__username=receiver_id).first()

    if existing_room:
        room_id = existing_room.id
    else:
        room = UserRoom.objects.create(sender=UserProfile.objects.get(username=sender_id), receiver=UserProfile.objects.get(username=receiver_id))
        room_id = room.id

    UserRequest.objects.filter(sender__username=sender_id, receiver__username=receiver_id).update(status='accepted')
    # Emit socket notification here if using Django Channels

    messages.success(request, f'You accepted the request from {sender_id}!')
    return JsonResponse({'room_id': room_id})

@csrf_exempt
def logout_user(request):
    logout(request)
    return redirect('login_page')

@csrf_exempt
def chat_page(request, user_name):
    username = request.session['username'] # Get the logged-in user's username
    print(username)
    print(user_name)
    user_data = []

    current_user = UserProfile.objects.get(username=username)
    target_user = UserProfile.objects.get(username=user_name)
    users = UserProfile.objects.exclude(username=username)


    if not users:
        return render(request, 'request_page.html', {'current_user': username, 'users': []})

    for user in users:

        request_count = UserRequest.objects.filter(
            Q(sender=current_user, receiver=target_user) |
            Q(sender=target_user, receiver=current_user)
        )

        if not request_count.exists():
            user_data.append({
                'username': user.username,
                'request_status': 'No request sent',
                'sender_id': None,
                'receiver_id': None,
                'action': 'none',
                'profile_picture': user.profile_picture.url if user.profile_picture else ''
            })
        else:
            for user_request in request_count:
                if user_request.status in ['pending', '']:
                    if user_request.sender == current_user:
                        user_data.append({
                            'username': user.username,
                            'request_status': user_request.status,
                            'sender_id': user_request.sender.id,
                            'receiver_id': user_request.receiver.id,
                            'action': 'sender',
                            'profile_picture': user.profile_picture.url if user.profile_picture else ''
                        })
                    else:
                        user_data.append({
                            'username': user.username,
                            'request_status': '',
                            'sender_id': user_request.sender.id,
                            'receiver_id': user_request.receiver.id,
                            'action': 'receiver',
                            'profile_picture': user.profile_picture.url if user.profile_picture else ''
                        })
                elif user_request.status == 'accepted':
                    if user_request.sender == current_user:
                        user_data.append({
                            'username': user.username,
                            'request_status': 'accepted',
                            'sender_id': user_request.sender.id,
                            'receiver_id': user_request.receiver.id,
                            'action': 'sender',
                            'profile_picture': user.profile_picture.url if user.profile_picture else ''
                        })
                    else:
                        user_data.append({
                            'username': user.username,
                            'request_status': 'accepted',
                            'sender_id': user_request.sender.id,
                            'receiver_id': user_request.receiver.id,
                            'action': 'receiver',
                            'profile_picture': user.profile_picture.url if user.profile_picture else ''
                        })

    return render(request, 'chat_page.html', {
        # 'groups': groups,
        'current_user': username,
        'users': user_data,
        'profile_pic': target_user.profile_picture.url if target_user.profile_picture else None,
        'chat_username': user_name
    })

def chat_room(request, room_id):
    if 'username' not in request.session:
        return redirect('login_page')
    
    username = request.session['username']
    user_id = request.session['user_id']

    room = UserRoom.objects.get(id=room_id)

    if room.sender.username != username and room.receiver.username != username:
        return JsonResponse({"error": "Unauthorized access to this room"}, status=403)

    messages = Message.objects.filter(room=room)  # Assuming you have a Message model
    messages_list = [{'id': message.id, 'content': message.content, 'timestamp': message.timestamp, 'sender': message.sender.username} for message in messages]

    context = {
        'user_id': user_id,
        'current_user': username,
        'room': room,
        'messages': messages_list,
        'opposite_user': room.receiver.username if room.sender.username == username else room.sender.username
    }

    return JsonResponse(context)

def get_user_by_username(username):
    print(username)
    try:
        user = UserProfile.objects.filter(username=username).values("id","username","password","profile_picture").first()
        print("user-:",user)# Use Django ORM to get the user
        return user
    except User.DoesNotExist:
        return None  # Return None if the user does not exist

@csrf_exempt
def create_group(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        group_name = data.get("group_name")
        members = data.get("members", [])
        created_by_username = data.get("created_by",[]) # Get the username of the creator

        # Validate input
        if not group_name:
            return JsonResponse({"error": "Group name is required!"}, status=400)
        if not members:
            return JsonResponse({"error": "At least one member is required!"}, status=400)

        try:
            created_by=UserProfile.objects.get(username=created_by_username)

            group = Group.objects.create(name=group_name, created_by=created_by)

            # Check if the creator is in the members list
            if created_by_username not in members:
                members.append(created_by_username)  

            # Save each member to the GroupMember table
            for member_username in members:
                try:
                    member = UserProfile.objects.get(username=member_username)
                    # Create a GroupMember instance
                    GroupMember.objects.create(group=group, user=member)  # Save the member with the group
                except UserProfile.DoesNotExist:
                    return JsonResponse({"error": f"User '{member_username}' does not exist."}, status=400)

            return JsonResponse({"message": "Group created successfully!", "group_id": group.id}, status=201)

        except IntegrityError as e:
            print(e)
            return JsonResponse({"error": str(e)}, status=400)
        except Exception as e:
            print(str(e))
            return JsonResponse({"error": f"An error occurred: {str(e)}"}, status=500)

    return JsonResponse({"error": "Invalid request method."}, status=405)