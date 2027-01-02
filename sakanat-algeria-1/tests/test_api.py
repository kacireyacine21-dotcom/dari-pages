import unittest
from app import create_app, db
from app.models import Listing

class APITestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # Create a sample listing for testing
        self.sample_listing = Listing(
            title="Test Listing",
            area="Test Area",
            price=100000,
            description="This is a test listing.",
            owner_type="مالك مباشر"
        )
        db.session.add(self.sample_listing)
        db.session.commit()

        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_get_listings(self):
        response = self.client.get('/api/listings')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test Listing', response.data)

    def test_create_listing(self):
        response = self.client.post('/api/listings', json={
            'title': 'New Listing',
            'area': 'New Area',
            'price': 150000,
            'description': 'This is a new listing.',
            'owner_type': 'وكالة عقارية'
        })
        self.assertEqual(response.status_code, 201)
        self.assertIn(b'New Listing', response.data)

    def test_update_listing(self):
        response = self.client.put(f'/api/listings/{self.sample_listing.id}', json={
            'title': 'Updated Listing',
            'area': 'Updated Area',
            'price': 120000,
            'description': 'This is an updated listing.',
            'owner_type': 'مالك مباشر'
        })
        self.assertEqual(response.status_code, 200)
        self.sample_listing.refresh()
        self.assertEqual(self.sample_listing.title, 'Updated Listing')

    def test_delete_listing(self):
        response = self.client.delete(f'/api/listings/{self.sample_listing.id}')
        self.assertEqual(response.status_code, 204)
        self.assertIsNone(Listing.query.get(self.sample_listing.id))

if __name__ == '__main__':
    unittest.main()