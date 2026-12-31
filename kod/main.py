import json
import os
import re
import sqlite3
from datetime import datetime

import joblib
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

# Kod nereden başlatılırsa başlatılsın kendi klasöründe çalışsın
os.chdir(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(title="SQL Injection Tespiti")

# Notebook'ta kaydettiğimiz model dosyaları
model = joblib.load("model/model.pkl")
vectorizer = joblib.load("model/vectorizer.pkl")
if hasattr(model, "n_jobs"):
    model.n_jobs = 1
with open("model/metrikler.json", encoding="utf-8") as f:
    metrikler = json.load(f)

# Şüpheli unsurlar: (açıklama, aranan kalıp, puan)
KURALLAR = [
    ("Her zaman doğru koşul (OR 1=1 gibi)", r"\b(?:or|and)\b\s*\(*\s*['\"]?(\w+)['\"]?\s*=\s*['\"]?\1\b", 3),
    ("UNION SELECT ile veri çekme", r"\bunion\b\s+(?:all\s+)?select\b", 3),
    ("Tablo silme veya değiştirme", r";\s*(?:drop|delete|update|insert|alter|truncate)\b", 3),
    ("Zaman gecikmesi (SLEEP, WAITFOR)", r"\b(?:sleep|pg_sleep|benchmark)\s*\(|\bwaitfor\s+delay\b", 3),
    ("Sistem komutu veya sistem tablosu", r"\bxp_\w+|\binformation_schema\b|\bsysobjects\b", 3),
    ("Tırnakla sorguyu kırma", r"['\"]\s*\)*\s*(?:or|and|union|;|--|#)", 2),
    ("SQL yorum işareti", r"--|/\*|#\s*$", 1),
]

DB = "gecmis.db"


def db_calistir(sql, degerler=()):
    con = sqlite3.connect(DB)
    try:
        con.row_factory = sqlite3.Row
        satirlar = [dict(s) for s in con.execute(sql, degerler).fetchall()]
        con.commit()
        return satirlar
    finally:
        con.close()


db_calistir("""CREATE TABLE IF NOT EXISTS gecmis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sorgu TEXT, saldiri INTEGER, guven REAL, tehlike TEXT, unsurlar TEXT, tarih TEXT)""")


class Istek(BaseModel):
    sorgu: str = Field(min_length=1, max_length=5000)


def unsur_bul(sorgu):
    bulunan, puan = [], 0
    for ad, kalip, p in KURALLAR:
        eslesme = re.search(kalip, sorgu, re.IGNORECASE)
        if eslesme:
            bulunan.append({"ad": ad, "parca": eslesme.group(0).strip()})
            puan += p
    return bulunan, puan


# Yazarken çalışan hızlı kontrol: model kullanmaz, sadece kurallara bakar
@app.post("/api/on-kontrol")
def on_kontrol(istek: Istek):
    unsurlar, puan = unsur_bul(istek.sorgu)
    seviye = "tehlikeli" if puan >= 3 else "supheli" if puan >= 1 else "temiz"
    return {"seviye": seviye, "unsurlar": unsurlar}


# Tam analiz: model karar verir, sonuç geçmişe kaydedilir
@app.post("/api/analiz")
def analiz(istek: Istek):
    olasilik = float(model.predict_proba(vectorizer.transform([istek.sorgu]))[0][1])
    saldiri = olasilik >= 0.5
    guven = round((olasilik if saldiri else 1 - olasilik) * 100, 1)
    unsurlar, puan = unsur_bul(istek.sorgu)

    if not saldiri:
        # Model normal dese bile güçlü bir şüpheli unsur varsa uyar
        tehlike = "Orta" if puan >= 3 else "Düşük"
    elif puan >= 3 or olasilik >= 0.9:
        tehlike = "Yüksek"
    else:
        tehlike = "Orta"

    tarih = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db_calistir(
        "INSERT INTO gecmis (sorgu, saldiri, guven, tehlike, unsurlar, tarih) VALUES (?, ?, ?, ?, ?, ?)",
        (istek.sorgu, int(saldiri), guven, tehlike, json.dumps(unsurlar, ensure_ascii=False), tarih))
    return {"sorgu": istek.sorgu, "saldiri": saldiri, "guven": guven,
            "tehlike": tehlike, "unsurlar": unsurlar, "tarih": tarih}


@app.get("/api/gecmis")
def gecmis_listele():
    satirlar = db_calistir("SELECT * FROM gecmis ORDER BY id DESC")
    for s in satirlar:
        s["saldiri"] = bool(s["saldiri"])
        s["unsurlar"] = json.loads(s["unsurlar"])
    return satirlar


@app.delete("/api/gecmis")
def gecmis_temizle():
    db_calistir("DELETE FROM gecmis")
    return {"mesaj": "Geçmiş temizlendi"}


@app.get("/api/modeller")
def modeller():
    return metrikler


# Web arayüzü (bir sonraki adımda dolduracağız)
app.mount("/", StaticFiles(directory="static", html=True, check_dir=False), name="static")

# Dosya doğrudan çalıştırılınca sunucuyu aç
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
