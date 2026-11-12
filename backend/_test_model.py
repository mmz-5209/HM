import sys
sys.path.insert(0, '.')
from database import SessionLocal
from models.pile import Pile
from models.station import Station
db = SessionLocal()
# 检查 Pile 模型字段
p = Pile(device_no='TEST01', station_id=1, pile_type='快充', power=60, price=1.2, status=0)
print('pile model ok:', p.device_no, p.pile_type)
# 检查 Station 模型
s = db.query(Station).first()
print('station:', s.id, s.name, s.open_time)
db.close()