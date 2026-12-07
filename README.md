# Neo-Brutalist Developer Portfolio (Django + Supabase + Vercel)

A database-driven developer portfolio built with **Django 5**, **Django Templates**, **HTML5/CSS3/Vanilla JS**, **Supabase PostgreSQL**, **Supabase Storage**, and **Vercel** Python serverless hosting.

## Features

- **Neo-Brutalist UI**: `#F5F1E8` / `#FFE500` / `#111111` light & dark themes with `Space Grotesk` and `Space Mono`, thick borders, hard offset shadows, `localStorage` theme persistence (no flash), and `prefers-reduced-motion` support.
- **6 Database-Driven Sections**: Home/Hero, Skills (grouped by category), Projects (featured first + detail modal), Certifications, Resume (single active PDF), and Contact (CSRF + honeypot + rate limiting).
- **Custom Django Admin CMS (`/admin/`)**: Overview dashboard with project/skill/certification/message/resume/analytics counts, bulk actions, and full CRUD.
- **Supabase Integration**: PostgreSQL via `DATABASE_URL` (Transaction Pooler + SSL) and `portfolio-media` Supabase Storage bucket.
- **First-Party Analytics**: Privacy-safe daily hashed visitor tracking (page views, project clicks, resume downloads, contact submissions) with no raw IP storage.
- **SEO & Security**: Dynamic meta/OG/Twitter tags, Schema.org `Person` JSON-LD, `/sitemap.xml`, `/robots.txt`, secure cookies, HSTS, and upload type/size validation.

## Local Development

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Fill in .env (for local SQLite dev, set DEBUG=True and leave DATABASE_URL blank)
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_portfolio
python manage.py runserver
```

## Vercel + Supabase Deployment

1. Create a Supabase project and a public Storage bucket named `portfolio-media`.
2. Set the following Environment Variables in Vercel:
   - `SECRET_KEY`
   - `DEBUG=False`
   - `DATABASE_URL` (Supabase Transaction Pooler URL on port `6543`)
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `SUPABASE_STORAGE_BUCKET=portfolio-media`
   - `SITE_URL` (e.g. `https://gokulbijoy.vercel.app`)
   - `ALLOWED_HOSTS=.vercel.app,gokulbijoy.vercel.app`
   - `CSRF_TRUSTED_ORIGINS=https://*.vercel.app,https://gokulbijoy.vercel.app`
3. Run one-time migrations against Supabase PostgreSQL from your local machine (with `DATABASE_URL` set in `.env`):
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py seed_portfolio
   ```
4. Push to GitHub (`main` branch); Vercel builds `config/wsgi.py` and `build_files.sh` automatically.
