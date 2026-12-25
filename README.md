# xg-average-data

ค่าเฉลี่ย xG ต่อนัดของแต่ละลีก (ตัวเลขจาก FotMob) สำหรับแอปค่าเฉลี่ย xG

`x` xG ต่อนัด, `g` ประตูต่อนัด, `m` นัดที่แข่งแล้ว, `of` นัดทั้งหมด, `at` วันที่อัปเดต

ทุกลีก: รัน `python3 fotmob.py` อ่านค่าเฉลี่ยและรายทีมจากหน้าตารางของ [FotMob](https://www.fotmob.com/leagues/47/table/premier-league) (`xgf` / `xga` คือยอดรวม, `mp` จำนวนนัด)

โปรแกรมแข่ง (`fx`): รัน `python3 fixtures.py` ดึงจาก [openfootball](https://github.com/openfootball/football.json) (สาธารณสมบัติ) รวมกับวันเวลาที่ยืนยันแล้วใน `times.txt` รูปแบบ `[นัดที่, เวลา UTC หรือวันที่, เหย้า, เยือน]`
เวลาอัปเดตที่แอปแสดงคือ `updated` (UTC) ซึ่ง `fixtures.py` เขียนให้ทุกครั้งที่รัน

อันดับ UEFA และถ้วยยุโรป: รัน `python3 uefa.py` สัปดาห์ละครั้ง เขียน `r` (อันดับสโมสรจาก [football-coefficient.eu](https://www.football-coefficient.eu/coefficient/)) และ `c` (UCL / UEL / UCO จาก FotMob) ลงในแถวของแต่ละทีม
