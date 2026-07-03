# PDF AI Asistanı

PDF AI Asistanı, kullanıcıların bir veya birden fazla PDF yükleyip bu PDF'ler hakkında local yapay zekâ modeliyle soru sorabilmesini sağlayan bir RAG web uygulamasıdır.

Bu proje OpenAI API kullanmaz. Cevap üretme ve embedding işlemleri Ollama üzerinden local olarak çalışır.

## Özellikler

- Çoklu PDF yükleme
- Yüklenen PDF'leri listeleme
- PDF silme
- PDF metnini çıkarma
- Metni parçalara bölme
- Local embedding modeli ile anlam araması
- Local LLM ile belgeye dayalı cevap üretme
- Cevap için kaynak PDF ve bölüm bilgisi gösterme
- Kullanıcı dostu web arayüzü
- Yükleme ve cevap bekleme göstergeleri

## Kullanılan Teknolojiler

- Python
- FastAPI
- HTML
- CSS
- JavaScript
- Ollama
- Qwen2.5
- Nomic Embed Text
- pypdf


<img width="687" height="909" alt="1" src="https://github.com/user-attachments/assets/2a254cd1-4f68-44cd-97f7-353c0f7ddfb8" />
<img width="679" height="904" alt="2" src="https://github.com/user-attachments/assets/e77806d3-272a-4887-88d0-81dc87c20235" />




## Kurulum

Projeyi indirdikten sonra sanal ortam oluştur:

```bash
python -m venv venv
venv\Scripts\activate

Gerekli paketleri yükle:

pip install -r requirements.txt

Ollama modellerini indir:

ollama pull qwen2.5:3b
ollama pull nomic-embed-text-v2-moe

Uygulamayı çalıştır:

uvicorn app.main:app --reload

Tarayıcıdan aç:

http://127.0.0.1:8000

Kullanım

PDF dosyalarını seç.
PDF'leri yükle.
Sistem PDF metnini okur ve embedding oluşturur.
Soru kutusuna PDF'lerle ilgili sorun yaz.
Sistem ilgili PDF bölümlerini bulur.
Local model cevap üretir.
Cevap altında kaynak dosya ve bölüm bilgileri gösterilir.
Notlar
Bu proje OpenAI API kullanmaz.
PDF verileri local ortamda işlenir.
Sayfa yenilendiğinde yüklenen PDF'ler temizlenir.
Taranmış veya görsel PDF'lerde metin çıkarma başarısı düşük olabilir.
Cevap kalitesi kullanılan local modele ve bilgisayar gücüne bağlıdır.
Proje Amacı

Bu proje; FastAPI, local LLM, embedding, vector search ve RAG mantığını öğrenmek için geliştirilmiştir.

