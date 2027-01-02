from flask import Blueprint, request, jsonify
from .models import Listing, Favorite, Message, db

routes = Blueprint('routes', __name__)

@routes.route('/api/listings', methods=['GET'])
def get_listings():
    filters = request.args
    query = Listing.query

    if 'category' in filters:
        query = query.filter(Listing.category == filters['category'])
    if 'max_price' in filters:
        query = query.filter(Listing.price <= filters['max_price'])
    if 'area' in filters:
        query = query.filter(Listing.area.ilike(f"%{filters['area']}%"))

    listings = query.all()
    return jsonify([listing.to_dict() for listing in listings])

@routes.route('/api/listings', methods=['POST'])
def add_listing():
    data = request.json
    new_listing = Listing(
        title=data['title'],
        area=data['area'],
        price=data['price'],
        category=data['category'],
        description=data['description']
    )
    db.session.add(new_listing)
    db.session.commit()
    return jsonify(new_listing.to_dict()), 201

@routes.route('/api/favorites', methods=['POST'])
def add_favorite():
    data = request.json
    new_favorite = Favorite(
        user_id=data['user_id'],
        listing_id=data['listing_id']
    )
    db.session.add(new_favorite)
    db.session.commit()
    return jsonify(new_favorite.to_dict()), 201

@routes.route('/api/favorites/<int:user_id>', methods=['GET'])
def get_favorites(user_id):
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    return jsonify([favorite.to_dict() for favorite in favorites])

@routes.route('/api/messages', methods=['POST'])
def send_message():
    data = request.json
    new_message = Message(
        sender_id=data['sender_id'],
        receiver_id=data['receiver_id'],
        content=data['content']
    )
    db.session.add(new_message)
    db.session.commit()
    return jsonify(new_message.to_dict()), 201

@routes.route('/api/messages/<int:user_id>', methods=['GET'])
def get_messages(user_id):
    messages = Message.query.filter((Message.sender_id == user_id) | (Message.receiver_id == user_id)).all()
    return jsonify([message.to_dict() for message in messages])