# xg-average-data

ค่าเฉลี่ย xG ต่อนัดของแต่ละลีก (ตัวเลขจาก FootyStats) สำหรับแอปค่าเฉลี่ย xG

`x` xG ต่อนัด, `g` ประตูต่อนัด, `m` นัดที่แข่งแล้ว, `of` นัดทั้งหมด, `at` วันที่อัปเดต

รายทีมอยู่ใน `teams.txt` แล้วรัน `python3 build.py D/M/YYYY` เพื่อรวมเข้า `data.json` (`xgf` / `xga` คือยอดรวม, `mp` จำนวนนัด)

โปรแกรมแข่ง (`fx`): รัน `python3 fixtures.py` ดึงจาก [openfootball](https://github.com/openfootball/football.json) (สาธารณสมบัติ) รวมกับวันเวลาที่ยืนยันแล้วและโปรแกรมแชมเปี้ยนส์ลีกใน `times.txt` รูปแบบ `[นัดที่, เวลา UTC หรือวันที่, เหย้า, เยือน]`
เวลาอัปเดตที่แอปแสดงคือ `updated` (UTC) ซึ่ง `fixtures.py` เขียนให้ทุกครั้งที่รัน

แชมเปี้ยนส์ลีกและแชมเปี้ยนชิพอังกฤษ: รัน `python3 fotmob.py` ใช้ตาราง xG ของ [FotMob](https://www.fotmob.com/leagues/42/table/champions-league) (แชมเปี้ยนส์ลีกเฉพาะลีกเฟส) ไม่ใช้ `teams.txt`
