# -*- coding: utf-8 -*-
"""
Views Paketi - CRM Ürün Yönetimi Sistemi

Bu dosya, views paketinin başlatılmasını ve tüm view fonksiyonlarının
dışa aktarılmasını sağlar. Bu sayede views modülünden doğrudan
fonksiyonları import edebiliriz.

Paket Yapısı:
- auth_views.py: Kimlik doğrulama view'ları (login, logout, register)
- dashboard_views.py: Dashboard view'ları
- urun_views.py: Ürün yönetimi view'ları (CRUD işlemleri)
- kategori_views.py: Kategori yönetimi view'ları (CRUD işlemleri)
- admin_views.py: Admin yönetimi view'ları

Dışa Aktarılan Fonksiyonlar:
- login_view, logout_view, register_view (auth_views.py'dan)
- dashboard (dashboard_views.py'dan)
- urun_listesi, urun_ekle, urun_duzenle, urun_sil (urun_views.py'dan)
- kategori_listesi, kategori_ekle, kategori_duzenle, kategori_sil (kategori_views.py'dan)
- admin_login, admin_logout, admin_dashboard, user_management, user_edit, user_delete (admin_views.py'dan)

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

# Kimlik doğrulama view'larını import et
from .auth_views import login_view, logout_view, register_view

# Dashboard view'larını import et
from .dashboard_views import dashboard

# Ürün yönetimi view'larını import et
from .urun_views import urun_listesi, urun_ekle, urun_duzenle, urun_sil

# Kategori yönetimi view'larını import et
from .kategori_views import kategori_listesi, kategori_ekle, kategori_duzenle, kategori_sil

# Admin yönetimi view'larını import et
from .admin_views import admin_login, admin_logout, admin_dashboard, user_management, user_create, user_edit, user_delete, user_activate, user_deactivate

# Dışa aktarılacak tüm view fonksiyonlarını tanımla
__all__ = [
    # Kimlik doğrulama view'ları
    'login_view',
    'logout_view', 
    'register_view',
    
    # Dashboard view'ları
    'dashboard',
    
    # Ürün yönetimi view'ları
    'urun_listesi',
    'urun_ekle',
    'urun_duzenle',
    'urun_sil',
    
    # Kategori yönetimi view'ları
    'kategori_listesi',
    'kategori_ekle',
    'kategori_duzenle',
    'kategori_sil',
    
    # Admin yönetimi view'ları
    'admin_login',
    'admin_logout',
    'admin_dashboard',
    'user_management',
    'user_create',
    'user_edit',
    'user_delete',
    'user_activate',
    'user_deactivate',
] 