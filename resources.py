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

class ExpenseListResource(Resource):
    @jwt_required()
    def get(self):
        uid = int(get_jwt_identity())
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 10, type=int), 100)

        paginated = (
            Expense.query.filter_by(user_id=uid)
            .order_by(Expense.date.desc(), Expense.created_at.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )

        return {
            "items": [e.to_dict() for e in paginated.items],
            "pagination": {
                "page": paginated.page,
                "per_page": paginated.per_page,
                "total_items": paginated.total,
                "total_pages": paginated.pages,
                "has_next": paginated.has_next,
                "has_prev": paginated.has_prev,
            },
        }, 200

    @jwt_required()
    def post(self):
        uid = int(get_jwt_identity())
        data = request.get_json() or {}
        title = data.get('title', '').strip()
        amount = data.get('amount')

        if not title or amount is None:
            return {"error": "Title and amount are required"}, 400

        try:
            amount_val = float(amount)
            if amount_val == 0 or amount_val != abs(amount_val):
                return {"error": "Amount must be greater than 0"}, 400
        except (ValueError, TypeError):
            return {"error": "Amount must be a valid number"}, 400

        expense = Expense(
            title=title,
            amount=amount_val,
            category=data.get('category', 'General').strip() or 'General',
            date=data.get('date', date.today().isoformat()),
            user_id=uid,
        )
        db.session.add(expense)
        db.session.commit()
        return expense.to_dict(), 201

class ExpenseDetailResource(Resource):
    @jwt_required()
    def patch(self, id):
        uid = int(get_jwt_identity())
        expense = Expense.query.filter_by(id=id, user_id=uid).first()
        if not expense:
            return {"error": "Expense not found"}, 404

        data = request.get_json() or {}
        if 'title' in data and str(data['title']).strip():
            expense.title = str(data['title']).strip()
        if 'category' in data and str(data['category']).strip():
            expense.category = str(data['category']).strip()
        if 'date' in data and str(data['date']).strip():
            expense.date = str(data['date']).strip()
        if 'amount' in data:
            try:
                amount_val = float(data['amount'])
                if amount_val == 0 or amount_val != abs(amount_val):
                    return {"error": "Amount must be greater than 0"}, 400
                expense.amount = amount_val
            except (ValueError, TypeError):
                return {"error": "Amount must be a valid number"}, 400

        db.session.commit()
        return expense.to_dict(), 200

    @jwt_required()
    def delete(self, id):
        uid = int(get_jwt_identity())
        expense = Expense.query.filter_by(id=id, user_id=uid).first()
        if not expense:
            return {"error": "Expense not found"}, 404

        db.session.delete(expense)
        db.session.commit()
        return {"message": "Expense deleted"}, 200

api.add_resource(ExpenseListResource, '/expenses')
api.add_resource(ExpenseDetailResource, '/expenses/<int:id>')
