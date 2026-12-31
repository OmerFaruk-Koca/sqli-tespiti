# Makine Öğrenmesiyle SQL Injection Tespiti

Web uygulamasına gelen sorguların SQL Injection içerip içermediğini tespit eden sistem. SQLiV3 veri seti incelendi, Lojistik Regresyon, Naive Bayes ve Random Forest karşılaştırıldı. En iyi model Random Forest (F1 = 0,9947). Arka uç FastAPI, arayüz HTML/JavaScript.

## Kurulum

```
python -m pip install fastapi uvicorn scikit-learn==1.10.0 joblib pandas matplotlib notebook
```

Kayıtlı model scikit-learn 1.10.0 ile oluşturuldu, başka sürümde açılmayabilir.

## Çalıştırma

```
cd kod
python -m uvicorn main:app --reload
```

Tarayıcıda http://127.0.0.1:8000 adresini açın.

Notebook'u çalıştırmak için `kod/analiz.ipynb` dosyasını açıp bütün hücreleri sırayla çalıştırın. Farklı işlemcilerde Random Forest sonuçları dördüncü ondalık basamakta değişebilir.

## Dosyalar

- kod/analiz.ipynb: veri analizi ve model eğitimi
- kod/main.py: arka uç servis
- kod/static/index.html: web arayüzü
- kod/model/: kaydedilen model ve metrikler
- kod/data/: veri seti
- ekran_goruntuleri/: grafikler ve arayüz ekranları
- rapor/: PDF rapor
