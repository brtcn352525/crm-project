#!/usr/bin/env python
"""
Admin Hesabı Oluşturma Scripti
"""

import os
import sys
import django
import hashlib

# Django ayarlarını yükle
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myapp.settings')
django.setup()

from urunYonetimi.models.admin_user import AdminUser

def create_admin_user():
    """Admin kullanıcısı oluştur"""
    
    # Admin kullanıcısı var mı kontrol et
    try:
        admin_user = AdminUser.objects.get(username='admin')
        print(f"Admin hesabı zaten mevcut: {admin_user.username}")
        return admin_user
    except AdminUser.DoesNotExist:
        pass
    
    # Yeni admin kullanıcısı oluştur
    admin_user = AdminUser.objects.create(
        username='admin',
        password=hashlib.sha256('admin123'.encode()).hexdigest(),
        first_name='Admin',
        last_name='User',
        email='admin@example.com',
        yetki_seviyesi='super_admin',
        is_active=True
    )
    
    print(f"Admin hesabı oluşturuldu:")
    print(f"Kullanıcı Adı: {admin_user.username}")
    print(f"Şifre: admin123")
    print(f"Ad Soyad: {admin_user.get_full_name()}")
    print(f"Email: {admin_user.email}")
    print(f"Yetki: {admin_user.get_yetki_seviyesi_display()}")
    
    return admin_user

if __name__ == '__main__':
    create_admin_user() 