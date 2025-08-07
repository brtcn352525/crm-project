# CRM Ürün Yönetimi - Admin Sistemi

Bu CRM uygulamasına özel admin paneli eklenmiştir. Django'nun built-in admin panelini kullanmak yerine, özel bir admin sistemi oluşturulmuştur.

## Özellikler

### Admin Sistemi
- **Özel Admin Girişi**: `/admin/` URL'si ile erişilebilir
- **Admin Kullanıcı Modeli**: Özel AdminUser modeli
- **Yetki Seviyeleri**: Süper Admin, Admin, Moderatör
- **Güvenli Şifre Hashleme**: SHA256 ile şifre hashleme

### Admin Panel Özellikleri
- **Dashboard**: Sistem istatistikleri ve özet bilgiler
- **Kullanıcı Yönetimi**: Tüm kullanıcıları görüntüleme ve yönetme
- **Admin Kullanıcıları**: Admin kullanıcılarını yönetme
- **Ürün ve Kategori Yönetimi**: Mevcut sistem ile entegrasyon

## Kurulum ve Kullanım

### 1. Admin Kullanıcısı Oluşturma

Admin kullanıcısı oluşturmak için aşağıdaki script'i çalıştırın:

```bash
python create_admin_script.py
```

Varsayılan admin bilgileri:
- **Kullanıcı Adı**: admin
- **Şifre**: admin123
- **Email**: admin@example.com
- **Yetki**: Süper Admin

### 2. Sunucuyu Başlatma

```bash
python manage.py runserver
```

### 3. Admin Paneline Erişim

1. Ana sayfaya gidin: `http://localhost:8000/`
2. "Admin Girişi" linkine tıklayın
3. Admin bilgileri ile giriş yapın

## Admin Panel URL'leri

- **Admin Girişi**: `/admin/`
- **Admin Dashboard**: `/admin/dashboard/`
- **Kullanıcı Yönetimi**: `/admin/users/`
- **Admin Kullanıcıları**: `/admin/admins/`

## Yetki Seviyeleri

### Süper Admin
- Tüm yetkilere sahip
- Admin kullanıcılarını yönetebilir
- Kullanıcı yönetimi yapabilir
- Ürün ve kategori yönetimi yapabilir

### Admin
- Kullanıcı yönetimi yapabilir
- Ürün ve kategori yönetimi yapabilir
- Admin kullanıcılarını yönetemez

### Moderatör
- Sadece ürün ve kategori yönetimi yapabilir
- Kullanıcı yönetimi yapamaz

## Özellikler

### Dashboard
- Toplam kullanıcı, ürün, kategori ve admin sayısı
- Bu ay kayıt olan kullanıcı ve eklenen ürün sayısı
- Son kayıt olan kullanıcılar listesi
- Son eklenen ürünler listesi
- Admin bilgileri

### Kullanıcı Yönetimi
- Tüm kullanıcıları listeleme
- Kullanıcı arama (kullanıcı adı, ad, soyad, email)
- Kullanıcı detaylarını görüntüleme
- Kullanıcı bilgilerini düzenleme
- Kullanıcıları aktif/pasif yapma
- Kullanıcı istatistikleri

### Admin Kullanıcıları
- Tüm admin kullanıcılarını listeleme
- Admin kullanıcısı arama
- Admin detaylarını görüntüleme
- Admin bilgilerini düzenleme
- Admin kullanıcılarını aktif/pasif yapma
- Admin istatistikleri

## Güvenlik

- Şifreler SHA256 ile hashlenir
- Session tabanlı kimlik doğrulama
- Yetki seviyesi kontrolü
- CSRF koruması

## Teknik Detaylar

### Modeller
- `AdminUser`: Admin kullanıcıları için özel model
- `User`: Django'nun standart User modeli (normal kullanıcılar için)

### View'lar
- `admin_views.py`: Admin sistemi view'ları
- `auth_views.py`: Normal kullanıcı girişi view'ları

### Template'ler
- `admin/`: Admin paneli template'leri
- `admin/login.html`: Admin giriş sayfası
- `admin/base.html`: Admin paneli base template
- `admin/dashboard.html`: Admin dashboard
- `admin/user_management.html`: Kullanıcı yönetimi
- `admin/admin_user_list.html`: Admin kullanıcıları listesi

## Notlar

- MariaDB 10.5+ gereklidir (mevcut sürüm: 10.4.32)
- Admin sistemi tamamen bağımsızdır
- Normal kullanıcı girişi ile admin girişi ayrıdır
- Sidebar'da "Üyeler/Tüm Kullanıcılar" menüsü bulunur 