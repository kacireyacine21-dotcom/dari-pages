from app.extensions import db
from app.models import Listing
from sqlalchemy.exc import IntegrityError

def create_listing(data):
    new_listing = Listing(**data)
    db.session.add(new_listing)
    try:
        db.session.commit()
        return new_listing
    except IntegrityError:
        db.session.rollback()
        return None

def get_listing(listing_id):
    return Listing.query.get(listing_id)

def get_all_listings():
    return Listing.query.all()

def update_listing(listing_id, data):
    listing = get_listing(listing_id)
    if listing:
        for key, value in data.items():
            setattr(listing, key, value)
        db.session.commit()
        return listing
    return None

def delete_listing(listing_id):
    listing = get_listing(listing_id)
    if listing:
        db.session.delete(listing)
        db.session.commit()
        return True
    return False