from app import create_app, db
from app.models import Listing
import pytest

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def sample_listing():
    listing = Listing(
        title="شقة جميلة للإيجار",
        area="الجزائر",
        price=30000,
        description="شقة مريحة قريبة من جميع المرافق.",
        owner_type="مالك مباشر"
    )
    return listing

def test_create_listing(client, sample_listing):
    response = client.post('/api/listings', json={
        'title': sample_listing.title,
        'area': sample_listing.area,
        'price': sample_listing.price,
        'description': sample_listing.description,
        'owner_type': sample_listing.owner_type
    })
    assert response.status_code == 201
    assert response.json['title'] == sample_listing.title

def test_get_listings(client, sample_listing):
    client.post('/api/listings', json={
        'title': sample_listing.title,
        'area': sample_listing.area,
        'price': sample_listing.price,
        'description': sample_listing.description,
        'owner_type': sample_listing.owner_type
    })
    response = client.get('/api/listings')
    assert response.status_code == 200
    assert len(response.json) > 0

def test_update_listing(client, sample_listing):
    response = client.post('/api/listings', json={
        'title': sample_listing.title,
        'area': sample_listing.area,
        'price': sample_listing.price,
        'description': sample_listing.description,
        'owner_type': sample_listing.owner_type
    })
    listing_id = response.json['id']
    updated_data = {
        'title': "شقة معدلة للإيجار",
        'area': "الجزائر",
        'price': 35000,
        'description': "شقة مريحة مع تحديثات جديدة.",
        'owner_type': "مالك مباشر"
    }
    response = client.put(f'/api/listings/{listing_id}', json=updated_data)
    assert response.status_code == 200
    assert response.json['title'] == updated_data['title']

def test_delete_listing(client, sample_listing):
    response = client.post('/api/listings', json={
        'title': sample_listing.title,
        'area': sample_listing.area,
        'price': sample_listing.price,
        'description': sample_listing.description,
        'owner_type': sample_listing.owner_type
    })
    listing_id = response.json['id']
    response = client.delete(f'/api/listings/{listing_id}')
    assert response.status_code == 204
    response = client.get(f'/api/listings/{listing_id}')
    assert response.status_code == 404