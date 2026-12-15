"""notes/keep.md 「외부 연동 API」와 「데이터」를 고정한다."""
from django.apps import apps

from .common import SiteTestCase


class PagesApiTests(SiteTestCase):
    def test_pages_shape_and_total(self):
        response = self.client.get('/api/v2/pages/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(set(data), {'meta', 'items'})
        self.assertEqual(data['meta']['total_count'], 30)
        self.assertTrue(data['items'])
        for item in data['items']:
            self.assertEqual(set(item), {'id', 'meta', 'title'})
            self.assertEqual(
                set(item['meta']),
                {'type', 'detail_url', 'html_url', 'slug', 'first_published_at', 'locale'},
            )

    def test_type_filter_gives_11_breads(self):
        data = self.client.get('/api/v2/pages/?type=breads.BreadPage').json()
        self.assertEqual(data['meta']['total_count'], 11)

    def test_search_gives_6(self):
        data = self.client.get('/api/v2/pages/?search=bread').json()
        self.assertEqual(data['meta']['total_count'], 6)


class ImagesAndDocumentsApiTests(SiteTestCase):
    def test_images_37(self):
        response = self.client.get('/api/v2/images/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['meta']['total_count'], 37)

    def test_documents_0(self):
        response = self.client.get('/api/v2/documents/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['meta']['total_count'], 0)


class DataTests(SiteTestCase):
    def test_page_and_image_counts(self):
        def count(app, model):
            return apps.get_model(app, model).objects.count()
        self.assertEqual(count('base', 'HomePage'), 1)
        self.assertEqual(count('breads', 'BreadPage'), 11)
        self.assertEqual(count('breads', 'BreadsIndexPage'), 1)
        self.assertEqual(count('locations', 'LocationPage'), 6)
        self.assertEqual(count('locations', 'LocationsIndexPage'), 1)
        self.assertEqual(count('wagtailimages', 'Image'), 37)
