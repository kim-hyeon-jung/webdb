from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
database_url = os.getenv('DATABASE_URL')
if database_url:
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql+psycopg://', 1)
    elif database_url.startswith('postgresql://'):
        database_url = database_url.replace('postgresql://', 'postgresql+psycopg://', 1)
app.config['SQLALCHEMY_DATABASE_URI'] = database_url or 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    required_quantity = db.Column(db.Integer, nullable=False)
    stock_quantity = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'required_quantity': self.required_quantity,
            'stock_quantity': self.stock_quantity,
            'shortage': self.stock_quantity - self.required_quantity
        }

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.jso
    new_product = Product(
        name=data['name'],
        required_quantity=int(data['required_quantity']),
        stock_quantity=int(data['stock_quantity'])
    )
    db.session.add(new_product)
    db.session.commit()
    return jsonify(new_product.to_dict()), 201

@app.route('/api/inventory/check', methods=['GET'])
def check_inventory():
    products = Product.query.all()
    inventory_status = []
    
    for product in products:
        if product.required_quantity > product.stock_quantity:
            inventory_status.append({
                'name': product.name,
                'required_quantity': product.required_quantity,
                'stock_quantity': product.stock_quantity,
                'shortage': product.stock_quantity - product.required_quantity
            })
    
    return jsonify(inventory_status)

if __name__ == '__main__':
    app.run(debug=True)
