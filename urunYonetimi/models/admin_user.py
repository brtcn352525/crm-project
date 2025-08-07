# -*- coding: utf-8 -*-
"""
Admin Kullanıcı Modeli - CRM Ürün Yönetimi Sistemi

Bu dosya, admin kullanıcılarını temsil eden AdminUser modelini tanımlar.
Admin kullanıcıları özel yetkilere sahip olup sistem yönetimini yapabilir.

Özellikler:
- Admin kullanıcı adı ve şifre
- Admin yetki seviyesi
- Oluşturma ve güncelleme tarihleri
- Aktif/pasif durumu

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class AdminUser(models.Model):
    """
    Admin Kullanıcı Modeli
    
    Sistemdeki admin kullanıcılarını temsil eden model.
    Admin kullanıcıları özel yetkilere sahip olup sistem yönetimini yapabilir.
    """
    
    # Admin kullanıcı adı - benzersiz olmalı
    username = models.CharField(
        max_length=150, 
        unique=True, 
        verbose_name="Kullanıcı Adı",
        help_text="Admin kullanıcı adı"
    )
    
    # Admin şifresi - hash'lenmiş olarak saklanır
    password = models.CharField(
        max_length=128, 
        verbose_name="Şifre",
        help_text="Admin şifresi"
    )
    
    # Admin adı
    first_name = models.CharField(
        max_length=150, 
        verbose_name="Ad",
        help_text="Admin adı"
    )
    
    # Admin soyadı
    last_name = models.CharField(
        max_length=150, 
        verbose_name="Soyad",
        help_text="Admin soyadı"
    )
    
    # Admin email adresi
    email = models.EmailField(
        verbose_name="Email",
        help_text="Admin email adresi"
    )
    
    # Admin yetki seviyesi
    YETKI_SECENEKLERI = [
        ('super_admin', 'Süper Admin'),
        ('admin', 'Admin'),
        ('moderator', 'Moderatör'),
    ]
    
    yetki_seviyesi = models.CharField(
        max_length=20,
        choices=YETKI_SECENEKLERI,
        default='admin',
        verbose_name="Yetki Seviyesi",
        help_text="Admin yetki seviyesi"
    )
    
    # Aktif/pasif durumu
    is_active = models.BooleanField(
        default=True,
        verbose_name="Aktif",
        help_text="Admin hesabının aktif olup olmadığı"
    )
    
    # Oluşturma tarihi
    olusturma_tarihi = models.DateTimeField(
        default=timezone.now,
        verbose_name="Oluşturma Tarihi",
        help_text="Admin hesabının oluşturulma tarihi"
    )
    
    # Güncelleme tarihi
    guncelleme_tarihi = models.DateTimeField(
        auto_now=True,
        verbose_name="Güncelleme Tarihi",
        help_text="Admin hesabının son güncellenme tarihi"
    )
    
    class Meta:
        """
        Model meta verileri
        """
        verbose_name = "Admin Kullanıcı"
        verbose_name_plural = "Admin Kullanıcıları"
        ordering = ['username']
        db_table = 'urunyonetimi_admin_user'
    
    def __str__(self):
        """
        Model string temsili
        """
        return f"{self.first_name} {self.last_name} ({self.username})"
    
    def get_full_name(self):
        """
        Admin'in tam adını döndürür
        """
        return f"{self.first_name} {self.last_name}"
    
    def is_super_admin(self):
        """
        Süper admin olup olmadığını kontrol eder
        """
        return self.yetki_seviyesi == 'super_admin'
    
    def can_manage_users(self):
        """
        Kullanıcı yönetimi yapabilir mi kontrol eder
        """
        return self.yetki_seviyesi in ['super_admin', 'admin']
    
    def can_manage_products(self):
        """
        Ürün yönetimi yapabilir mi kontrol eder
        """
        return self.yetki_seviyesi in ['super_admin', 'admin', 'moderator'] 