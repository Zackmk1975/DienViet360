import unittest
from unittest.mock import patch
from update import refresh
from source import PROVINCES

class TestUpdate(unittest.TestCase):
    def test_disabled_does_not_fetch(self):
        def fail(*a): self.fail('Must not fetch')
        old={'cache':{'lam-dong':{'rows':[],'fetchedAt':'2026-11-27T08:00:00+07:00'}}}
        result=refresh(old,False,getter=fail,discoverer=fail)
        self.assertEqual(result['cache'],old['cache'])
        self.assertEqual(len(result['provinces']),34)
    def test_source_blocked_retains_cache(self):
        old={'cache':{'lam-dong':{'rows':[]}}}
        result=refresh(old,True,getter=lambda *a:'User-agent: *\nDisallow: /',discoverer=lambda:self.fail('blocked'))
        self.assertEqual(result['cache'],old['cache'])
        self.assertEqual(len(result['errors']),34)
    def test_partial_failure(self):
        url='https://baolamdong.vn/lich-cup-dien/tinh-lam-dong'
        html='<p>27/11/2026 08:00 – 10:00 Đã duyệt</p><p>Khu vực điện lực: A</p><p>Xã/phường: xã A</p><p>Địa điểm ảnh hưởng: đường B</p><p>Lý do: sửa chữa</p><p>Nguồn: A</p>'
        old={'cache':{'ha-noi':{'rows':[]}}}
        with patch('source.urls',{'lam-dong':url}):
            result=refresh(old,True,getter=lambda u,*a:'User-agent: *\nAllow: /' if u.endswith('robots.txt') else html,discoverer=lambda:None,delay=lambda n:None)
        self.assertEqual(len(result['cache']['lam-dong']['rows']),1)
        self.assertEqual(result['cache']['ha-noi'],old['cache']['ha-noi'])
        self.assertIn('ha-noi',result['errors'])
