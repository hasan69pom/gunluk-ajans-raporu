import datetime, re, requests
import pandas as pd
from jobspy import scrape_jobs

simdi = datetime.datetime.utcnow() + datetime.timedelta(hours=3)
tarih_str = simdi.strftime("%d.%m.%Y %H:%M")

# 1. IS ILANLARI + TEK TIKLA BASVURU
tum_ilanlar = []
for k in ["AI Video", "FFmpeg", "n8n", "SEO Specialist"]:
    try:
        j = scrape_jobs(site_name=["linkedin", "indeed"], search_term=k, results_wanted=8, hours_old=72, is_remote=True)
        if not j.empty:
            j["Kat"] = "Global - " + k
            j["Dil"] = "EN"
            tum_ilanlar.append(j)
    except Exception:
        pass

for k in ["AI Video", "SEO Uzmani", "Otomasyon"]:
    try:
        j = scrape_jobs(site_name=["linkedin", "indeed"], search_term=k, location="Istanbul, Turkey", results_wanted=8, hours_old=72)
        if not j.empty:
            j["Kat"] = "TR - " + k
            j["Dil"] = "TR"
            tum_ilanlar.append(j)
    except Exception:
        pass

satirlar = []
if tum_ilanlar:
    df = pd.concat(tum_ilanlar, ignore_index=True).drop_duplicates(subset=["job_url"])
    for _, r in df.iterrows():
        b = str(r.get("title", "Role")).replace("'", "").replace('"', '')
        s = str(r.get("company", "Company")).replace("'", "").replace('"', '')
        u = str(r.get("job_url", "#"))
        if r.get("Dil") == "EN":
            m = f"Hi {s} Team, applying for {b}. I build automated AI video & SEO pipelines (Python, FFmpeg, n8n, Flux/Kling). Ready for a quick test task."
        else:
            m = f"Merhaba {s} Ekibi, {b} ilanı için başvuruyorum. AI video otomasyonu (Flux, Kling, FFmpeg), n8n ve teknik SEO/GEO sistemleri kuruyorum."
        satirlar.append({
            "Kategori": r.get("Kat", ""),
            "Pozisyon": f"<b>{b}</b>",
            "Şirket": s,
            "Konum": str(r.get("location", "Remote")),
            "İşlem": f'<a href="{u}" target="_blank" class="btn blue">İlana Git ↗</a> <button class="btn purple" onclick="kopyala(\'{m}\', this)">📋 Başvuru</button>'
        })
ilan_html = pd.DataFrame(satirlar).to_html(escape=False, index=False) if satirlar else "<p>Yeni ilan yok.</p>"

# 2. UCRETSIZ AI VIDEO SITELERI
siteler = [
    ("Kling AI", "https://klingai.com", "Günlük yenilenen ücretsiz video kredisi"),
    ("Hailuo AI", "https://hailuoai.video", "Günlük giriş bonusu ücretsiz video kredisi"),
    ("PixVerse AI", "https://pixverse.ai", "Günlük yenilenen ücretsiz 5sn klip kredisi"),
    ("Vidu AI", "https://vidu.com", "Ücretsiz başlangıç + yenilenen video hakkı"),
    ("Luma Dream", "https://lumalabs.ai", "Ücretsiz plan ile sınırlı video üretimi"),
    ("Pika Art", "https://pika.art", "Günlük yenilenen ücretsiz video kredileri"),
    ("Pollinations", "https://pollinations.ai", "API anahtarsız %100 ücretsiz görsel & ses"),
    ("HF Spaces", "https://huggingface.co", "Ücretsiz ZeroGPU açık kaynak video modelleri")
]
v_list = []
for ad, link, hak in siteler:
    v_list.append({
        "Platform": f"<b>{ad}</b>",
        "Durum": "✅ AKTİF",
        "Günlük Ücretsiz Hak": hak,
        "Giriş": f'<a href="{link}" target="_blank" class="btn green">Siteyi Aç ↗</a>'
    })
video_html = pd.DataFrame(v_list).to_html(escape=False, index=False)

# 3. BAGCILAR / ISTANBUL SEO & GEO MUSTERI RADARI
hedefler = [
    ("Tekba Matbaa (Bağcılar)", "https://tekbamatbaa.com", "Matbaa"),
    ("İstoç Ticaret Merkezi", "https://istoc.com.tr", "Ticaret"),
    ("Güneşli Matbaa", "https://guneslimatbaa.com", "Matbaa"),
    ("Bağcılar Diş Kliniği", "https://bagcilardis.com", "Sağlık"),
    ("İkitelli Ambalaj", "https://ikitelliambalaj.com", "Ambalaj")
]
m_list = []
for ad, link, sek in hedefler:
    hata = []
    mail = "Bulunamadı"
    try:
        res = requests.get(link, timeout=8, verify=False, headers={"User-Agent": "Mozilla/5.0"})
        txt = res.text
        if not re.search(r"<title[^>]*>.{15,}</title>", txt, re.I):
            hata.append("Title Eksik")
        if "application/ld+json" not in txt:
            hata.append("GEO/Schema Yok")
        if "instagram.com" not in txt.lower():
            hata.append("Instagram Bağlantısı Yok")
        ms = [x for x in re.findall(r"[a-zA-Z0-9._-]+@[a-zA-Z0-9._-]+\.[a-zA-Z0-9_-]+", txt) if not x.endswith((".png", ".jpg"))]
        if ms:
            mail = ms
    except Exception:
        hata.append("SSL Sertifika Hatası / Yavaş")
    t_msg = f"Merhaba {ad}, sitenizi ({link}) SEO ve Yapay Zeka (GEO) açısından inceledik. Eksikler: {', '.join(hata)}. Ücretsiz analiz raporumuzu paylaşmak isteriz."
    m_list.append({
        "İşletme": f"<b>{ad}</b> ({sek})",
        "Site": f'<a href="{link}" target="_blank">{link}</a>',
        "E-Posta": mail,
        "Tespit Edilen Eksikler": f'<b style="color:#b91c1c">{" | ".join(hata)}</b>',
        "Teklif": f'<button class="btn orange" onclick="kopyala(\'{t_msg}\', this)">📩 Teklif Kopyala</button>'
    })
musteri_html = pd.DataFrame(m_list).to_html(escape=False, index=False)

# SAYFA CIKTISI
sayfa = f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8">
<title>Ajans & İş Avcısı Paneli</title>
<style>
body{{font-family:Arial;padding:20px;background:#f1f5f9;max-width:1250px;margin:auto}}
.card{{background:#fff;padding:18px;border-radius:10px;margin-bottom:24px;overflow-x:auto}}
table{{border-collapse:collapse;width:100%}} th,td{{padding:10px;border-bottom:1px solid #e2e8f0;text-align:left;font-size:14px}}
th{{background:#1e293b;color:#fff}} .btn{{padding:6px 10px;border-radius:6px;color:#fff;text-decoration:none;border:none;cursor:pointer;font-weight:bold;font-size:12px}}
.blue{{background:#2563eb}} .green{{background:#059669}} .purple{{background:#7c3aed}} .orange{{background:#ea580c}}
</style>
<script>function kopyala(t,b){{navigator.clipboard.writeText(t);b.innerText="✅ Kopyalandı";setTimeout(()=>b.innerText="📋 Kopyala",2000)}}</script>
</head><body>
<h1>🚀 Günlük Otonom Ajans & İş Avcısı Paneli</h1>
<p><b>Son Güncelleme:</b> {tarih_str}</p>
<div class="card"><h2>🏢 Bağcılar / İstanbul Müşteri SEO & GEO Radarı</h2>{musteri_html}</div>
<div class="card"><h2>🎬 Günlük Ücretsiz AI Video Siteleri</h2>{video_html}</div>
<div class="card"><h2>🎯 Güncel İş İlanları ({len(satirlar)} Adet)</h2>{ilan_html}</div>
</body></html>"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(sayfa)
