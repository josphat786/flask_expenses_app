from flask import Blueprint, request
from flask_restful import Api, Resource
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import date
from models import db, User, Expense

api_bp = Blueprint('api', __name__)
api = Api(api_bp)

class RegisterResource(Resource):
    def post(self):
        data = request.get_json() or {}
        username = data.get('username', '').strip()
        password = data.get('password', '')

        if not username or not password:
            return {"error": "Username and password are required"}, 400
        if User.query.filter_by(username=username).first():
            return {"error": "Username already exists"}, 409

        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        token = create_access_token(identity=str(user.id))
        return {
            "message": "User registered successfully",
            "access_token": token,
            "user": {"id": user.id, "username": user.username},
        }, 201

class LoginResource(Resource):
    def post(self):
        data = request.get_json() or {}
        user = User.query.filter_by(username=data.get('username')).first()

        if not user or not user.check_password(data.get('password', '')):
            return {"error": "Invalid credentials"}, 401

        token = create_access_token(identity=str(user.id))
        return {
            "access_token": token,
            "user": {"id": user.id, "username": user.username},
        }, 200

class MeResource(Resource):
    @jwt_required()
    def get(self):
        uid = int(get_jwt_identity())
        user = User.query.filter_by(id=uid).first()
        if not user:
            return {"error": "User not found"}, 404
        return {"id": user.id, "username": user.username}, 200

api.add_resource(RegisterResource, '/register')
api.add_resource(LoginResource, '/login')
api.add_resource(MeResource, '/me')
