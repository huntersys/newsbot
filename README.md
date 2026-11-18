AI News Telegram Bot — ikki tilli YouTube Video Generator
Biz mavjud AI News Telegram Bot'ni kengaytirib, har bir tanlangan AI yangiligidan ingliz va o‘zbek tillarida 5–10 daqiqalik, ovozli, vizualli va subtitrli YouTube videolar yaratadigan tizim ishlab chiqamiz.

Asosiy tamoyil: mavjud RSS, SQLite, yangiliklarni filtrlash va Telegram integratsiyasini saqlaymiz. Video generatorni alohida modul sifatida qo‘shamiz, shunda hozirgi bot ishlashda davom etadi.
1. Maqsadli workflow
1. News ingestion

RSS → deduplication → AI relevance filter

2. Research & fact checking

Asl manba, qo‘shimcha manbalar, faktlar va iqtiboslar

3. Bitta tasdiqlangan mazmun

Structured story brief — ikkala til uchun umumiy faktlar

English

Script + voice + captions


O‘zbekcha

Tarjima + voice + subtitr



4. Video rendering

Visual scenes + voice-over + subtitles + FFmpeg

5. Telegram review

Preview → Approve / Reject / Regenerate

6. YouTube upload

Inglizcha va o‘zbekcha videolar alohida yuklanadi


Muhim dizayn qarori: inglizcha va o‘zbekcha videolar bitta tekshirilgan story brief asosida yaratiladi. Bu ikki tilda turli faktlar, raqamlar yoki da’volar paydo bo‘lish ehtimolini kamaytiradi.

Dastlab har bir til uchun alohida MP4 yaratamiz. Keyinchalik bir YouTube videosiga ko‘p tilli audio treklar qo‘shishni ham o‘rganishimiz mumkin, lekin u alohida tekshiriladigan imkoniyat bo‘ladi.
2. Mavjud kodni saqlaydigan Python arxitekturasi
Avvalgi loyiha kontekstida quyidagi komponentlar mavjud: app.py, config.py, database.py, collectors/rss.py, processing/deduplicate.py, processing/filter.py, storage/sqlite.py, telegram/formatter.py va telegram/bot.py. RSS collector Article obyektlarini qaytaradi, SQLite esa articles jadvalida yangiliklarni saqlaydi. 

Shuning uchun mavjud fayllarni qayta yozish o‘rniga yangi video_generator/ modulini qo‘shamiz.


Tavsiya etiladigan loyiha tuzilishi
ai_news_bot/
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── .env
│
├── collectors/
│   └── rss.py
├── processing/
│   ├── deduplicate.py
│   └── filter.py
├── storage/
│   └── sqlite.py
├── telegram/
│   ├── bot.py
│   └── formatter.py
│
├── video_generator/             # Yangi modul
│   ├── __init__.py
│   ├── orchestrator.py          # Pipeline boshqaruvi
│   ├── models.py                # Pydantic ma'lumot modellari
│   ├── research.py              # Manbalar va faktlar
│   ├── script_writer.py         # EN va UZ ssenariylari
│   ├── scene_planner.py         # Kadrlar rejasi
│   ├── visual_provider.py       # Rasm, grafik, vizual
│   ├── tts.py                   # Ovoz yaratish
│   ├── subtitles.py             # SRT/VTT subtitrlar
│   ├── renderer.py              # FFmpeg orqali montaj
│   ├── thumbnail.py             # Thumbnail yaratish
│   ├── quality_check.py         # Video va faktlar tekshiruvi
│   └── youtube_uploader.py      # YouTube API
│
├── storage/
│   ├── sqlite.py                # Mavjud saqlash qatlami
│   └── video_repository.py      # Yangi video jadvallari
│
├── tests/
│   ├── test_script_writer.py
│   ├── test_subtitles.py
│   ├── test_renderer.py
│   └── test_approval.py
│
└── data/
    ├── audio/
    ├── visuals/
    ├── subtitles/
    ├── renders/
    └── thumbnails/


Bu boshlang‘ich taklif. Ishni boshlashdan oldin joriy repository tuzilishini tekshirib, mavjud papkalarni takrorlamaymiz va hozirgi import yo‘llarini buzmaymiz.
3. Har bir modulning vazifasi
Modul	Vazifasi
orchestrator.py	Barcha bosqichlarni kerakli tartibda ishga tushiradi
research.py	Asl manbalarni tekshiradi, faktlarni ajratadi
script_writer.py	Inglizcha va o‘zbekcha ssenariylarni yaratadi
scene_planner.py	Ssenariyni vaqtli vizual sahnalarga ajratadi
visual_provider.py	Diagramma, screenshot va boshqa mos vizuallarni tayyorlaydi
tts.py	Har bir til uchun ovoz yaratadi
subtitles.py	Ovoz vaqtiga mos subtitrlar tayyorlaydi
renderer.py	Barcha elementlarni 16:9 MP4 formatida birlashtiradi
quality_check.py	Davomiylik, ovoz, subtitr va fayllarni tekshiradi
youtube_uploader.py	Tasdiqlangan videoni YouTube'ga yuklaydi

Nega orchestrator.py alohida bo‘lishi kerak? Chunki ssenariy yozish, TTS va render kabi amallarni bir-biridan mustaqil sinash, xato bo‘lgan bosqichdan davom ettirish va xarajatlarni kuzatish osonlashadi.
4. Ma'lumotlar bazasi: mavjud articles jadvalini o‘zgartirmasdan kengaytirish
Mavjud articles jadvalini saqlaymiz. Video uchun alohida jadvallar qo‘shamiz.
articles
Existing

Yangilikning sarlavhasi, URL manzili, manbasi, sanasi va tavsifi.


video_jobs
New

Har bir yangilik uchun job identifikatori, holati, xatolari, qayta urinishlar va tasdiqlash holati.


video_assets
New

Har bir til uchun ssenariy, audio, subtitr, MP4, thumbnail va YouTube video ID.


Boshlang‘ich sxema:
CREATE TABLE IF NOT EXISTS video_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'queued',
    error_message TEXT,
    retry_count INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (article_id) REFERENCES articles(id)
);

CREATE TABLE IF NOT EXISTS video_assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL,
    language TEXT NOT NULL CHECK(language IN ('en', 'uz')),
    script_json TEXT,
    audio_path TEXT,
    subtitle_path TEXT,
    video_path TEXT,
    thumbnail_path TEXT,
    youtube_video_id TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    FOREIGN KEY (job_id) REFERENCES video_jobs(id),
    UNIQUE(job_id, language)
);


video_jobs bitta yangilikni boshqaradi; video_assets esa uning inglizcha va o‘zbekcha variantlarini alohida kuzatadi. UNIQUE(job_id, language) bitta job uchun bir tilda takroriy asset yozilishining oldini oladi.

Ishlab chiqarishdan oldin SQLite foreign key'larini yoqish, mavjud database.py bilan moslashtirish va parallel joblar uchun transaction ishlatish kerak. Hozircha yangi jadvallarni yaratish kifoya; mavjud maqolalar jadvalini migratsiya qilish talab etilmaydi.
5. Video ssenariysini qanday yaratamiz?
LLM faqat oddiy matn qaytarmaydi. U strukturali JSON yaratadi, undan keyingi modullar foydalanadi.

Masalan, script_writer.py natijasi quyidagicha bo‘lishi mumkin:
from pydantic import BaseModelfrom typing import Literalclass Scene(BaseModel):    narration: str    visual_type: Literal[        "headline",        "diagram",        "code",        "chart",        "illustration"    ]    visual_prompt: str    duration_seconds: intclass VideoScript(BaseModel):    language: Literal["en", "uz"]    title: str    hook: str    scenes: list[Scene]    conclusion: str    source_urls: list[str]



Bu soddalashtirilgan dastlabki model. Keyinchalik narration uchun vaqt belgilari, talaffuz ko‘rsatmalari, subtitr segmentlari va har bir faktning manbasini ham qo‘shamiz.
Ssenariy yaratish qoidalari
- Inglizcha va o‘zbekcha ssenariylar tabiiy eshitilishi kerak; so‘zma-so‘z tarjima shart emas.
- Raqamlar, sanalar, benchmark natijalari va texnik atamalar manba bilan tekshiriladi.
- Yangilikdagi faktlar va modelning o‘z tahlili aniq ajratiladi.
- 5–10 daqiqa davomiylik so‘zlar soni bilan emas, haqiqiy audio davomiyligi bilan tekshiriladi.
- Har bir muhim da'vo uchun manba saqlanadi.
6. Audio, vizual va subtitrlarni yaratish

A. Voice-over — TTS

Har bir til uchun alohida ovoz yaratamiz. Inglizcha va o‘zbekcha matnlar bir xil TTS modelida bir xil sifatda chiqadi deb taxmin qilmaymiz: o‘zbekcha talaffuzni real namunalar bilan tekshiramiz.

Tavsiya: avval bitta ovoz provayderi bilan boshlash, keyin kerak bo‘lsa muqobil provayder qo‘shish.




B. Vizual sahnalar

Har bir sahnaga mos diagramma, kod namunasi, grafik, yangilik sarlavhasi yoki original illustratsiya tayyorlanadi. Bir xil fonli slaydlarni takrorlashdan qochamiz.

Dastlab vizuallarni Python va SVG yordamida yaratish, keyin zarur joylarda AI-generated tasvirlardan foydalanish mumkin.




C. Subtitrlar

SRT yoki WebVTT fayli yaratiladi. Har bir segment ovozga mos vaqt bilan belgilanadi. Keyin subtitrlar videoga biriktiriladi yoki alohida trek sifatida saqlanadi.

O‘zbekcha apostroflar, Unicode belgilar va maxsus harflar to‘g‘ri chiqishi uchun font va encoding tekshiriladi.




D. FFmpeg rendering

Audio va sahnalar birlashtiriladi, subtitrlar joylashtiriladi, ovoz balandligi normallashtiriladi va yakuniy MP4 yaratiladi. Video davomiyligi audio uzunligiga mos kelishi kerak.



7. Telegram orqali tasdiqlash
Har bir video tayyor bo‘lganda Telegram bot quyidagilarni yuboradi:









AI NEWS EXPLAINER

How the New AI Model Works

English · 07:24 · MP4

Thumbnail, ssenariy va manbalar biriktiriladi.



Approve

Regenerate

Reject


Bu tasdiqlash interfeysining namunasi, mavjud botdan olingan haqiqiy screenshot emas.

Muhim xavfsizlik va boshqaruv qoidalari:
1. Faqat ruxsat berilgan Telegram user_id videoni tasdiqlay oladi.
2. Tasdiqlash tugmasi serverdagi job holati bilan tekshiriladi; eski yoki takroriy callback qayta upload qilmaydi.
3. Inglizcha va o‘zbekcha videolar mustaqil tasdiqlanadi.
4. Upload muvaffaqiyatsiz bo‘lsa, tayyor video o‘chirilmaydi va qayta urinish imkoniyati saqlanadi.
5. YouTube API credential'lari .env yoki xavfsiz credential storage'da saqlanadi; ular kodga yoki Telegram xabariga yozilmaydi.
YouTube upload uchun OAuth 2.0 va YouTube Data API ishlatiladi. Video avval private holatida yuklanishi, sarlavha, tavsif, thumbnail va kanal sozlamalari tekshirilgach nashr etilishi mumkin.
8. Bosqichma-bosqich implementatsiya rejasi

1-bosqich — Mavjud kodni audit qilish
Avval
Repository tuzilishi, Article modeli, SQLite ulanishi, Telegram Bot API va config tekshiriladi. Ishlayotgan funksiyalar uchun regression testlar yoziladi.




2-bosqich — Ssenariy generatori

Bitta maqoladan tekshirilgan story brief, inglizcha ssenariy va o‘zbekcha ssenariy yaratish. Natijalarni Pydantic orqali validatsiya qilish.




3-bosqich — Audio va subtitrlar

TTS integratsiyasi, audio davomiyligi, subtitle timing va o‘zbekcha talaffuzni tekshirish.




4-bosqich — Video rendering

16:9 format, vizual sahnalar, subtitrlar, ovoz va thumbnail. Dastlab har bir tilda bittadan test video.




5-bosqich — Telegram tasdiqlash

Preview, Approve, Reject va Regenerate callback'lari; foydalanuvchini tekshirish va job holatlarini boshqarish.




6-bosqich — YouTube upload

OAuth, metadata, thumbnail, upload holati va xatolardan tiklanish. Faqat tasdiqlangan asset'lar yuklanadi.




7-bosqich — Avtomatlashtirish

Queue, qayta urinishlar, loglar, resurslarni boshqarish, vaqtinchalik fayllarni tozalash va kerak bo‘lsa Docker worker.



9. Texnologiyalar to‘plami
Qism	Tavsiya
Backend	Mavjud Python kodi
Ma'lumot modellari	Pydantic
Database	Mavjud SQLite
LLM	Strukturali JSON chiqarishni qo‘llaydigan model
TTS	Inglizcha va o‘zbekcha ovozni sinab ko‘rgan provayder
Video montaj	FFmpeg
Grafiklar	Python + Matplotlib yoki SVG
Subtitrlar	SRT/VTT
Telegram	Mavjud Bot API integratsiyasi
YouTube	YouTube Data API + OAuth 2.0
Testlar	pytest

Birinchi versiya uchun alohida mikroservislar yoki murakkab infratuzilma kerak emas. Mavjud Python ilovasi ichida video moduli va alohida ishchi jarayon bilan boshlash yetarli. Video rendering asosiy botni bloklamasligi kerak.
10. Birinchi MVP uchun aniq mezonlar
Birinchi bosqichda quyidagi natijaga erishishni maqsad qilamiz:
- Bitta tanlangan yangilikdan inglizcha va o‘zbekcha ssenariylar.
- Har bir til uchun 5–10 daqiqalik audio va MP4.
- Ovozga mos subtitrlar va original vizual sahnalar.
- Manbalar ko‘rsatilgan YouTube sarlavhasi, tavsifi va thumbnail.
- Telegram'da alohida tasdiqlash.
- Tasdiqlanmagan video hech qachon avtomatik ravishda ommaviy nashr qilinmaydi.
- Jarayon qayta ishga tushganda mavjud natijalar saqlanadi va takroriy upload oldi olinadi.
Birinchi testda bitta yangilik va ikkita til yetarli. Keyin sifat, vaqt va xarajatni o‘lchab, ko‘proq yangiliklarni navbatga qo‘shamiz.