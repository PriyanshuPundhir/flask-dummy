from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError
import pymysql
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # <-- Add this line after initializing Flask


app = Flask(__name__)
CORS(app) 
print("🚀 Starting Flask App...")

# Database Configuration
DB_USER = "root"
DB_PASSWORD = "123456"
DB_HOST = "localhost"
DB_NAME = "crud_db"

app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

try:
    db = SQLAlchemy(app)
    print("✔ SQLAlchemy initialized successfully!")
except Exception as e:
    print("❌ SQLAlchemy initialization failed:", e)


# User Model (Matches your MySQL Table)
class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))

    def json(self):
        return {"id": self.id, "name": self.name, "email": self.email}


# Test DB Connection + Create Tables
try:
    with app.app_context():
        db.create_all()
        print("✔ Database connected & tables checked!")
except SQLAlchemyError as e:
    print("❌ Database error:", str(e))


# Create User (POST)
@app.route('/users', methods=['POST'])
def create_user():
    try:
        data = request.json
        user = User(name=data['name'], email=data['email'])
        db.session.add(user)
        db.session.commit()
        return jsonify(user.json()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


# Fetch All Users (GET)
@app.route('/users', methods=['GET'])
def get_users():
    try:
        users = User.query.all()
        return jsonify([u.json() for u in users]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Update User (PUT)
@app.route('/users/<int:id>', methods=['PUT'])
def update_user(id):
    try:
        user = User.query.get(id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        data = request.json
        user.name = data['name']
        user.email = data['email']
        db.session.commit()
        return jsonify(user.json()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


# Delete User (DELETE)
@app.route('/users/<int:id>', methods=['DELETE'])
def delete_user(id):
    try:
        user = User.query.get(id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "User deleted"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    print("🔥 Flask server running at: http://127.0.0.1:5000")
    app.run(debug=True)
