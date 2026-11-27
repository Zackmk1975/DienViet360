import unittest
from source import parse, PROVINCES, norm, ALIASES
class Tests(unittest.TestCase):
 def test_parse(self):
  html='''<h1>Lịch cúp điện</h1><p>Cập nhật lúc 06:25 ngày 27/11/2026</p><div>27/11/2026 <b>06:30 – 15:00</b> Đang cúp</div><div>Khu vực điện lực:Điện lực A</div><div>Xã/phường:<a>phường A</a></div><div>Địa điểm ảnh hưởng:Đường B</div><div>Lý do:Bảo trì</div><div>Nguồn:Thông báo điện lực A</div><div>27/11/2026 23:00 – 01:00 Đã duyệt</div><div>Khu vực điện lực:Điện lực B</div><div>Xã/phường:xã B</div><div>Địa điểm ảnh hưởng:Thôn C</div><div>Lý do:Sửa chữa</div><div>Nguồn:Thông báo</div>'''
  data=parse(html,'lam-dong','https://baolamdong.vn/lich-cup-dien/tinh-lam-dong');self.assertEqual(len(data['rows']),2);r=data['rows'][0];self.assertEqual(r['ward'],'phường A');self.assertEqual(r['area'],'Đường B');self.assertEqual(r['sourceStatus'],'Đang cúp');self.assertEqual(data['sourceUpdated'],'06:25 27/11/2026');self.assertTrue(data['rows'][1]['end'].startswith('2026-11-28T01:00'))
 def test_invalid(self):
  with self.assertRaises(ValueError):parse('<p>Không có dữ liệu</p>','lam-dong','x')
 def test_provinces(self):
  self.assertEqual(len(PROVINCES),34);self.assertEqual(ALIASES['binh-thuan'],'lam-dong');self.assertEqual(norm('Đắk Lắk'),'dak lak')
if __name__=='__main__':unittest.main()
