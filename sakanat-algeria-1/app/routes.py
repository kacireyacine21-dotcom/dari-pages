from flask import Blueprint, request, jsonify
from app.models import Listing, Favorite, Message
from app.schemas import ListingSchema, FavoriteSchema, MessageSchema
from app.extensions import db

api = Blueprint('api', __name__)

listing_schema = ListingSchema()
listings_schema = ListingSchema(many=True)
favorite_schema = FavoriteSchema()
favorites_schema = FavoriteSchema(many=True)
message_schema = MessageSchema()
messages_schema = MessageSchema(many=True)

@api.route('/listings', methods=['GET'])
def get_listings():
    listings = Listing.query.all()
    return listings_schema.jsonify(listings)

@api.route('/listings/<int:listing_id>', methods=['GET'])
def get_listing(listing_id):
    listing = Listing.query.get_or_404(listing_id)
    return listing_schema.jsonify(listing)

@api.route('/listings', methods=['POST'])
def create_listing():
    data = request.get_json()
    listing = listing_schema.load(data)
    db.session.add(listing)
    db.session.commit()
    return listing_schema.jsonify(listing), 201

@api.route('/listings/<int:listing_id>', methods=['PUT'])
def update_listing(listing_id):
    listing = Listing.query.get_or_404(listing_id)
    data = request.get_json()
    listing = listing_schema.load(data, instance=listing, partial=True)
    db.session.commit()
    return listing_schema.jsonify(listing)

@api.route('/listings/<int:listing_id>', methods=['DELETE'])
def delete_listing(listing_id):
    listing = Listing.query.get_or_404(listing_id)
    db.session.delete(listing)
    db.session.commit()
    return jsonify({'message': 'Listing deleted'}), 204

@api.route('/favorites', methods=['GET'])
def get_favorites():
    favorites = Favorite.query.all()
    return favorites_schema.jsonify(favorites)

@api.route('/favorites', methods=['POST'])
def create_favorite():
    data = request.get_json()
    favorite = favorite_schema.load(data)
    db.session.add(favorite)
    db.session.commit()
    return favorite_schema.jsonify(favorite), 201

@api.route('/messages', methods=['GET'])
def get_messages():
    messages = Message.query.all()
    return messages_schema.jsonify(messages)

@api.route('/messages', methods=['POST'])
def create_message():
    data = request.get_json()
    message = message_schema.load(data)
    db.session.add(message)
    db.session.commit()
    return message_schema.jsonify(message), 201