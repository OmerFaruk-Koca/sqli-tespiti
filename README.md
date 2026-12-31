# Makine Öğrenmesiyle SQL Injection Tespiti

Web uygulamasına gelen sorguların SQL Injection içerip içermediğini tespit eden sistem. SQLiV3 veri seti incelendi, Lojistik Regresyon, Naive Bayes ve Random Forest karşılaştırıldı. En iyi model Random Forest (F1 = 0,9947). Arka uç FastAPI, arayüz HTML/JavaScript.

## Kurulum

```
python -m pip install fastapi uvicorn scikit-learn joblib pandas matplotlib
```

## Çalıştırma

```
python -m uvicorn main:app --reload
```

Tarayıcıda http://127.0.0.1:8000 adresini açın.

## Dosyalar

- analiz.ipynb: veri analizi ve model eğitimi
- main.py: arka uç servis
- static/index.html: web arayüzü
- model/: kaydedilen model ve metrikler
- data/: veri seti