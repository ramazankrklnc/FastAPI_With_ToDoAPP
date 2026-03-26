# ToDoGemini (FastAPI)

Bu proje, kullanıcı girişi (JWT tabanlı `access_token` cookie) ile korunan bir Todo uygulamasıdır. Todo oluşturma/içerik üretimi için Google Gemini API kullanır.

## Özellikler

- FastAPI ile web uygulaması
- Kullanıcı kaydı ve giriş
- `access_token` cookie ile korumalı Todo sayfaları
- Todo CRUD sayfaları (listeleme, ekleme, düzenleme, silme)
- Gemini ile todo açıklamasını Türkçe daha detaylı hale getirme
- Basit veritabanı: SQLite (`ToDoAI_App.db`)

## Gereksinimler

- Python 3.10+ (tercihen)
- Çalıştırma için pip
- Google Gemini API anahtarı (`GOOGLE_API_KEY`)

## Kurulum

1. Proje klasörüne geç:
   ```powershell
   cd "C:\Users\ASUS\OneDrive\Masaüstü\Web Uygulamaları Geliştirme\ToDoGemini"
   ```

2. Sanal ortamı (varsa) aktive et:
   ```powershell
   & ".\.venv\Scripts\Activate.ps1"
   ```

3. Bağımlılıkları kur:
   ```powershell
   python -m pip install -r requirements.txt
   ```

## Yapılandırma (`.env`)

Kök dizinde bir `.env` dosyası oluşturup şu değişkeni tanımlayın:

```env
GOOGLE_API_KEY=YOUR_KEY_HERE
```

> Not: `.env` dosyasını repoya commit etmeyin.

## Çalıştırma

### Direkt `uvicorn`

```powershell
uvicorn main:app --reload --port 8080
```

Uygulama:
- `http://127.0.0.1:8080/`

## URL / Route Bilgisi

Ana redirect:
- `GET /` -> `302` ile `/todo/todo-page`

Auth:
- `GET /auth/login-page` (login sayfası)
- `GET /auth/login_page` (uyumluluk alias)
- `GET /auth/register-page` (register sayfası)
- `POST /auth/` (kullanıcı kaydı)
- `POST /auth/token` (giriş -> `access_token` döner)

Todo (cookie ile korumalı):
- `GET /todo/todo-page` (listeleme)
- `GET /todo/add-todo-page` (ekleme sayfası)
- `GET /todo/edit-todo-page/{todo_id}` (düzenleme sayfası)

Todo API (JS tarafından çağrılır):
- `POST /todo/todo` (todo oluşturma)
- `PUT /todo/todo/{todo_id}` (todo güncelleme)
- `DELETE /todo/todo/{todo_id}` (todo silme)

## Veritabanı

`database.py` varsayılan olarak şu bağlantıyı kullanır:
- SQLite: `./ToDoAI_App.db`

Uygulama `main.py` içinde otomatik olarak tabloları oluşturur:
- `Base.metadata.create_all(bind=engine)`

## Notlar / İpuçları

- Login sonrası tarayıcı `access_token` cookie’sini alır. Token yoksa/bozuksa korumalı sayfalardan login’e yönlendirilir.
- Todo açıklaması Gemini ile üretildiği için `GOOGLE_API_KEY` olmadan açıklama üretimi çalışmayabilir.

