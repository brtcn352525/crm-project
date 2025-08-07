# -*- coding: utf-8 -*-
"""
Admin Kullanıcısı Oluşturma Komutu - CRM Ürün Yönetimi Sistemi

Bu komut, admin kullanıcısı oluşturmak için kullanılır.
Kullanım: python manage.py create_admin

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from urunYonetimi.models.admin_user import AdminUser
import hashlib

def hash_password(password):
    """
    Şifreyi hash'ler
    """
    return hashlib.sha256(password.encode()).hexdigest()

class Command(BaseCommand):
    help = 'Admin kullanıcısı oluşturur'
    
    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, default='admin', help='Admin kullanıcı adı')
        parser.add_argument('--password', type=str, default='admin123', help='Admin şifresi')
        parser.add_argument('--first-name', type=str, default='Admin', help='Admin adı')
        parser.add_argument('--last-name', type=str, default='User', help='Admin soyadı')
        parser.add_argument('--email', type=str, default='admin@example.com', help='Admin email')
        parser.add_argument('--yetki', type=str, default='super_admin', 
                          choices=['super_admin', 'admin', 'moderator'], 
                          help='Admin yetki seviyesi')
    
    def handle(self, *args, **options):
        username = options['username']
        password = options['password']
        first_name = options['first_name']
        last_name = options['last_name']
        email = options['email']
        yetki = options['yetki']
        
        try:
            # Admin kullanıcısı zaten var mı kontrol et
            if AdminUser.objects.filter(username=username).exists():
                self.stdout.write(
                    self.style.WARNING(f'Admin kullanıcısı "{username}" zaten mevcut!')
                )
                return
            
            # Yeni admin kullanıcısı oluştur
            admin_user = AdminUser.objects.create(
                username=username,
                password=hash_password(password),
                first_name=first_name,
                last_name=last_name,
                email=email,
                yetki_seviyesi=yetki,
                is_active=True
            )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Admin kullanıcısı başarıyla oluşturuldu!\n'
                    f'Kullanıcı Adı: {username}\n'
                    f'Şifre: {password}\n'
                    f'Ad Soyad: {first_name} {last_name}\n'
                    f'Email: {email}\n'
                    f'Yetki: {yetki}'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Hata oluştu: {str(e)}')
            ) 