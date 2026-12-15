"""notes/keep.md 「유저 화면」의 기능을 하나씩 고정한다. 기대값은 keep.md에 적힌 값이다."""
import re
from datetime import datetime
from html import unescape
from unittest import mock

from django.apps import apps

from .common import SiteTestCase


def text_of(response):
    """응답 HTML에서 태그를 걷어 내고 공백을 하나로 모은다."""
    html = re.sub(r'<[^>]+>', ' ', response.content.decode('utf-8'))
    return re.sub(r'\s+', ' ', unescape(html))


class HomeAndMenuTests(SiteTestCase):
    def test_home_shows_welcome_title(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Welcome to the Wagtail Bakery!')

    def test_menu_has_six_links_and_toggle_button(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        for slug in ['about', 'blog', 'breads', 'contact-us', 'gallery', 'locations']:
            with self.subTest(link=slug):
                self.assertRegex(html, r'href="/%s/"' % slug)
        # ☰ 단추. 실제로 열리는지는 브라우저로 본다(keep.md).
        self.assertIn('navbar-toggle', html)


class BlogTests(SiteTestCase):
    def test_blog_index_lists_newest_first(self):
        response = self.client.get('/blog/')
        self.assertEqual(response.status_code, 200)
        titles = [p.title for p in response.context['posts']][:3]
        self.assertEqual(titles, [
            'The Great Icelandic Baking Show',
            'Desserts with Benefits',
            'Bread and Circuses',
        ])

    def test_tag_page_keeps_only_that_tag(self):
        response = self.client.get('/blog/tags/yeast/')
        self.assertEqual(response.status_code, 200)
        titles = sorted(p.title for p in response.context['posts'])
        self.assertEqual(titles, sorted([
            'Tracking Wild Yeast',
            'Bread and Circuses',
            'The Joy of (Baking) Soda',
        ]))

    def test_unknown_tag_redirects_to_blog(self):
        response = self.client.get('/blog/tags/no-such-tag-xyz/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], '/blog/')


class BreadTests(SiteTestCase):
    def test_bread_index_and_paging_open(self):
        for url in ['/breads/', '/breads/?page=2', '/breads/?page=abc']:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_bread_index_first_breads(self):
        response = self.client.get('/breads/')
        titles = [p.title for p in response.context['breads']][:4]
        self.assertEqual(titles, ['Bolani', 'Black bread', 'Bhakri', 'Bazin'])

    def test_bread_detail_shows_origin_and_type(self):
        response = self.client.get('/breads/bolani/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Afghanistan')
        self.assertContains(response, 'Flatbread')


class LocationTests(SiteTestCase):
    SLUGS = ['akranes', 'new-york', 'hofn']

    def test_location_index_opens(self):
        self.assertEqual(self.client.get('/locations/').status_code, 200)

    def test_location_detail_has_hours_and_address(self):
        LocationPage = apps.get_model('locations', 'LocationPage')
        for slug in self.SLUGS:
            with self.subTest(slug=slug):
                response = self.client.get('/locations/%s/' % slug)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Opening hours')
                # keep.md는 「주소가 있다」만 적었다. 주소 값은 그 매장 페이지의 address 필드와 맞춘다.
                address_line = LocationPage.objects.get(slug=slug).address.splitlines()[0].strip()
                self.assertIn(address_line, text_of(response))

    def test_open_status_sentence_is_shown(self):
        # 시각에 따라 문구가 바뀌므로 어느 한쪽 문구가 있는지만 본다.
        for slug in self.SLUGS:
            with self.subTest(slug=slug):
                text = text_of(self.client.get('/locations/%s/' % slug))
                self.assertRegex(text, r'currently (open|closed)')

    def test_open_status_with_fixed_clock(self):
        # 시각을 고정하면 값이 정해진다: 일요일 새벽 3시는 어느 매장도 열려 있지 않다.
        fixed = datetime(2026, 12, 13, 3, 0, 0)  # 일요일
        with mock.patch('bakerydemo.locations.models.datetime') as fake:
            fake.now.return_value = fixed
            text = text_of(self.client.get('/locations/akranes/'))
        self.assertIn('currently closed', text)


class SearchTests(SiteTestCase):
    def test_search_bread_lists_matching_pages(self):
        response = self.client.get('/search/?q=bread')
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        for slug in ['bagel', 'black-bread', 'bread-circuses',
                     'icelandic-baking', 'joy-baking-soda', 'sliced-bread']:
            with self.subTest(slug=slug):
                self.assertRegex(html, r'href="[^"]*/%s/"' % slug)

    def test_empty_search_has_no_results(self):
        response = self.client.get('/search/?q=')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['search_results']), 0)


class ContactFormTests(SiteTestCase):
    def _post(self, purpose):
        return self.client.post('/contact-us/', {
            'subject': 'Hello',
            'your_name': 'Tester',
            'your_email': 'tester@example.com',
            'purpose': purpose,
            'body': 'A short message.',
        })

    def test_each_purpose_shows_thanks(self):
        for purpose in ['Comment', 'Question', 'Feedback']:
            with self.subTest(purpose=purpose):
                response = self._post(purpose)
                self.assertEqual(response.status_code, 200)
                self.assertIn("Thanks! We've received your message", text_of(response))

    def test_purpose_outside_list_is_rejected(self):
        response = self._post('NotInTheList')
        self.assertNotIn('received your message', text_of(response))
