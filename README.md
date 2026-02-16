# Secure UDP Chat Uygulaması

## Proje Açıklaması

Bu proje, Diffie-Hellman anahtar değişimi ve AES şifreleme kullanarak güvenli haberleşme sağlayan bir UDP tabanlı chat uygulamasıdır. Sunucu-istemci mimarisiyle tasarlanmıştır ve kullanıcı kimlik doğrulama sistem söz konusudur.

## Özellikler

### 🔐 Güvenlik
- **Diffie-Hellman (DH) Anahtar Değişimi**: İlk bağlantıda oturum anahtarı güvenli şekilde aksetiştirilir
- **AES-CBC Şifreleme**: Tüm mesajlar 128-bit AES-CBC algoritması ile şifrelenir
- **SHA-256 Hashleme**: Parolalar 16-byte tuz (salt) ile SHA-256 algoritması kullanılarak hashlenmiştir
- **UDP Protokolü**: Hafif ve hızlı veri iletimi

### 👥 Kullanıcı Yönetimi
- Kullanıcı kaydı (SECURE_SIGNUP)
- Kullanıcı girişi (SECURE_SIGNIN)
- Kimlik doğrulu ve kimliği doğrulanmamış istemciler arasında ayırım
- `credentials.json` dosyasında depolanan kimlik bilgileri

### 💬 Chat Fonksiyonları
- Gerçek zamanlı mesajlaşma
- Kimlik doğrulanmış kullanıcılara özel iletişim
- Dinamik port atama

## Dosya Yapısı

```
ProblemSet 3/
├── Server_Client/
│   ├── Server.py          # UDP Chat Sunucusu
│   ├── client.py          # UDP Chat İstemcisi
│   └── README.md          # Bu dosya
└── credentials.json        # Kullanıcı kimlik bilgileri (salt + hashed password)
```

## Kullanılan Teknolojiler

- **Python 3.x**
- **PyCryptodome**: AES şifreleme ve Diffie-Hellman
- **Socket**: UDP haberleşmesi
- **JSON**: Kimlik bilgilerinin depolanması
- **Hashlib**: SHA-256 hashleme
- **Threading**: Eşzamanlı mesaj alımı

## Kurulum

### Gereksinimler
```bash
pip install pycryptodome
```

## Kullanım

### Sunucuyu Başlatma
```bash
cd ProblemSet\ 3/Server_Client
python Server.py
```

Varsayılan olarak sunucu UDP port üzerinde çalışır ve `192.168.1.6` IP adresinde hizmet verir.

### İstemciyi Başlatma
```bash
cd ProblemSet\ 3/Server_Client
python client.py <sunucu_ip> <sunucu_port>
```

### Örnek Kullanım

```bash
# Terminal 1: Sunucu başlat
python Server.py

# Terminal 2: İstemci başlat
python client.py 192.168.1.6 5000

# İstemcide:
# Yeni kullanıcı kaydı
SECURE_SIGNUP:kullaniciadi:sifre

# Var olan kullanıcı girişi
SECURE_SIGNIN:kullaniciadi:sifre

# İstemci giriş yaptıktan sonra mesaj gönderebilir
```

## Kimlik Bilgileri (credentials.json)

Önceden kayıtlı kullanıcılar:
- `user1`, `user2`, `user4`, `user0`, `user21`

Her kullanıcı şu bilgilere sahiptir:
- **salt**: Şifre hashleme için kullanılan rastgele değer
- **hashed_password**: SHA-256 ile hashlenmiş parola

## Güvenlik Özellikleri Detayı

### Diffie-Hellman Anahtar Değişimi
1. İstemci, rastgele bir özel anahtar seçer ve hesaplanan ortak anahtarı gönderir
2. Sunucu, kendi özel anahtarını seçer ve hesaplanmış ortak anahtarını gönderir
3. Her iki taraf ortak anahtarı hesaplar (Diffie-Hellman algoritması)
4. Ortak anahtar, SHA-256 hash'i alınarak 16-byte AES anahtarı oluşturulur

### Şifre Hashleme
```
Tuzolanmış_Şifre = SHA-256(salt + şifre)
```

## Mevcut Sınırlamalar

⚠️ **Üretim Ortamında Kullanılmaz - Eğitim Amaçlı Projedir**

- Küçük Diffie-Hellman parametreleri (üretimde 2048+ bit asal sayılar kullanılmalı)
- Sabit IP adresi konfigürasyonu
- Basit authentication mekanizması
- UDP tabanlı iletişim (güvenilmez kanal)


## Lisans

Eğitim amaçlı proje

---

**Not**: Bu proje, ağ güvenliği eğitimi için oluşturulmuştur. Üretim ortamında kullanmadan önce ciddi güvenlik gözden geçirmesi yapılmalıdır.
