"""테스트 공통 바탕.

데이터는 테스트 안에서 load_initial_data로 넣는다(지금 화면이 아니라 notes/keep.md의 값으로 확인한다).
미디어 파일은 임시 폴더에 복사해 저장소의 bakerydemo/media를 건드리지 않는다.
"""
import atexit
import io
import shutil
import tempfile
from contextlib import redirect_stdout

from django.core.management import call_command
from django.test import TestCase, override_settings

_MEDIA = tempfile.mkdtemp(prefix='bakerydemo-test-media-')
atexit.register(shutil.rmtree, _MEDIA, ignore_errors=True)


@override_settings(MEDIA_ROOT=_MEDIA, ALLOWED_HOSTS=['*'])
class SiteTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        with redirect_stdout(io.StringIO()):
            call_command('load_initial_data')
