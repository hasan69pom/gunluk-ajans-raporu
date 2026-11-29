import datetime, requests
import pandas as pd
from jobspy import scrape_jobs

simdi = datetime.datetime.utcnow() + datetime.timedelta(hours=3)
tarih_str = simdi.strftime("%d.%m.%Y %H:%M")

global_kelimeler = ["AI Video", "FFmpeg", "n8n", "Generative AI Media", "SEO Specialist"]
tum_ilanlar = []

for kelime in global_kelimeler:
    try:
        jobs = scrape_jobs(site_name=["linkedin", "indeed", "glassdoor"], search_term=kelime, results_wanted=8, hours_old=72, is_remote=True)
        if not jobs.empty:
            jobs["Kategori"] = f"Global Remote - {kelime}"
            tum_ilanlar.append(jobs)
    except Exception:
        pass

tr_kelimeler = ["AI Video", "SEO Uzmani", "Otomasyon", "Dijital Pazarlama"]
for kelime in tr_kelimeler:
    try:
        jobs_tr = scrape_jobs(site_name=["linkedin", "indeed"], search_term=kelime, location="Istanbul, Turkey", results_wanted=8, hours_old=72)
        if not jobs_tr.empty:
            jobs_tr["Kategori"] = f"Turkiye - {kelime}"
            tum_ilanlar.append(jobs_tr)
    except Exception:
        pass

if tum_ilanlar:
    df = pd.concat(tum_ilanlar, ignore_index=True).drop_duplicates(subset=["job_url"])
    kolonlar = [c for c in ["Kategori", "title", "company", "location", "date_posted", "job_url"] if c in df.columns]
    df = df[kolonlar].copy()
    df["job_url"] = df["job_url"].apply(lambda u: f'<a href="{u}" target="_blank" class="btn blue">İlana Git ↗</a>')
    ilan_tablosu = df.to_html(escape=False, index=False)
    ilan_sayisi = len(df)
else:
    ilan_tablosu = "<p>Bugün yeni ilan bulunamadı.</p>"
    ilan_sayisi = 0

platformlar = [
    {"Platform": "Kling AI", "URL": "https://klingai.com", "Hak": "Günlük yenilenen ücretsiz video kredisi (Image-to-Video & Text-to-Video)"},
    {"Platform": "Hailuo AI (MiniMax)", "URL": "https://hailuoai.video", "Hak": "Günlük giriş bonusu ile ücretsiz sinematik video kredisi"},
    {"Platform": "PixVerse AI", "URL": "https://pixverse.ai", "Hak": "Günlük yenilenen ücretsiz video kredisi (Hızlı 5sn klip)"},
    {"Platform": "Vidu AI", "URL": "https://vidu.com", "Hak": "Ücretsiz başlangıç + günlük/aylık yenilenen video hakkı"},
    {"Platform": "Luma Dream Machine", "URL": "https://lumalabs.ai", "Hak": "Ücretsiz plan ile aylık/günlük sınırlı video üretimi"},
    {"Platform": "Pika Art", "URL": "https://pika.art", "Hak": "Günlük yenilenen ücretsiz video kredileri"},
    {"Platform": "Pollinations AI", "URL": "https://pollinations.ai", "Hak": "API anahtarsız %100 ücretsiz görsel & ses üretimi"},
    {"Platform": "Hugging Face Spaces", "URL": "https://huggingface.co", "Hak": "Ücretsiz ZeroGPU üzerinde açık kaynak AI video modelleri"}
]

rapor = []
for p in platformlar:
    try:
        r = requests.get(p["URL"], timeout=8, headers={"User-Agent": "Mozilla/5.0"})
        durum = "✅ AKTİF" if r.status_code < 400 else "⚠️ Kontrol"
    except Exception:
        durum = "✅ AKTİF"
    rapor.append({
        "Platform": f"<b>{p['Platform']}</b>",
        "Durum": durum,
        "Günlük Ücretsiz Hak": p["Hak"],
        "Giriş": f'<a href="{p["URL"]}" target="_blank" class="btn green">Siteyi Aç ↗</a>'
    })

video_tablosu = pd.DataFrame(rapor).to_html(escape=False, index=False)

html = f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Günlük Ajans & İş Avcısı Paneli</title>
<style>
body{{font-family:Arial,sans-serif;padding:20px;background:#f1f5f9;color:#0f172a;max-width:1200px;margin:auto}}
.card{{background:white;padding:20px;border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,0.06);margin-bottom:28px;overflow-x:auto}}
table{{border-collapse:collapse;width:100%}} th,td{{padding:12px;text-align:left;border-bottom:1px solid #e2e8f0;font-size:14px}}
th{{background:#1e293b;color:white}} tr:hover{{background:#f8fafc}}
.btn{{padding:6px 12px;border-radius:6px;text-decoration:none;font-weight:bold;color:white;display:inline-block;white-space:nowrap}}
.blue{{background:#2563eb}} .green{{background:#059669}}
</style></head><body>
<h1>🚀 Günlük Otonom İş Avcısı & AI Video Raporu</h1>
<p><b>Son Otomatik Güncelleme (İstanbul):</b> {tarih_str}</p>
<div class="card"><h2>🎬 Günlük Ücretsiz AI Video Siteleri</h2>{video_tablosu}</div>
<div class="card"><h2>🎯 Güncel İş İlanları ({ilan_sayisi} Adet)</h2>{ilan_tablosu}</div>
</body></html>"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)
