# spotify-command-line

โปรแกรม command line (Python) สำหรับค้นหาและดูข้อมูลเพลง ศิลปิน อัลบั้ม และพอดแคสต์จาก
[Spotify Web API](https://developer.spotify.com/documentation/web-api)
โปรเจกต์กลุ่มวิชา CN330

A Python command-line app to explore Spotify music and podcasts using the Spotify Web API.

## คำสั่งที่มี (Commands)

| คำสั่ง | ทำอะไร |
|---|---|
| `help` | แสดงคำสั่งทั้งหมด (`help <command>` ดูรายละเอียดของคำสั่งนั้น) |
| `check` | ทดสอบว่า API key ใช้งานได้ |
| _(feature ของสมาชิก)_ | _เพิ่มเมื่อ merge แต่ละ branch_ |

## 1. ขอ API key จาก Spotify

1. เข้า <https://developer.spotify.com/dashboard> แล้วล็อกอินด้วยบัญชี Spotify
2. กด **Create app** ใส่ชื่อและคำอธิบายอะไรก็ได้, Redirect URI ใส่ `http://127.0.0.1:8888/callback`
   (โปรแกรมนี้ไม่ได้ใช้ แต่ฟอร์มบังคับกรอก), เลือก **Web API** แล้วบันทึก
3. เปิด app ที่สร้าง → **Settings** → คัดลอก **Client ID** และกด **View client secret**

โปรแกรมใช้แบบ Client Credentials จึงไม่ต้องล็อกอิน Spotify ตอนรัน

## 2. ตั้งค่า environment variables

คัดลอกไฟล์ตัวอย่างแล้วใส่ค่าของตัวเอง

```bash
cp .env.example .env
```

```dotenv
SPOTIFY_CLIENT_ID=ค่า Client ID
SPOTIFY_CLIENT_SECRET=ค่า Client Secret
SPOTIFY_MARKET=TH        # (ไม่บังคับ) ประเทศของผลลัพธ์
```

> ห้าม commit ไฟล์ `.env` ขึ้น GitHub (อยู่ใน `.gitignore` แล้ว) และห้ามส่ง Client Secret ในแชตกลุ่ม

## 3. รันด้วย Docker (แนะนำ)

ต้องติดตั้ง [Docker Desktop](https://www.docker.com/products/docker-desktop/) ก่อน

```bash
docker compose build
docker compose run --rm spotify-cli help
docker compose run --rm spotify-cli check
```

ทุกคำสั่งเขียนแบบเดียวกันคือ `docker compose run --rm spotify-cli <command> [options]`

## 4. รันบนเครื่องโดยไม่ใช้ Docker

ต้องมี Python 3.10 ขึ้นไป

```bash
python -m venv venv
# macOS/Linux
source venv/bin/activate
# Windows
venv\Scripts\activate

pip install -r requirements.txt
python -m spotify_cli help
```

(โฟลเดอร์ `venv` ถูก ignore ไว้แล้ว ห้าม commit ขึ้น repo)

## โครงสร้างโปรเจกต์

```
spotify_cli/
  __main__.py        จุดเริ่มโปรแกรม (python -m spotify_cli)
  cli.py             สร้าง parser และจัดการ error
  client.py          สร้าง Spotify client จาก .env
  display.py         ฟังก์ชันช่วยพิมพ์ผล (ตาราง, เวลาเพลง)
  commands/
    __init__.py      รายชื่อคำสั่งทั้งหมด (COMMANDS)
    help.py          คำสั่ง help
    check.py         คำสั่ง check
    _template.py     แม่แบบสำหรับเพิ่ม feature ใหม่
Dockerfile
compose.yml
requirements.txt
```

## วิธีทำงานร่วมกัน (GitHub flow)

- `main` ต้องรันได้เสมอ ห้าม push ตรงเข้า `main` ให้ merge ผ่าน Pull Request เท่านั้น
- 1 feature = 1 branch = 1 คน เช่น `list`, `search`, `artist`, `album`, `podcast`

ขั้นตอนเพิ่ม feature:

```bash
git checkout main
git pull
git checkout -b search                 # ชื่อ branch = ชื่อ feature
cp spotify_cli/commands/_template.py spotify_cli/commands/search.py
# แก้ search.py แล้วเพิ่ม search ใน COMMANDS ที่ spotify_cli/commands/__init__.py
docker compose build
docker compose run --rm spotify-cli search "hello"
git add .
git commit -m "Add search command"
git push -u origin search
```

แล้วเปิด Pull Request จาก branch ของตัวเองเข้า `main` บน GitHub ให้เพื่อนช่วยดูก่อน merge
และอย่าลืมเพิ่มชื่อตัวเองในไฟล์ `AUTHORS`

### ข้อจำกัดของ Spotify app แบบ Development Mode

app ที่สร้างใหม่ (ตั้งแต่ ก.พ. 2026) ใช้ endpoint บางตัวไม่ได้ เช่น artist top tracks, new releases,
browse categories และ field `popularity` / `followers` และ search ได้ไม่เกิน 10 ผลต่อครั้ง
ควรเลือก feature ที่ใช้ search, ข้อมูลเพลง/ศิลปิน/อัลบั้ม, ผลงานของศิลปิน หรือพอดแคสต์

## Authors / License

ดู [AUTHORS](AUTHORS) และ [LICENSE](LICENSE) (MIT)
