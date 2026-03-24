import sqlite3,datetime
import hashlib,shutil
import os
from flask import Flask, request, render_template, redirect, url_for, session, flash, jsonify, send_from_directory
from flask_socketio import SocketIO, send, join_room, leave_room, emit
from flask_session import Session
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  
socketio = SocketIO(app)
app.config['SESSION_TYPE'] = 'filesystem'
app.secret_key = 'your_secret_key' 
Session(app)

STATIC_FOLDER = 'static'

if not os.path.exists(STATIC_FOLDER):
    os.makedirs(STATIC_FOLDER)

UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
DATABASE = 'chatapp.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            name TEXT DEFAULT NULL,
            phone_number TEXT DEFAULT NULL,
            email TEXT DEFAULT NULL,
            profile_picture TEXT DEFAULT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS room (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id INTEGER NOT NULL,
            sender_id TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            caption TEXT DEFAULT NULL,
            delivered BOOLEAN DEFAULT 0,
            seen BOOLEAN DEFAULT 0,
            FOREIGN KEY (room_id) REFERENCES user_rooms (room_id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_rooms (
            room_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id TEXT NOT NULL,
            receiver_id TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_requests (
            sender_id INTEGER,
            receiver_id INTEGER,
            status TEXT DEFAULT NULL,  
            PRIMARY KEY (sender_id, receiver_id),
            FOREIGN KEY (sender_id) REFERENCES user(id),
            FOREIGN KEY (receiver_id) REFERENCES user(id)
        )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS groups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        created_by INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        group_picture TEXT DEFAULT NULL,
        FOREIGN KEY (created_by) REFERENCES user (id)
    )
''')

    # Group Members Table (Tracks which users are in which groups)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS group_members (
            group_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (group_id, user_id),
            FOREIGN KEY (group_id) REFERENCES groups (id),
            FOREIGN KEY (user_id) REFERENCES user (id)
        )
    ''')

    # Group Messages Table (Stores Group Chat Messages)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS group_messages (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id INTEGER NOT NULL,
            sender_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            caption TEXT DEFAULT NULL,
            delivered BOOLEAN DEFAULT 0,
            seen BOOLEAN DEFAULT 0,
            FOREIGN KEY (group_id) REFERENCES groups (id),
            FOREIGN KEY (sender_id) REFERENCES user (id)
        )
    ''')

    conn.commit()
    conn.close()


def get_user_by_username(username):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM user WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    return user

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def insert_user(username, password):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO user (username, password) VALUES (?, ?)', (username, password))
    conn.commit()
    conn.close()


@app.route('/')
def home():
    if 'username' in session:
        return redirect(url_for('chat_rooms'))
    return redirect(url_for('login_page'))

@app.route('/login_page', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        username = request.form['username']
        password = hash_password(request.form['password'])
        
        user = get_user_by_username(username)
        
        if user and user[2] == password:  
            session['username'] = user[1] 
            session['user_id'] = user[0]
            return redirect(url_for('chat_rooms'))
        else:
            return "Invalid login credentials", 401
    
    return render_template('login_page.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = hash_password(request.form['password'])
        
        if get_user_by_username(username):
            return "Username already taken", 400
        
        insert_user(username, password)
        return redirect(url_for('login_page'))
    
    return render_template('signup.html')

@app.route('/chat_rooms')
def chat_rooms():
    if 'username' not in session:
        return redirect(url_for('login_page'))  

    username = session['username']
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, profile_picture FROM user WHERE username = ?', (username,))
    user_row = cursor.fetchone()

    if not user_row:
        return redirect(url_for('login_page'))  

    user_id = user_row['id']
    profile_picture = user_row['profile_picture']

    cursor.execute('SELECT * FROM user WHERE username != ?', (username,))
    users = cursor.fetchall()

    user_data = []
    for user in users:
        cursor.execute('''
            SELECT * FROM user_requests 
            WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)
        ''', (username, user['username'], user['username'], username))
        
        request_count = cursor.fetchall()
        
        if not request_count:
            user_data.append({
                'username': user['username'],
                'request_status': 'No request sent',
                'sender_id': None,
                'receiver_id': None,
                'action': 'none',
                'profile_picture': user['profile_picture']
            })
        else:
            for request in request_count:
                status = request['status'] or ''
                action = 'sender' if request['sender_id'] == username else 'receiver'
                user_data.append({
                    'username': user['username'],
                    'request_status': status,
                    'sender_id': request['sender_id'],
                    'receiver_id': request['receiver_id'],
                    'action': action,
                    'profile_picture': user['profile_picture']
                })

        cursor.execute('''
            SELECT g.id, g.name, GROUP_CONCAT(u.username) AS members
            FROM groups g
            INNER JOIN group_members gm ON g.id = gm.group_id
            INNER JOIN user u ON gm.user_id = u.id
            WHERE gm.user_id = ?
            GROUP BY g.id, g.name
        ''', (user_id,))

        # groups_data = cursor.fetchall()       
        # groups = [dict(group) for group in groups_data]   
    # print(groups)
    conn.close()

    return render_template('chat_list.html', current_user=username, users=user_data, profile_pic=profile_picture)

@app.route('/send_request', methods=['POST'])
def send_request():
    if 'username' not in session:
        return redirect(url_for('login_page'))
    data=request.json
    print(data)
    sender_id = session['username']
    receiver_id = data['receiver_id']
    print(receiver_id)
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM user_requests WHERE sender_id = ? AND receiver_id = ?', (sender_id, receiver_id))
    existing_request = cursor.fetchone()

    if not existing_request:
        cursor.execute('INSERT INTO user_requests (sender_id, receiver_id, status) VALUES (?, ?, ?)', (sender_id, receiver_id, 'pending'))
        conn.commit()
        
        socketio.emit('friend_request_notification', {
            'sender': sender_id,
            'receiver': receiver_id,
            'message': f"You have a new friend request from {sender_id}!"
        })  


    conn.close()
    flash(f'You sent a request to {receiver_id}!', 'info')  
    return jsonify({'message': 'Request sent successfully'}), 200

@app.route('/accept_request', methods=['POST'])
def accept_request():
    if 'username' not in session:
        return redirect(url_for('login_page'))
    data=request.json
    sender_id=data['sender_id']
    print(sender_id)
    receiver_id=data['receiver_id']
    print(receiver_id)

    username = session['username'] 

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT room_id FROM user_rooms WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)', 
                   (sender_id, receiver_id, receiver_id, sender_id))
    existing_room = cursor.fetchone()

    if existing_room:
        room_id = existing_room['room_id']
        print("room_id-:",room_id)
    else:
        cursor.execute('INSERT INTO user_rooms (sender_id, receiver_id) VALUES (?, ?)', 
                       (sender_id, receiver_id))
        conn.commit()
        cursor.execute('SELECT room_id FROM user_rooms WHERE sender_id = ? AND receiver_id = ?', 
                       (sender_id, receiver_id))
        room_id = cursor.fetchone()['room_id']
    cursor.execute('UPDATE user_requests SET status = ? WHERE sender_id = ? AND receiver_id = ?', 
                   ('accepted', sender_id, receiver_id))
    
    socketio.emit('friend_request_accepted', {
        'sender': sender_id,
        'receiver': receiver_id,
        'message': f"{receiver_id} accepted your friend request!"
    })

    conn.commit()
    flash(f'You accepted the request from {sender_id}!', 'success') 
    return jsonify({'room_id':room_id})


@app.route('/chat_room/<int:room_id>',methods=['GET'])
def chat_room(room_id):
    if 'username' not in session:
        return redirect(url_for('login_page'))
    username = session['username'] 
    print(username)
    user_id=session['user_id']
    print(user_id)

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM user_rooms WHERE room_id = ?', (room_id,))
    room = cursor.fetchone()
    print(room)

    if not room:
        return "Room not found", 404
    
    room_dict = {
        "room_id": room[0],
        "sender_id": room[1],
        "receiver_id": room[2]
    }
    if room_dict["sender_id"] != username and room_dict["receiver_id"] != username:
        return jsonify({"error": "Unauthorized access to this room"}), 403
    
    if room[1] != username and room[2] != username:
        return "Unauthorized access to this room", 403

    cursor.execute('SELECT * FROM messages WHERE room_id = ?', (room_id,))
    messages = cursor.fetchall()


    if room[1] == username:
        opposite_user = room[2]
    else:
        opposite_user = room[1]

    messages_list = []
    for message in messages:
        message_dict = {
            'id': message[0],
            'content': message[3],
            'timestamp': message[4],
            'sender': message[2],
            'caption':message[5],
            'delivered': message[6],
            'seen': message[7]
        }
        messages_list.append(message_dict)  
    
    print("room-:",room)
    print("messages-:",messages_list)
    print("opposite_user-:",opposite_user)
    context = {
        'user_id': user_id,
        'current_user': session['username'],
        'room': room_dict,  # Now a dictionary
        'messages': messages_list,
        'opposite_user': opposite_user
    }

    return jsonify(context)
    
# @app.route('/chat_room')
# def chat_room():
#     if 'username' not in session:
#         return redirect(url_for('login_page'))
#     username = session['username'] 
#     print(username)
#     user_id=session['user_id']
#     print(user_id)

#     conn = get_db()
#     cursor = conn.cursor()

#     cursor.execute('SELECT * FROM user_rooms WHERE room_id = ?', (room_id,))
#     room = cursor.fetchone()

#     if not room:
#         return "Room not found", 404
    
#     if room[1] != username and room[2] != username:
#         return "Unauthorized access to this room", 403

#     cursor.execute('SELECT * FROM messages WHERE room_id = ?', (room_id,))
#     messages = cursor.fetchall()


#     if room[1] == username:
#         opposite_user = room[2]
#     else:
#         opposite_user = room[1]

#     messages_list = []
#     for message in messages:
#         message_dict = {
#             'id': message[0],
#             'content': message[3],
#             'timestamp': message[4],
#             'sender': message[2],
#             'caption':message[5]
#         }
#         messages_list.append(message_dict)  
    
#     print("room-:",room)
#     print("messages-:",messages_list)
#     print("opposite_user-:",opposite_user)
#     context={
#         'user_id':user_id,
#         'current_user':session['username'],
#         'room':room,
#         'messages':messages_list,
#         'opposite_user':opposite_user
#         }
#     return jsonify({'context':context})
    # return render_template('chat_room.html',**context)
    

    # return jsonify({'user_id'=user_id,'current_user'=session['username'], 
    #                     'room'=room, 
    #                    ' messages'=messages_list, 
    #                     'opposite_user'=opposite_user})
    
    

@app.route('/reject_request', methods=['POST'])
def reject_request():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))

    sender_id = request.form['sender_id']
    receiver_id = session['user_id']

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE user_requests SET status = ? WHERE sender_id = ? AND receiver_id = ?', ('rejected', sender_id, receiver_id))
    conn.commit()
    conn.close()
    return redirect(url_for('chat_rooms'))


@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files['file']
    print("file-:",file)
    message_content = request.form.get('message')  
    print("message-:",message_content)
    
    if file:
        file_path = os.path.join('static', file.filename)
        file.save(file_path)

        return jsonify({'filePath': file_path, 'caption': message_content})
    return jsonify({'error': 'No file provided'}), 400

@app.route('/create_room', methods=['POST'])
def create_room():
    if 'username' not in session: 
        return redirect(url_for('login_page'))

    room_name = request.form['room_name']
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO room (name) VALUES (?)', (room_name,))
    conn.commit()
    conn.close()

    return redirect(url_for('chat_rooms'))

@app.route('/room/<int:room_id>', methods=['GET', 'POST'])
def room(room_id):
    if 'username' not in session:
        return redirect(url_for('login_page'))

    username = session['username']

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM room WHERE id = ?', (room_id,))
    room = cursor.fetchone()

    if not room:
        return render_template('error.html', message="Room does not exist.")

    cursor.execute('''
        SELECT m.id, m.message, m.timestamp, m.caption, u.username
        FROM messages m
        JOIN user u ON m.user_id = u.id
        WHERE m.room_id = ?
        ORDER BY m.timestamp
    ''', (room_id,))
    messages = cursor.fetchall()
    print(messages)

    cursor.execute('SELECT name FROM room WHERE id = ?', (room_id,))
    room_name = cursor.fetchone()

    conn.close()

    return render_template('room.html', room_name=room_name, room_id=room_id, messages=messages, username=username)


@app.route('/logout')
def logout():
    session.clear() 
    return redirect(url_for('login_page'))

@app.route('/edit_profile/<string:username>')
def edit_profile(username):
    print("inside edit profile")
    print(username)
    profile_list=[]
    if 'username' not in session:
        return redirect(url_for('login_page'))
    
    current_username = session['username']
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    profile_data=cursor.execute(''' SELECT username,name,email,profile_picture,phone_number FROM user WHERE username = ? ''', (username,)).fetchone()
    print("profile_data-:",profile_data)
    profile_list={
        'username':profile_data[0],
        'name':profile_data[1],
        'email':profile_data[2],
        'profile_picture':profile_data[3],
        'phone_number':profile_data[4]      
        
    }
    
    conn.close()
    return render_template('edit_profile.html',current_username=current_username, profile_data=profile_list)


@app.route('/update_profile', methods=['POST'])
def update_profile():
    data = request.form
    print(data)

    name = data['name']
    email = data['email']
    phone_number = data['phone']
    username = data['username']
    file = request.files['profile_photo']
    
    file_path = None
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT profile_picture FROM user WHERE username = ?", (username,))
    existing_profile_picture = cursor.fetchone()[0] 

    if file and file.filename:
        file_name = file.filename
        file_path = os.path.join('static', file_name)
        file.save(file_path)  
    else:
        file_path = existing_profile_picture  
    cursor.execute(''' 
        UPDATE user 
        SET name = ?, email = ?, phone_number = ?, profile_picture = ? 
        WHERE username = ? 
    ''', (name, email, phone_number, file_path, username))

    conn.commit()
    conn.close()

    return redirect(url_for('chat_rooms'))    

@app.route('/edit_group_profile/<int:groupId>', methods=['GET'])
def edit_group_profile(groupId):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM groups WHERE id = ?', (groupId,))
    group_data = cursor.fetchone()
    group_data_list = [dict(row._mapping) for row in group_data]
    
    cursor.execute('SELECT * FROM user')
    all_users = cursor.fetchall()
    cursor.execute('''
        SELECT u.username, u.id FROM user u
        INNER JOIN group_members gm ON u.id = gm.user_id
        WHERE gm.group_id = ?
    ''', (groupId,))
    members = cursor.fetchall()
    member_info = [{'id': member['id'], 'username': member['username']} for member in members]

    conn.close()
    print(group_data)
    print(member_info)
    print(all_users)

    return render_template('edit_group_profile.html', group_data=group_data_list, members=member_info,users=all_users)

@app.route('/update_group_profile', methods=['POST'])
def update_group_profile():
    group_name = request.form['group_name']
    group_id = request.form['group_id']
    user_ids = request.form.getlist('user_ids') 

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE groups SET name = ? WHERE id = ?', (group_name, group_id))
    for user_id in user_ids:
        cursor.execute('''
            INSERT INTO group_members (group_id, user_id) VALUES (?, ?)
        ''', (group_id, user_id))

    conn.commit() 
    conn.close()

    return redirect('/some_redirect_url')  

@app.route('/chat_page/<string:user_name>')
def chat_page(user_name):
    if 'username' not in session:
        return redirect(url_for('login_page'))  
    print(user_name)
    username = session['username']
    user_data = []
    conn = get_db()
    cursor = conn.cursor()
    profile_pic=cursor.execute('SELECT profile_picture FROM user WHERE username = ?',(username,)).fetchone()
    profile_picture=profile_pic[0]
    cursor.execute('SELECT * FROM user WHERE username != ?', (username,))
    users = cursor.fetchall()
    cursor.execute('SELECT * FROM user WHERE username == ?',(username,))
    current_user=cursor.fetchone()
    user_id=current_user[0]
    cursor.execute('''
    SELECT g.id, g.name, GROUP_CONCAT(u.username) AS members
    FROM groups g
    INNER JOIN group_members gm ON g.id = gm.group_id
    INNER JOIN user u ON gm.user_id = u.id
    WHERE gm.user_id = ?
    GROUP BY g.id, g.name
    ''', (user_id,))

    # group_data = [
    #     {"id": row["id"], "name": row["name"], "members": row["members"]}
    #     for row in cursor.fetchall()
    # ]
    groups_data = cursor.fetchall()       
    groups = [dict(group) for group in groups_data]   
        
    if not users:
        return render_template('request_page.html', current_user=session['username'], users=[])
    for user in users:




        cursor.execute('SELECT * FROM user_requests WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)', (username, user['username'], user['username'], username))
        request_count = cursor.fetchall()
        if not request_count:
            user_data.append({
                'username': user['username'],
                'request_status': 'No request sent',
                'sender_id': None,
                'receiver_id': None,
                'action': 'none',
                'profile_picture':user['profile_picture']

            })
        else:
            for request in request_count:
                if request['status'] == 'pending' or request['status'] == '':
                    if request['sender_id'] == username:
                        user_data.append({
                            'username': user['username'],
                            'request_status': request['status'],
                            'sender_id': request['sender_id'],
                            'receiver_id': request['receiver_id'],
                            'action': 'sender',
                            'profile_picture':user['profile_picture']
                            
                        })
                    else:
                        user_data.append({
                            'username': user['username'],
                            'request_status': '',
                            'sender_id': request['sender_id'],
                            'receiver_id': request['receiver_id'],
                            'action': 'receiver',
                            'profile_picture':user['profile_picture']
                           
                        })
                elif request['status'] == 'accepted':
                    if request['sender_id'] == username:
                        user_data.append({
                            'username': user['username'],
                            'request_status': 'accepted',
                            'sender_id': request['sender_id'],
                            'receiver_id': request['receiver_id'],
                            'action': 'sender',
                            'profile_picture':user['profile_picture']
                            
                        })
                    else:
                        user_data.append({
                            'username': user['username'],
                            'request_status': 'accepted',
                            'sender_id': request['sender_id'],
                            'receiver_id': request['receiver_id'],
                            'action': 'receiver',
                            'profile_picture':user['profile_picture']
                            
                        })

    conn.close()
    print(user_data)
    return render_template('chat_page.html', groups=groups,current_user=session['username'], users=user_data,profile_pic=profile_picture,chat_username=user_name)

@app.route('/create_group', methods=['POST'])
def create_group():
    try:
        data = request.json
        group_name = data.get("group_name")
        members = data.get("members")  
        created_by = data.get("created_by") 

        if not group_name or not members or not created_by:
            return jsonify({"error": "Group name, members, and creator are required!"}), 400

        conn = get_db()
        cursor = conn.cursor()


        cursor.execute("INSERT INTO groups (name, created_by) VALUES (?, ?)", (group_name, created_by))
        group_id = cursor.lastrowid  


        if created_by not in members:
            members.append(created_by)

        for username in members:
            cursor.execute("SELECT id FROM user WHERE username = ?", (username,))
            user = cursor.fetchone()
            if user:
                cursor.execute("INSERT INTO group_members (group_id, user_id) VALUES (?, ?)", (group_id, user["id"]))

        conn.commit()
        conn.close()

        return jsonify({"message": "Group created successfully!", "group_id": group_id})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
@app.route('/group_page/<int:group_id>')
def group_page(group_id):
    print(f"Group ID: {group_id}")
    username = session.get('username')
    user_data = []
    if not username:
        return redirect(url_for('login_page'))  

    conn = get_db()
    cursor = conn.cursor()

    # Fetch the user details
    cursor.execute('SELECT id, profile_picture FROM user WHERE username = ?', (username,))
    user_row = cursor.fetchone()
    if not user_row:
        return redirect(url_for('login_page'))  

    user_id = user_row['id']

    # Fetch all groups the user is a member of and convert to a list of dictionaries
    cursor.execute('''
        SELECT g.id, g.name, GROUP_CONCAT(u.username) AS members
        FROM groups g
        INNER JOIN group_members gm ON g.id = gm.group_id
        INNER JOIN user u ON gm.user_id = u.id
        WHERE gm.user_id = ?
        GROUP BY g.id, g.name
    ''', (user_id,))
    
    groups = [
        {"id": row["id"], "name": row["name"], "members": row["members"]}
        for row in cursor.fetchall()
    ]
    print("Groups:", groups)  # Debugging
    
    cursor.execute('SELECT name FROM groups WHERE id = ?', (group_id,))
    group_name_row = cursor.fetchone()
    group_name = group_name_row["name"] if group_name_row else "Unknown Group"
    print(f"Current Group Name: {group_name}")  # Debugging

    # Fetch members for the given group_id
    members_list = []
    cursor.execute('''
        SELECT u.username
        FROM user u
        INNER JOIN group_members gm ON u.id = gm.user_id
        WHERE gm.group_id = ?
    ''', (group_id,))
    members_list = [row[0] for row in cursor.fetchall()]
    print("Members List:", members_list)  # Debugging

    # Fetch messages for the given group_id
    cursor.execute('SELECT * FROM group_messages WHERE group_id = ?', (group_id,))
    messages = cursor.fetchall()
    
    message_list = [
        {
            'id': message[0],
            'content': message[3],
            'timestamp': message[4],
            'sender': message[2],
            'caption': message[5],
            'delivered': message[6],
            'seen': message[7],
            'group_id': message[1]
        }
        for message in messages
    ]
    print("Messages:", message_list)  # Debugging
    cursor.execute('SELECT * FROM user WHERE username != ?', (username,))
    users = cursor.fetchall()
    for user in users:
        cursor.execute('SELECT * FROM user_requests WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)', (username, user['username'], user['username'], username))
        request_count = cursor.fetchall()
        if not request_count:
            user_data.append({
                'username': user['username'],
                'request_status': 'No request sent',
                'sender_id': None,
                'receiver_id': None,
                'action': 'none',
                'profile_picture':user['profile_picture']

            })
        else:
            for request in request_count:
                if request['status'] == 'pending' or request['status'] == '':
                    if request['sender_id'] == username:
                        user_data.append({
                            'username': user['username'],
                            'request_status': request['status'],
                            'sender_id': request['sender_id'],
                            'receiver_id': request['receiver_id'],
                            'action': 'sender',
                            'profile_picture':user['profile_picture']
                            
                        })
                    else:
                        user_data.append({
                            'username': user['username'],
                            'request_status': '',
                            'sender_id': request['sender_id'],
                            'receiver_id': request['receiver_id'],
                            'action': 'receiver',
                            'profile_picture':user['profile_picture']
                           
                        })
                elif request['status'] == 'accepted':
                    if request['sender_id'] == username:
                        user_data.append({
                            'username': user['username'],
                            'request_status': 'accepted',
                            'sender_id': request['sender_id'],
                            'receiver_id': request['receiver_id'],
                            'action': 'sender',
                            'profile_picture':user['profile_picture']
                            
                        })
                    else:
                        user_data.append({
                            'username': user['username'],
                            'request_status': 'accepted',
                            'sender_id': request['sender_id'],
                            'receiver_id': request['receiver_id'],
                            'action': 'receiver',
                            'profile_picture':user['profile_picture']
                            
                        })

    conn.close()
    print(user_data)

    return render_template(
        'group_page.html', 
        groups=groups,  # Now a list of dictionaries, JSON serializable
        members=members_list,  
        messages=message_list,
        group_name=group_name ,
        current_username=session['username'],
        users=user_data
    )

@app.route('/group_room/<int:current_group_id>',methods=['GET'])
def group_room(current_group_id):
    print("group_id-:",current_group_id)
    if 'username' not in session:
        return redirect(url_for('login_page'))
    username = session['username'] 
    print(username)
    user_id=session['user_id']
    print(user_id)

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM groups WHERE id = ?', (current_group_id,))
    room = cursor.fetchone()
    print(room)

    # if not room:
    #     return "Room not found", 404
    
    # room_dict = {
    #     "room_id": room[0],
    #     "sender_id": room[1],
    #     "receiver_id": room[2]
    # }
    # if room_dict["sender_id"] != username and room_dict["receiver_id"] != username:
    #     return jsonify({"error": "Unauthorized access to this room"}), 403
    
    # if room[1] != username and room[2] != username:
    #     return "Unauthorized access to this room", 403

    cursor.execute('SELECT * FROM group_messages WHERE group_id = ?', (current_group_id,))
    messages = cursor.fetchall()


    # if room[1] == username:
    #     opposite_user = room[2]
    # else:
    #     opposite_user = room[1]

    messages_list = []
    for message in messages:
        message_dict = {
            'id': message[0],
            'content': message[3],
            'timestamp': message[4],
            'sender': message[2],
            'caption':message[5],
            'delivered': message[6],
            'seen': message[7]
        }
        messages_list.append(message_dict)  
    
    # print("room-:",room)
    print("messages-:",messages_list)
    # print("opposite_user-:",opposite_user)
    context = {
        'user_id': user_id,
        'current_user': session['username'],
        # 'room': room_dict, 
        'messages': messages_list,
        # 'opposite_user': opposite_user
    }

    return jsonify(context)
# @app.route('/group_page/<int:group_id>')
# def group_page(group_id):
#     print(group_id)
#     username = session['username']
#     conn = get_db()
#     cursor = conn.cursor()
#     cursor.execute('SELECT id, profile_picture FROM user WHERE username = ?', (username,))
#     user_row = cursor.fetchone()

#     if not user_row:
#         return redirect(url_for('login_page'))  

#     user_id = user_row['id']
#     cursor.execute('''
#     SELECT g.id, g.name, GROUP_CONCAT(u.username) AS members
#     FROM groups g
#     INNER JOIN group_members gm ON g.id = gm.group_id
#     INNER JOIN user u ON gm.user_id = u.id
#     WHERE gm.user_id = ?
#     GROUP BY g.id, g.name
#     ''', (user_id,))
#     groups = cursor.fetchall() 
#     print(groups)

#     members_list=[]
#     cursor.execute('''
#     SELECT u.username
#     FROM user u
#     INNER JOIN group_members gm ON u.id = gm.user_id
#     WHERE gm.group_id = ?
#     ''', (group_id,))
#     rows=cursor.fetchall()
#     for row in rows:
#         print(row)
#         members_list.append(row[0])

    
#     print("members_list-:",members_list)
#     cursor.execute('SELECT * FROM group_messages WHERE group_id = ?',(group_id,))
#     messages=cursor.fetchall()
#     message_list=[]
#     for message in messages:
#         message_dict={
#             'id':message[0],
#             'content':message[3],
#             'timestamp':message[4],
#             'sender':message[2],
#             'caption':message[5],
#             'delivered':message[6],
#             'seen':message[7],
#             'group_id':message[1]
#             }
#         message_list.append(message_dict)
#     print(message_list)
#     return render_template(
#     'group_page.html', 
#     groups=groups, 
#     members=members_list,  # Pass members to the template
#     messages=message_list
# )
# @app.route('/upload_audio', methods=['POST'])
# def upload_audio():
#     print("inside upload function")
#     print("data-:",request.data)
#     print("Form Data:", request.form)  # Debug: Check form fields
#     print("Files Data:", request.files)  # Debug: Check uploaded files

#     group_id = request.form.get("group_id")
#     current_user = request.form.get("current_user")

#     if not group_id or not current_user:
#         return jsonify({"error": "Missing group_id or current_user"}), 400

#     if 'audio' not in request.files:
#         return jsonify({"error": "No audio file provided"}), 400

#     audio_file = request.files['audio']at_rooms
# #     if audio_file.filename == '':
#         return jsonify({"error": "No selected file"}), 400

#     # Find the next available filename
#     existing_files = os.listdir(UPLOAD_FOLDER)
#     count = sum(1 for file in existing_files if file.startswith("recording_") and file.endswith(".wav"))
#     new_filename = f"recording_{count + 1}.wav"

#     filepath = os.path.join(UPLOAD_FOLDER, new_filename)
#     audio_file.save(filepath)

#     print("Saved Filename:", new_filename)

#     conn = sqlite3.connect("chatapp.db")
#     cursor = conn.cursor()
#     cursor.execute("""
#         INSERT INTO group_messages (group_id, sender_id, message) VALUES (?, ?, ?)
#     """, (group_id, current_user, filepath))
#     conn.commit()
#     conn.close()

#     return jsonify({"message": "Audio uploaded successfully", "file_path": filepath}), 200
@app.route('/upload_audio', methods=['POST'])
def upload_audio():
    print("📌 Inside upload function")
    print("📝 Form Data:", request.form)
    print("📂 Files Data:", request.files)

    group_id = request.form.get("group_id")
    current_user = request.form.get("current_user")

    if not group_id or not current_user:
        return jsonify({"error": "Missing group_id or current_user"}), 400

    if 'audio' not in request.files:
        return jsonify({"error": "No audio file provided"}), 400

    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    # Generate a unique filename (recording_1.wav, recording_2.wav, etc.)
    count = len(os.listdir(UPLOAD_FOLDER)) + 1
    filename = f"recording_{count}.wav"
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    print(f"📢 Saving file: {filepath}")

    try:
        # Read the file properly
        audio_data = audio_file.read()
        print(f"🔍 Received audio file size: {len(audio_data)} bytes")

        if len(audio_data) == 0:
            return jsonify({"error": "Received empty audio file"}), 400

        # Save the audio file
        with open(filepath, "wb") as f:
            f.write(audio_data)

        # Verify the saved file size
        saved_file_size = os.path.getsize(filepath)
        print(f"✅ Saved file size: {saved_file_size} bytes")

        if saved_file_size == 0:
            return jsonify({"error": "File was saved but contains no data"}), 500

        # Save file path in the database
        conn = sqlite3.connect("chatapp.db")
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO group_messages (group_id, sender_id, message) VALUES (?, ?, ?)
        """, (group_id, current_user, filepath))
        message_id = cursor.lastrowid
        cursor.execute('UPDATE group_messages SET delivered = 1 WHERE message_id = ?', (message_id,))
        conn.commit()   
        
        cursor.execute('''
        SELECT *
        FROM group_messages WHERE group_id = ?
    ''', (group_id,))

        messages = cursor.fetchall()
        messages_list = []
        for message in messages:
            message_dict = {
                'id': message[0],
                'content': message[3],
                'timestamp': message[4],
                'sender': message[2],
                'caption':message[5],
                'delivered': message[6],
                'seen': message[7]

            }
            messages_list.append(message_dict)
        context={
            "messages":messages_list
        }  
        conn.commit()
        conn.close()

        return jsonify(context), 200

    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return jsonify({"error": "Error saving audio"}), 500

@app.route('/upload_single_audio', methods=['POST'])
def upload_single_audio():
    print("📌 Inside upload function")
    print("📝 Form Data:", request.form)
    print("📂 Files Data:", request.files)
    room_id = request.form.get("room_id")
    current_user = request.form.get("current_user")

    if not room_id or not current_user:
        return jsonify({"error": "Missing group_id or current_user"}), 400

    if 'audio' not in request.files:
        return jsonify({"error": "No audio file provided"}), 400

    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    # Generate a unique filename (recording_1.wav, recording_2.wav, etc.)
    count = len(os.listdir(UPLOAD_FOLDER)) + 1
    filename = f"recording_{count}.wav"
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    print(f"📢 Saving file: {filepath}")

    try:
        # Read the file properly
        audio_data = audio_file.read()
        print(f"🔍 Received audio file size: {len(audio_data)} bytes")

        if len(audio_data) == 0:
            return jsonify({"error": "Received empty audio file"}), 400

        # Save the audio file
        with open(filepath, "wb") as f:
            f.write(audio_data)

        # Verify the saved file size
        saved_file_size = os.path.getsize(filepath)
        print(f"✅ Saved file size: {saved_file_size} bytes")

        if saved_file_size == 0:
            return jsonify({"error": "File was saved but contains no data"}), 500

        # Save file path in the database
        conn = sqlite3.connect("chatapp.db")
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO messages (room_id, sender_id, message) VALUES (?, ?, ?)
        """, (room_id, current_user, filepath))
        message_id = cursor.lastrowid
        cursor.execute('UPDATE messages SET delivered = 1 WHERE message_id = ?', (message_id,))
        conn.commit()   
        
        cursor.execute('''
        SELECT *
        FROM messages WHERE room_id = ?
    ''', (room_id,))

        messages = cursor.fetchall()
        messages_list = []
        for message in messages:
            message_dict = {
                'id': message[0],
                'content': message[3],
                'timestamp': message[4],
                'sender': message[2],
                'caption':message[5],
                'delivered': message[6],
                'seen': message[7]

            }
            messages_list.append(message_dict)
        context={
            "messages":messages_list
        }  
        conn.commit()
        conn.close()

        return jsonify(context), 200

    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return jsonify({"error": "Error saving audio"}), 500


@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory('uploads', filename)

@app.route('/update_members', methods=['POST'])
def update_members():
    data=request.json
    print(data)
    return jsonify({"success":"true"})

@socketio.on('connect')
def handle_connect():
    print("New client connected!")

@socketio.on('disconnect')
def handle_disconnect():
    print("Client disconnected!")

@socketio.on('message')
def handle_message(msg):
    print("handle_message triggered!")
    print("Message received:", msg)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    caption=msg.get('caption')
    room_id = msg.get('room_id')
    content = msg.get('content')
    username = msg.get('username')

    user = get_user_by_username(username)
    user_id = user[0]  
    if caption:
        cursor.execute('INSERT INTO messages (room_id, sender_id, message, caption, delivered) VALUES (?, ?, ?, ?, ?)', 
                       (room_id, username, content, caption, 0))
    else:
        cursor.execute('INSERT INTO messages (room_id, sender_id, message, delivered) VALUES (?, ?, ?, ?)', 
                       (room_id, username, content, 0))
    message_id = cursor.lastrowid
    cursor.execute('UPDATE messages SET delivered = 1 WHERE message_id = ?', (message_id,))
    conn.commit()   
    
    cursor.execute('''
    SELECT *
    FROM messages WHERE room_id = ?
''', (room_id,))

    messages = cursor.fetchall()
    messages_list = []
    for message in messages:
        message_dict = {
            'id': message[0],
            'content': message[3],
            'timestamp': message[4],
            'sender': message[2],
            'caption':message[5],
            'delivered': message[6],
            'seen': message[7]

        }
        messages_list.append(message_dict)
    context={
        "messages":messages_list
    }  
    print(context)
    conn.commit()
    conn.close()

    emit('message', context, room=room_id)
    emit('update_message_status', {'message_id': message_id, 'status': 'delivered'})

@socketio.on('group_message')
def handle_group_message(msg):
    print("handle__group_message triggered!")
    print("Message received:", msg)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    caption=msg.get('caption')
    group_id = msg.get('group_id')
    content = msg.get('content')
    username = msg.get('username')

    user = get_user_by_username(username)
    user_id = user[0]  
    if caption:
        cursor.execute('INSERT INTO group_messages (group_id, sender_id, message, caption, delivered) VALUES (?, ?, ?, ?, ?)', 
                       (group_id, username, content, caption, 0))
    else:
        cursor.execute('INSERT INTO group_messages (group_id, sender_id, message, delivered) VALUES (?, ?, ?, ?)', 
                       (group_id, username, content, 0))
    message_id = cursor.lastrowid
    cursor.execute('UPDATE group_messages SET delivered = 1 WHERE message_id = ?', (message_id,))
    conn.commit()   
    
    cursor.execute('''
    SELECT *
    FROM group_messages WHERE group_id = ?
''', (group_id,))

    messages = cursor.fetchall()
    messages_list = []
    for message in messages:
        message_dict = {
            'id': message[0],
            'content': message[3],
            'timestamp': message[4],
            'sender': message[2],
            'caption':message[5],
            'delivered': message[6],
            'seen': message[7]

        }
        messages_list.append(message_dict)
    context={
        "messages":messages_list
    }  
    print(context)
    conn.commit()
    conn.close()

    emit('group_message', context, group=group_id)
    emit('update_message_status', {'message_id': message_id, 'status': 'delivered'})
    
@socketio.on('join')
def on_join(data):
    print("on_join")
    room_id = data['room_id']
    join_room(room_id)
    print(f"Client has joined room {room_id}")

@socketio.on('join_group')
def on_join(data):
    print("on_join")
    group_id = data['group_id']
    join_room(group_id)
    print(f"Client has joined group {group_id}")
    
@socketio.on('leave')
def on_leave(data):
    print("on_leave")
    room_id = data['room_id']
    leave_room(room_id)
    print(f"Client has left room {room_id}")

@socketio.on('delete_message')
def handle_delete_message(data):
    message_id = data.get('messageId')
    print("message_id-:",message_id)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(''' DELETE FROM messages WHERE message_id=?''', (message_id,))
    conn.commit()
    conn.close()
    emit('delete_message', data, room=data.get('room_id'))
    socketio.emit('message_deleted', message_id)    
    
@socketio.on('delete_group_message')
def handle_delete_message(data):
    message_id = data.get('messageId')
    print("message_id-:",message_id)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute(''' DELETE FROM group_messages WHERE message_id=?''', (message_id,))
    conn.commit()
    conn.close()
    emit('delete_message', data, room=data.get('room_id'))
    socketio.emit('message_deleted', message_id)

import sqlite3

@socketio.on('update_message')
def update_message(data):
    message_id = data.get('messageId')
    print("message_iid-:",message_id)
    updated_content = data.get('updatedContent')
    print("updated_content-:",updated_content)

    if message_id and updated_content:
        print("inside if of single_message")
        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            cursor.execute('''UPDATE messages SET message = ? WHERE message_id = ?''', 
                           (updated_content, message_id))
            
            conn.commit()
            conn.close()
            emit('message_updated', {'messageId': message_id, 'updatedContent': updated_content}, broadcast=True)
        
        except sqlite3.Error as e:
            print("SQLite error:", e)

@socketio.on('update_group_message')
def update_group_message(data):
    message_id = data.get('messageId')
    print("message_iid-:",message_id)
    updated_content = data.get('updatedContent')
    print("updated_content-:",updated_content)

    if message_id is not None and updated_content.strip():
        print("inside if")
        try:
            conn = sqlite3.connect('chatapp.db')
            cursor = conn.cursor()
            cursor.execute('''UPDATE group_messages SET message = ? WHERE message_id = ?''', 
                           (updated_content, message_id))
            
            conn.commit()
            conn.close()
            emit('message_updated', {'messageId': message_id, 'updatedContent': updated_content}, broadcast=True)
        
        except sqlite3.Error as e:
            print("SQLite error:", e)

@socketio.on('message_seen')
def handle_message_seen(data):
    print("inside seen message")
    message_id = data.get('message_id')
    print(message_id)

    if message_id:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('UPDATE messages SET seen = 1 WHERE message_id = ?', (message_id,))
        conn.commit()
        conn.close()

        print(f"Message {message_id} marked as seen")
        emit('message_status', {'message_id': message_id, 'seen': 1}, broadcast=True)
        
@socketio.on('group_message_seen')
def handle_message_seen(data):
    print("inside seen message")
    message_id = data.get('message_id')
    print(message_id)

    if message_id:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('UPDATE group_messages SET seen = 1 WHERE message_id = ?', (message_id,))
        conn.commit()
        conn.close()

        print(f"Message {message_id} marked as seen")
        emit('message_status', {'message_id': message_id, 'seen': 1}, broadcast=True) 
        
@socketio.on('delete_selected_messages')
def delete_selected_messages(data):
    message_ids = data.get('message_ids', [])

    if message_ids:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.executemany("DELETE FROM messages WHERE message_id = ?", [(mid,) for mid in message_ids])
        conn.commit()
        conn.close()

        emit('messages_deleted', {'message_ids': message_ids}, broadcast=True)

@socketio.on('delete_selected_group_messages')
def delete_selected_messages(data):
    message_ids = data.get('message_ids', [])

    if message_ids:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.executemany("DELETE FROM group_messages WHERE message_id = ?", [(mid,) for mid in message_ids])
        conn.commit()
        conn.close()

        emit('messages_deleted', {'message_ids': message_ids}, broadcast=True)



@socketio.on('forward_message')
def handle_forward_message(data):
    print("inside forwrd msg")
    print("data-:",data)
    recipient = data['recipient']
    print("Recipient:", recipient)
    content = data['content']
    print("Content:", content)
    sender = data['sender']
    print("Sender:", sender)
    caption=data['caption']
    print("caption-:",caption)




    try:
        conn = sqlite3.connect('chatapp.db') 
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM user WHERE username = ?", (recipient,))
        recipient_user = cursor.fetchone()

        if recipient_user:
            recipient_id = recipient_user[0]
            cursor.execute("""
                SELECT room_id FROM user_rooms 
                WHERE (sender_id = ? AND receiver_id = ?)
                OR (sender_id = ? AND receiver_id = ?)
            """, (sender, recipient, recipient, sender))
            room = cursor.fetchone()
            print(room)

            if room:
                room_id = room[0]
                print("Room ID:", room_id)
                print(content)
                if content.startswith("static/") or content.startswith("uploads/"):
                    forwarded_content = content
                else:
                    forwarded_content = "forwarded message: " + content
                if caption:
                                    cursor.execute(
                    'INSERT INTO messages (room_id, sender_id, message,caption, delivered) VALUES (?, ?, ?,?, ?)', 
                    (room_id, sender, forwarded_content,caption, 0)
                )
                else:
                    cursor.execute(
                        'INSERT INTO messages (room_id, sender_id, message, delivered) VALUES (?, ?, ?, ?)', 
                        (room_id, sender, forwarded_content, 0)
                    )
                message_id = cursor.lastrowid

                cursor.execute('UPDATE messages SET delivered = 1 WHERE message_id = ?', (message_id,))
                
                conn.commit()
                cursor.execute('SELECT * FROM messages WHERE room_id = ?', (room_id,))
                messages = cursor.fetchall()
                messages_list = []
                for message in messages:
                    message_dict = {
                        'id': message[0],
                        'content': message[3],
                        'timestamp': message[4],
                        'sender': message[2],
                        'caption': message[5],
                        'delivered': message[6],
                        'seen': message[7]
                    }
                    messages_list.append(message_dict)
                context = {"messages": messages_list}
                print(context)

                emit('message', context, room=str(room_id))
                emit('redirect_to_chat', 
                     {'url': f'http://127.0.0.1:5000/chat_page/{recipient}'},
                     room=request.sid)
            else:
                print("Room not found between users")
                conn.commit()
                emit('error', {'message': 'Room not found between users'}, room=request.sid)
        else:
            print("Recipient not found")
            conn.commit()
            emit('error', {'message': 'Recipient not found'}, room=request.sid)

        conn.close()

    except Exception as e:
        print("Error forwarding message:", e)
        emit('error', {'message': 'An error occurred'}, room=request.sid)

@socketio.on('forward_group_message')
def handle_forward_message(data):
    print("data-:",data)
    recipient = data['recipient']
    print("Recipient:", recipient)
    content = data['content']
    print("Content:", content)
    recipient_type=data['recipient_type']
    print(recipient_type)

    sender = data['sender']
    print("Sender:", sender)
    caption = data['caption']
    print(caption)
    if content.startswith("static/") or content.startswith("uploads/"):
        forwarded_content = content
    else:
        forwarded_content = "forwarded message: " + content

    try:
        if recipient_type == 'group':
            conn = sqlite3.connect('chatapp.db') 
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM groups 
                WHERE name = ?
            """, (recipient,))  # 
            room = cursor.fetchone()

            if room:
                group_id = room[0]
                print("Room ID:", group_id)

                if caption:
                    cursor.execute(
                        'INSERT INTO group_messages (group_id, sender_id, message,caption, delivered) VALUES (?, ?, ?, ?, ?)', 
                        (group_id, session['username'], forwarded_content,caption, 0)
                    )
                else:
                    cursor.execute(
                        'INSERT INTO group_messages (group_id, sender_id, message, delivered) VALUES (?, ?, ?, ?)', 
                        (group_id, session['username'], forwarded_content, 0)
                    )
                message_id = cursor.lastrowid

                cursor.execute('UPDATE messages SET delivered = 1 WHERE message_id = ?', (message_id,))
                
                conn.commit()
                cursor.execute('SELECT * FROM group_messages WHERE group_id = ?', (group_id,))
                messages = cursor.fetchall()
                messages_list = []
                for message in messages:
                    message_dict = {
                        'id': message[0],
                        'content': forwarded_content, 
                        'timestamp': message[4],
                        'sender': message[2],
                        'caption': message[5],
                        'delivered': message[6],
                        'seen': message[7]
                    }
                    messages_list.append(message_dict)
                context = {"messages": messages_list}
                print(context)

                emit('message', context, group=str(group_id))
                emit('redirect_to_chat', 
                    {'url': f'http://127.0.0.1:5000/group_page/{group_id}'},
                    room=request.sid)
            else:
                print("Room not found between users")
                conn.commit()
                emit('error', {'message': 'Room not found between users'}, room=request.sid)

            conn.close()
        elif recipient_type == 'single':
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('SELECT room_id FROM user_rooms WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)', 
                        (sender, recipient, recipient, sender))
            existing_room = cursor.fetchone()

            if existing_room:
                room_id = existing_room['room_id']
                print("room_id-:",room_id)

                if caption:
                    cursor.execute(
                        'INSERT INTO messages (room_id, sender_id, message,caption, delivered) VALUES (?, ?, ?, ?, ?)', 
                        (room_id, session['username'], forwarded_content,caption, 0)
                    )
                else:
                    cursor.execute(
                        'INSERT INTO messages (room_id, sender_id, message, delivered) VALUES (?, ?, ?, ?)', 
                        (room_id, session['username'], forwarded_content, 0)
                    )
                message_id = cursor.lastrowid

                cursor.execute('UPDATE messages SET delivered = 1 WHERE message_id = ?', (message_id,))
                conn.commit()
                cursor.execute('SELECT * FROM messages WHERE room_id = ?', (room_id,))
                messages = cursor.fetchall()
                messages_list = []
                for message in messages:
                    message_dict = {
                        'id': message[0],
                        'content': forwarded_content,  
                        'timestamp': message[4],
                        'sender': message[2],
                        'caption': message[5],
                        'delivered': message[6],
                        'seen': message[7]
                    }
                    messages_list.append(message_dict)
                context = {"messages": messages_list}
                print(context)

                emit('message', context, group=str(room_id))
                emit('redirect_to_chat', 
                    {'url': f'http://127.0.0.1:5000/chat_page/{recipient}'},
                    room=request.sid)


    except Exception as e:
        print("Error forwarding message:", e)
        emit('error', {'message': 'An error occurred'}, room=request.sid)

    
if __name__ == '__main__':
    init_db()
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)



