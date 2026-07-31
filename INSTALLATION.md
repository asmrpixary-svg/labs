# COMPANY OPERATING SYSTEM (COS) - KURULUM VE KULLANIM REHBERİ

Bu döküman, tamamen modüler, asenkron, olay tabanlı (Event-Driven) ve kural tabanlı (rule-based) çalışan **Company Operating System (COS)** platformunun bilgisayarınızda nasıl kurulacağını ve çalıştırılacağını adım adım açıklamaktadır.

---

## 🛠️ Sistem Gereksinimleri
- **Python:** Python 3.10 veya üzeri (Tavsiye edilen: Python 3.12)
- **Veritabanı:** SQLite3 (Python ile yerleşik olarak gelir)
- **Tarayıcı:** Google Chrome, Brave, Firefox vb. (WebSocket destekleyen herhangi bir modern tarayıcı)

---

## 📁 Dosya Yapısı
- `/company/config/settings.py`: .env tabanlı konfigürasyon yöneticisi.
- `/company/database/`: SQLite bağlantı yönetimi, veri tabanı şemaları ve otomatik ilklendirme.
- `/company/core/`: Event Bus ve loglama motoru.
- `/company/departments/`: `BaseDepartment` sınıfından türetilmiş 13 bağımsız departman.
- `/company/departments/technical/indicators/`: 24 ayrı teknik indikatör hesaplama modülü.
- `/api/main.py`: FastAPI REST API ve WebSocket yayın katmanı.
- `/dashboard/index.html`: Gerçek zamanlı grafik ve log akışı sunan web arayüzü.

---

## 🚀 Kurulum Adımları

### Adım 1: Bağımlılıkların Yüklenmesi
Sisteminizin temiz bir Python ortamında çalışması için gerekli kütüphaneleri yükleyin. Terminal veya Komut İstemi (CMD) açarak aşağıdaki komutu çalıştırın:

```bash
pip install python-dotenv fastapi uvicorn cryptography pytest pytest-asyncio httpx websockets
```

### Adım 2: Kod Tabanının Oluşturulması ve Güncellenmesi (Opsiyonel)
Eğer sıfırdan tüm dosyaları otomatik olarak derlemek veya güncellemek isterseniz, paket içinde yer alan yeniden derleme betiğini çalıştırabilirsiniz:

```bash
python rebuild_cos.py
```

### Adım 3: Veritabanının İlklendirilmesi
16 adet ilişkisel SQLite tablosunu otomatik oluşturmak ve veritabanını Write-Ahead Logging (WAL) modunda hazırlamak için aşağıdaki komutu çalıştırın:

```bash
python -m company.database.init_db
```
Bu komut, `/database/cos.db` dosyasını ve gerekli tüm tabloları başarıyla oluşturacaktır.

---

## ⚡ Çalıştırma ve Kullanım

### Adım 4: Canlı Sunucunun Başlatılması
FastAPI ve departmanların asenkron döngülerini başlatmak için aşağıdaki komutu çalıştırın:

```bash
PYTHONPATH=. uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload
```

### Adım 5: Canlı Dashboard'a Bağlanma
Sunucu başarıyla başlatıldıktan sonra tarayıcınızı açın ve şu adrese gidin:

👉 **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

**Dashboard Özellikleri:**
- **Sol Panel:** 13 departmanın anlık çalışma durumları (RUNNING/STOPPED) ve cüzdan bakiyeleri.
- **Orta Panel (Live Event Bus Stream):** Departmanların asenkron olay zinciri üzerindeki log akışı anlık ve renkli olarak akar.
- **Sağ Panel:** Aktif kural tabanlı stratejiler ve portföy büyüme grafiği.

---

## 🧪 Testlerin Çalıştırılması
Yazılan tüm birim (unit) ve entegrasyon (integration) testlerini çalıştırmak ve sistem kararlılığını doğrulamak için aşağıdaki komutu kullanabilirsiniz:

```bash
PYTHONPATH=. python -m pytest tests/test_cos.py -v
```
