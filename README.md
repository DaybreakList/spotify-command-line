# Spotify CLI

โปรแกรม command line สำหรับค้นหาและดูข้อมูลเพลง ศิลปิน และอัลบั้มจาก Spotify เขียนด้วย Python
โปรเจกต์กลุ่มวิชา CN330

*A Python command-line app to explore songs, artists and albums using the Spotify Web API.*

## สารบัญ

- [เกี่ยวกับโปรเจกต์](#เกี่ยวกับโปรเจกต์)
- [เริ่มต้นใช้งาน](#เริ่มต้นใช้งาน)
- [วิธีใช้](#วิธีใช้)
- [แก้ปัญหาที่พบบ่อย](#แก้ปัญหาที่พบบ่อย)
- [โครงสร้างโปรเจกต์](#โครงสร้างโปรเจกต์)
- [เครื่องมือที่ใช้](#เครื่องมือที่ใช้)
- [การทำงานร่วมกัน](#การทำงานร่วมกัน)
- [สมาชิกและหน้าที่](#สมาชิกและหน้าที่)
- [License](#license)

## เกี่ยวกับโปรเจกต์

พิมพ์ชื่อเพลง ศิลปิน หรืออัลบั้ม แล้วโปรแกรมจะดึงข้อมูลล่าสุดจาก
[Spotify Web API](https://developer.spotify.com/documentation/web-api) มาสรุปให้อ่านง่ายใน terminal
ไม่ต้องล็อกอินบัญชี Spotify ตอนใช้งาน

| คำสั่ง | ทำอะไร |
|---|---|
| [`help`](#help) | แสดงคำสั่งทั้งหมด หรือวิธีใช้ของคำสั่งที่เลือก |
| [`list`](#list) | แสดงประเภทข้อมูลที่มีใน Spotify |
| [`check`](#check) | ทดสอบว่า API key ใช้งานได้ |
| [`search`](#search) | ค้นหาเพลง ศิลปิน หรืออัลบั้ม พร้อมตัดผลลัพธ์ที่ซ้ำกันออก |
| [`track`](#track) | ดูรายละเอียดของเพลง และเพลงอื่นที่ชื่อตรงกัน |
| [`artist`](#artist) | ดูข้อมูลศิลปิน สรุปจำนวนผลงาน และรายการผลงาน |
| [`album`](#album) | ดูรายชื่อเพลงและความยาวรวมของอัลบั้ม |

## เริ่มต้นใช้งาน

### 1. ติดตั้งสิ่งที่ต้องใช้

- [Git](https://git-scm.com/downloads)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (แนะนำ) หรือ Python 3.10 ขึ้นไป

แล้ว clone โปรเจกต์

```bash
git clone https://github.com/DaybreakList/spotify-command-line.git
cd spotify-command-line
```

### 2. ขอ API key จาก Spotify

1. เข้า <https://developer.spotify.com/dashboard> แล้วล็อกอินด้วยบัญชี Spotify
2. กด **Create app** ใส่ชื่อและคำอธิบายอะไรก็ได้, Redirect URI ใส่ `http://127.0.0.1:8888/callback`
   (โปรแกรมนี้ไม่ได้ใช้ แต่ฟอร์มบังคับกรอก), เลือก **Web API** แล้วบันทึก
3. เปิด app ที่สร้าง → **Settings** → คัดลอก **Client ID** และกด **View client secret**

### 3. ตั้งค่า environment variables

คัดลอกไฟล์ตัวอย่าง

```bash
# macOS / Linux / PowerShell / Git Bash
cp .env.example .env

# Windows (Command Prompt)
copy .env.example .env
```

แล้วเปิดไฟล์ `.env` ใส่ค่าของตัวเอง

| ตัวแปร | ความหมาย | จำเป็น |
|---|---|---|
| `SPOTIFY_CLIENT_ID` | Client ID จากข้อ 2 | ใช่ |
| `SPOTIFY_CLIENT_SECRET` | Client Secret จากข้อ 2 | ใช่ |
| `SPOTIFY_MARKET` | รหัสประเทศของผลลัพธ์ เช่น `TH`, `US` (ค่าเริ่มต้น `TH`) | ไม่ |

> ห้าม commit ไฟล์ `.env` ขึ้น GitHub (อยู่ใน `.gitignore` แล้ว)

### 4. รันโปรแกรม

#### แบบที่ 1: Docker (แนะนำ)

ไม่ต้องติดตั้ง Python หรือ dependency เอง แค่เปิด Docker Desktop แล้วรัน

```bash
docker compose build
docker compose run --rm spotify-cli check
```

#### แบบที่ 2: รันบนเครื่องด้วย Python

```bash
python -m venv venv

# เปิดใช้ venv (เลือกบรรทัดที่ตรงกับเครื่อง)
source venv/bin/activate      # macOS / Linux
venv\Scripts\activate         # Windows

# ติดตั้ง dependency
pip install -r requirements.txt

python -m spotify_cli check
```

ถ้าเห็น `OK: connected to Spotify API.` แปลว่าพร้อมใช้งาน

## วิธีใช้

| รันแบบ | รูปแบบคำสั่ง |
|---|---|
| Docker | `docker compose run --rm spotify-cli <command> [options]` |
| Python | `python -m spotify_cli <command> [options]` |

ตัวอย่างต่อจากนี้เขียนแบบ Docker ถ้ารันด้วย Python ให้เปลี่ยน `docker compose run --rm spotify-cli`
เป็น `python -m spotify_cli`

### help

แสดงคำสั่งทั้งหมด หรือใส่ชื่อคำสั่งต่อท้ายเพื่อดูวิธีใช้ของคำสั่งนั้น

```bash
docker compose run --rm spotify-cli help
docker compose run --rm spotify-cli help artist
```

### list

แสดงประเภทข้อมูลที่มีใน Spotify และข้อมูลที่อยู่ในแต่ละประเภท (ไม่ต้องใช้ API key)
ตอนนี้โปรแกรมมีคำสั่งสำหรับ track, artist และ album

```bash
docker compose run --rm spotify-cli list
```

### check

ทดสอบว่า API key ในไฟล์ `.env` ใช้งานได้

```bash
docker compose run --rm spotify-cli check
```

### search

ค้นหาเพลง ศิลปิน หรืออัลบั้ม

```bash
docker compose run --rm spotify-cli search "hello"
docker compose run --rm spotify-cli search "Taylor Swift" --type album -n 3
```

| ตัวเลือก | ความหมาย | ค่าเริ่มต้น |
|---|---|---|
| `query` | คำที่ต้องการค้นหา | (ต้องใส่) |
| `-t`, `--type` | ประเภทที่ค้นหา: `track`, `artist` หรือ `album` | `track` |
| `-n`, `--limit` | จำนวนผลลัพธ์ (1-10) | `10` |

```text
                      Albums matching "Taylor Swift"
┌───┬─────────────────────────────┬──────────────┬───────┬──────┬────────┐
│ # │ Album                       │ Artist       │ Type  │ Year │ Tracks │
├───┼─────────────────────────────┼──────────────┼───────┼──────┼────────┤
│ 1 │ Lover                       │ Taylor Swift │ Album │ 2019 │     18 │
│ 2 │ The Life of a Showgirl      │ Taylor Swift │ Album │ 2025 │     12 │
│ 3 │ Fearless (Taylor's Version) │ Taylor Swift │ Album │ 2021 │     26 │
└───┴─────────────────────────────┴──────────────┴───────┴──────┴────────┘
Showing 3 album(s)
```

### track

ดูรายละเอียดของเพลง และเพลงอื่นที่ชื่อตรงกัน

```bash
docker compose run --rm spotify-cli track "Yellow"
docker compose run --rm spotify-cli track "Yellow" --artist Coldplay -n 2
```

| ตัวเลือก | ความหมาย | ค่าเริ่มต้น |
|---|---|---|
| `title` | ชื่อเพลง | (ต้องใส่) |
| `-a`, `--artist` | เลือกเฉพาะเพลงของศิลปินนี้ | ทุกศิลปิน |
| `-n`, `--limit` | จำนวนเพลงอื่นที่แสดง (1-10) | `5` |

```text
┌──────────────────────────── Yellow ────────────────────────────┐
│ Artist: Coldplay                                               │
│ Album: Parachutes                                              │
│ Released: 2000-07-10                                           │
│ Length: 4:26                                                   │
│ Position: track 5 of 10                                        │
│ Spotify: https://open.spotify.com/track/3AJwUDP919kvQ9QcozQPxg │
└────────────────────────────────────────────────────────────────┘
                          Other matches
┌───┬────────┬──────────┬──────────────────────────────┬────────┐
│ # │ Title  │ Artist   │ Album                        │ Length │
├───┼────────┼──────────┼──────────────────────────────┼────────┤
│ 1 │ Yellow │ Coldplay │ Yellow                       │   4:26 │
│ 2 │ Yellow │ Coldplay │ THE BEST EVER: Time to Relax │   4:26 │
└───┴────────┴──────────┴──────────────────────────────┴────────┘
```

### artist

ดูข้อมูลศิลปิน สรุปจำนวนผลงาน ผลงานล่าสุด และรายการผลงาน

```bash
docker compose run --rm spotify-cli artist "Taylor Swift"
docker compose run --rm spotify-cli artist BTS -n 3 -t single
```

| ตัวเลือก | ความหมาย | ค่าเริ่มต้น |
|---|---|---|
| `name` | ชื่อศิลปิน | (ต้องใส่) |
| `-n`, `--limit` | จำนวนผลงานในตาราง (1-10) | `10` |
| `-t`, `--type` | ประเภทผลงานในตาราง: `album`, `single`, `appears_on`, `compilation` ใส่หลายค่าได้โดยคั่นด้วย `,` | `album,single` |

```text
┌────────────────────────────── BTS ──────────────────────────────┐
│ Albums: 24   Singles: 62   Compilations: 1                      │
│ Latest: NORMAL (2026-07-16)                                     │
│ Spotify: https://open.spotify.com/artist/3Nrfpe0tUJi4K4DXYWgMUX │
└─────────────────────────────────────────────────────────────────┘
                        Releases by BTS
┌───┬───────────────────────────┬────────┬────────────┬────────┐
│ # │ Title                     │ Type   │ Released   │ Tracks │
├───┼───────────────────────────┼────────┼────────────┼────────┤
│ 1 │ NORMAL                    │ Single │ 2026-07-16 │      5 │
│ 2 │ Come Over                 │ Single │ 2026-06-12 │      1 │
│ 3 │ SWIM (Spring Waves Remix) │ Single │ 2026-04-17 │      3 │
└───┴───────────────────────────┴────────┴────────────┴────────┘
```

### album

ดูรายชื่อเพลงและความยาวรวมของอัลบั้ม ถ้าเจอหลายอัลบั้มจะมีเมนูให้เลือก
(กดลูกศรหรือตัวเลข แล้วกด Enter)

```bash
docker compose run --rm spotify-cli album "Merry Christmas"
docker compose run --rm spotify-cli album "HIT ME HARD AND SOFT" --artist "Billie Eilish"
```

| ตัวเลือก | ความหมาย | ค่าเริ่มต้น |
|---|---|---|
| `name` | ชื่ออัลบั้ม | (ต้องใส่) |
| `-a`, `--artist` | ชื่อศิลปิน ช่วยเลือกให้ถูกเมื่อมีหลายอัลบั้มชื่อเดียวกัน | ทุกศิลปิน |

```text
╔═══════════════════ 🎄 HIT ME HARD AND SOFT 🎄 ═══════════════════╗
║                                                                  ║
║  Artist: Billie Eilish                                           ║
║  Type: Album   Released: 2024-05-17                              ║
║  Tracks: 10   Total length: 43 min 50 sec                        ║
║  Spotify: https://open.spotify.com/album/7aJuG4TFXa2hmE4z1yxc3n  ║
║                                                                  ║
╚══════════════════════ ❄ Merry Christmas ❄ ═══════════════════════╝
```

(ตามด้วยตารางรายชื่อเพลงทั้งหมดในอัลบั้ม)

## แก้ปัญหาที่พบบ่อย

| ข้อความ | สาเหตุและวิธีแก้ |
|---|---|
| `Missing SPOTIFY_CLIENT_ID or SPOTIFY_CLIENT_SECRET` | ยังไม่มีไฟล์ `.env` หรือยังไม่ได้ใส่ค่า ดู[ข้อ 3](#3-ตั้งค่า-environment-variables) |
| `Login to Spotify API failed` | Client ID หรือ Client Secret ไม่ถูกต้อง ให้คัดลอกจาก Spotify Dashboard ใหม่ |
| `Too many requests to Spotify (rate limit)` | เรียก API ถี่เกินไป ให้รอตามเวลาที่แจ้ง หรือใช้ API key ของ app อื่น |
| `Network error: could not reach Spotify` | ต่ออินเทอร์เน็ตไม่ได้ |
| `failed to connect to the docker API` | ยังไม่ได้เปิด Docker Desktop |

ข้อจำกัดของ Spotify app แบบ Development Mode: ขอข้อมูลได้ไม่เกิน 10 รายการต่อครั้ง
และไม่ได้รับข้อมูลบางอย่าง เช่น ยอดผู้ติดตาม ความนิยม และเพลงยอดนิยมของศิลปิน

## โครงสร้างโปรเจกต์

```text
spotify_cli/
  __main__.py        จุดเริ่มโปรแกรม (python -m spotify_cli)
  cli.py             อ่านคำสั่งที่ผู้ใช้พิมพ์ และจัดการ error
  client.py          เชื่อมต่อ Spotify API ด้วยค่าใน .env
  display.py         ฟังก์ชันช่วยแสดงผล
  commands/
    __init__.py      รายชื่อคำสั่งทั้งหมด (COMMANDS)
    _template.py     แม่แบบสำหรับเพิ่มคำสั่งใหม่
    help.py, list.py, check.py
    search.py, track.py, artist.py, album.py
Dockerfile           วิธีสร้าง Docker image
compose.yml          วิธีรันด้วย Docker Compose
requirements.txt     dependency ของ Python
.env.example         ตัวอย่างไฟล์ .env
```

## เครื่องมือที่ใช้

- [Python](https://www.python.org/) ภาษาที่ใช้เขียน (Docker image ใช้ Python 3.13)
- [Spotify Web API](https://developer.spotify.com/documentation/web-api) แหล่งข้อมูล
- [Spotipy](https://spotipy.readthedocs.io/) เรียก Spotify API
- [Rich](https://rich.readthedocs.io/) แสดงตารางและสีใน terminal
- [questionary](https://questionary.readthedocs.io/) เมนูเลือกอัลบั้ม
- [python-dotenv](https://pypi.org/project/python-dotenv/) อ่านไฟล์ `.env`
- [Docker](https://www.docker.com/) รันโปรแกรมได้เหมือนกันทุกเครื่อง

## การทำงานร่วมกัน

ใช้ [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)

1. แตก branch จาก `main` โดยตั้งชื่อตามคำสั่ง เช่น `list`, `search`, `artist`
2. คัดลอก `spotify_cli/commands/_template.py` มาเขียนเป็นคำสั่งใหม่ แล้วเพิ่มใน `COMMANDS` ที่ `commands/__init__.py`
3. push แล้วเปิด Pull Request เข้า `main` และ merge เมื่อเพื่อน approve อย่างน้อย 1 คน

## สมาชิกและหน้าที่

| เลขทะเบียน | ชื่อ | GitHub | คำสั่งที่ทำ | รายละเอียดงาน |
|---|---|---|---|---|
| 6710615037 | Kitthikan Metheekulsumet | [@hansera1](https://github.com/hansera1) | `help`, `list`, `check`, `search` | วางโครงสร้างโปรเจกต์ ตั้งค่า Docker เชื่อมต่อ Spotify API และทำระบบค้นหา |
| 6710685030 | Punnawich Sootthimoke | [@Gj-345](https://github.com/Gj-345) | `artist` | ข้อมูลศิลปิน สรุปและรายการผลงาน และการแจ้งเตือนเมื่อเรียก API ถี่เกินไป |
| 6710615227 | Rawirot Manakid | [@Rawirot-ux](https://github.com/Rawirot-ux) | `album` | รายชื่อเพลงและความยาวรวมของอัลบั้ม และเมนูเลือกอัลบั้ม |
| 6710615193 | Pooripat Sainatr | [@DaybreakList](https://github.com/DaybreakList) | `track` | รายละเอียดของเพลงและเพลงอื่นที่ชื่อตรงกัน และเป็นเจ้าของ repository |

## License

โปรเจกต์นี้ใช้ [MIT License](LICENSE)
