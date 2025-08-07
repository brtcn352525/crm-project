# -*- coding: utf-8 -*-
"""
URL Konfigürasyonu - CRM Ürün Yönetimi Sistemi

Bu dosya, uygulama seviyesindeki URL pattern'lerini tanımlar.
Her URL pattern, belirli bir view fonksiyonuna yönlendirir.

URL Yapısı:
- / : Ana sayfa (login)
- /register/ : Kullanıcı kaydı
- /logout/ : Kullanıcı çıkışı
- /dashboard/ : Ana dashboard
- /urunler/ : Ürün listesi
- /urunler/ekle/ : Yeni ürün ekleme
- /urunler/<id>/duzenle/ : Ürün düzenleme
- /urunler/<id>/sil/ : Ürün silme
- /kategoriler/ : Kategori listesi
- /kategoriler/ekle/ : Yeni kategori ekleme
- /kategoriler/<id>/duzenle/ : Kategori düzenleme
- /kategoriler/<id>/sil/ : Kategori silme
- /admin/ : Admin girişi
- /admin/dashboard/ : Admin dashboard
- /admin/users/ : Kullanıcı yönetimi
- /admin/user/<id>/edit/ : Kullanıcı düzenleme
- /admin/user/<id>/delete/ : Kullanıcı silme
- /admin/user/<id>/activate/ : Kullanıcı aktif yapma
- /admin/user/<id>/deactivate/ : Kullanıcı pasif yapma

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.urls import path
from . import views

# URL pattern'leri tanımla
urlpatterns = [
    # ===== KİMLİK DOĞRULAMA URL'LERİ =====
    
    # Ana sayfa - giriş sayfası
    path('', views.login_view, name='login'),
    
    # Kullanıcı kaydı
    path('register/', views.register_view, name='register'),
    
    # Kullanıcı çıkışı
    path('logout/', views.logout_view, name='logout'),
    
    # ===== DASHBOARD URL'LERİ =====
    
    # Ana dashboard sayfası
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # ===== ÜRÜN YÖNETİMİ URL'LERİ =====
    
    # Ürün listesi
    path('urunler/', views.urun_listesi, name='urun_listesi'),
    
    # Yeni ürün ekleme
    path('urunler/ekle/', views.urun_ekle, name='urun_ekle'),
    
    # Ürün düzenleme (dinamik ID ile)
    path('urunler/<int:urun_id>/duzenle/', views.urun_duzenle, name='urun_duzenle'),
    
    # Ürün silme (dinamik ID ile)
    path('urunler/<int:urun_id>/sil/', views.urun_sil, name='urun_sil'),
    
    # ===== KATEGORİ YÖNETİMİ URL'LERİ =====
    
    # Kategori listesi
    path('kategoriler/', views.kategori_listesi, name='kategori_listesi'),
    
    # Yeni kategori ekleme
    path('kategoriler/ekle/', views.kategori_ekle, name='kategori_ekle'),
    
    # Kategori düzenleme (dinamik ID ile)
    path('kategoriler/<int:kategori_id>/duzenle/', views.kategori_duzenle, name='kategori_duzenle'),
    
    # Kategori silme (dinamik ID ile)
    path('kategoriler/<int:kategori_id>/sil/', views.kategori_sil, name='kategori_sil'),
    
    # ===== ADMIN URL'LERİ =====
    
    # Admin girişi
    path('admin/', views.admin_login, name='admin_login'),
    # Test URL'si
    path('test-admin/', views.admin_login, name='test_admin'),
    
    # Admin çıkışı
    path('admin/logout/', views.admin_logout, name='admin_logout'),
    
    # Admin dashboard
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # ===== KULLANICI YÖNETİMİ URL'LERİ =====
    
    # Kullanıcı yönetimi
    path('admin/users/', views.user_management, name='user_management'),
    
    # Kullanıcı oluşturma
    path('admin/user/create/', views.user_create, name='user_create'),
    
    # Kullanıcı düzenleme
    path('admin/user/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    
    # Kullanıcı silme
    path('admin/user/<int:user_id>/delete/', views.user_delete, name='user_delete'),
    
    # Kullanıcı aktif/pasif yapma
    path('admin/user/<int:user_id>/activate/', views.user_activate, name='user_activate'),
    path('admin/user/<int:user_id>/deactivate/', views.user_deactivate, name='user_deactivate'),
] 