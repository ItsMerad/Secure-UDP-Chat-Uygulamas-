# 🔐 Secure UDP Chat Application

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyCryptodome](https://img.shields.io/badge/Library-PyCryptodome-yellow?style=for-the-badge&logo=codeforces&logoColor=black)
![Protocols](https://img.shields.io/badge/Protocol-UDP%20%7C%20Diffie--Hellman%20%7C%20AES-red?style=for-the-badge)
![Security](https://img.shields.io/badge/Security-SHA--256%20%7C%20Salted--Hashing-blue?style=for-the-badge)

Bu proje, **Diffie-Hellman** anahtar değişimi ve **AES-CBC** şifreleme algoritmalarını kullanarak uçtan uca güvenli haberleşme sağlayan Python tabanlı bir UDP sohbet uygulamasıdır. Akademik bir ağ güvenliği perspektifiyle tasarlanmış olup güvenli kimlik doğrulama sistemine sahiptir.

---

## 🏗️ Sistem Mimarisi

Uygulama, güvenli bir kanal oluşturmak için aşağıdaki adımları izler:



1.  **Anahtar Değişimi:** Diffie-Hellman (DH) protokolü ile taraflar ortak bir gizli anahtar (shared secret) üzerinde anlaşır.
2.  **Kalıcı Güvenlik:** Üretilen anahtar SHA-256 ile hashlenerek 16-byte'lık **AES** anahtarına dönüştürülür.
3.  **Şifreli İletişim:** Tüm mesajlar **AES-128-CBC** modu kullanılarak şifrelenir ve UDP üzerinden iletilir.

---

## 🚀 Özellikler

### 🔐 Güvenlik Katmanı
* **Diffie-Hellman (DH):** Güvensiz bir kanal üzerinden güvenli anahtar aktarımı.
* **AES-CBC Şifreleme:** 128-bit simetrik şifreleme ile mesaj gizliliği.
* **SHA-256 Hashing:** Parolalar 16-byte rastgele **salt (tuz)** eklenerek güvenli şekilde saklanır.
* **Oturum Yönetimi:** Kimliği doğrulanmış ve doğrulanmamış istemciler arasında tam ayrım.

### 👥 Kullanıcı Yönetimi
* `credentials.json` üzerinde JSON tabanlı veri depolama.
* `SECURE_SIGNUP`: Yeni kullanıcı kaydı.
* `SECURE_SIGNIN`: Kimlik doğrulama ve giriş sistemi.

---

## 📂 Dosya Yapısı

```text
ProblemSet 3/
├── Server_Client/
│   ├── Server.py          # Merkezi UDP Sohbet Sunucusu
│   ├── client.py          # Şifreli Sohbet İstemcisi
│   └── README.md          # Proje Dokümantasyonu
└── credentials.json       # Salted & Hashed Kimlik Bilgileri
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

### Sunucuyu Başlat

Varsayılan olarak sunucu UDP port üzerinde çalışır ve `192.168.1.6` IP adresinde hizmet verir.

### İstemciyi Başlat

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
