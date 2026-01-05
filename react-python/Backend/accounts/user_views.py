from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import pymongo
import certifi
from datetime import datetime

# Connect to MongoDB
client = pymongo.MongoClient(settings.DATABASES['default']['CLIENT']['host'], tlsCAFile=certifi.where())
db = client['SAMS']
users_collection = db['Users']

@api_view(['POST'])
def register(request):
    """Handles user registration."""
    data = request.data
    required_fields = ['user_id', 'name', 'email', 'password', 'role']
    
    if not all(field in data for field in required_fields):
        return Response({"error": "Missing required fields"}, status=status.HTTP_400_BAD_REQUEST)
    
    if users_collection.find_one({"$or": [{"user_id": data['user_id']}, {"email": data['email']}]}):
        return Response({"error": "User already exists"}, status=status.HTTP_400_BAD_REQUEST)
    
    new_user = {
        "user_id": data['user_id'],
        "name": data['name'],
        "email": data['email'],
        "password": data['password'],
        "role": data['role'],
        "registered_at": datetime.now()
    }
    users_collection.insert_one(new_user)
    return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)

@api_view(['POST'])
def login(request):
    """Handles user login."""
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({"error": "Email and password required"}, status=status.HTTP_400_BAD_REQUEST)
    
    user = users_collection.find_one({"email": email})
    if user and user['password'] == password:
        return Response({
            "message": "Login successful",
            "user": {k: v for k, v in user.items() if k != 'password' and k != '_id'}
        }, status=status.HTTP_200_OK)
        
    return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['DELETE'])
def delete_user(request):
    """Handles user deletion."""
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({"error": "Email and password required"}, status=status.HTTP_400_BAD_REQUEST)
    
    user = users_collection.find_one({"email": email})
    if user and user['password'] == password:
        users_collection.delete_one({"email": email})
        return Response({"message": "User deleted successfully"}, status=status.HTTP_200_OK)
        
    return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
