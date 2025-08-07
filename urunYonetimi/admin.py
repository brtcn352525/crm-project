# -*- coding: utf-8 -*-
"""
Django Admin Konfigürasyonu - CRM Ürün Yönetimi Sistemi

Bu dosya, Django admin panelinde Kategori ve Urun modellerinin nasıl görüntüleneceğini
ve yönetileceğini tanımlar. Admin paneli, veritabanı yönetimi için güçlü bir arayüz sağlar.

İçerik:
- KategoriAdmin: Kategori modeli için admin konfigürasyonu
- UrunAdmin: Ürün modeli için admin konfigürasyonu

Özellikler:
- Liste görünümü (hangi alanların gösterileceği)
- Filtreleme seçenekleri
- Arama alanları
- Sıralama seçenekleri
- Form düzeni (fieldsets)
- Performans optimizasyonları

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.contrib import admin
from .models import Kategori, Urun

@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    """
    Kategori Modeli için Django Admin Konfigürasyonu
    
    Kategorilerin admin panelinde nasıl görüntüleneceğini ve yönetileceğini tanımlar.
    """
    
    # Liste görünümünde gösterilecek alanlar
    list_display = [
        'ad',                    # Kategori adı
        'aciklama',              # Açıklama
        'olusturma_tarihi',      # Oluşturma tarihi
        'guncelleme_tarihi'      # Güncelleme tarihi
    ]
    
    # Filtreleme seçenekleri (sağ tarafta görünür)
    list_filter = [
        'olusturma_tarihi',      # Oluşturma tarihine göre filtreleme
        'guncelleme_tarihi'      # Güncelleme tarihine göre filtreleme
    ]
    
    # Arama yapılabilecek alanlar
    search_fields = [
        'ad',                    # Kategori adında arama
        'aciklama'               # Açıklamada arama
    ]
    
    # Varsayılan sıralama
    ordering = ['ad']  # Kategori adına göre sırala
    
    # Düzenleme sayfasında salt okunur alanlar
    readonly_fields = [
        'olusturma_tarihi',      # Otomatik oluşturulur
        'guncelleme_tarihi'      # Otomatik güncellenir
    ]
    
    # Form düzeni (fieldsets)
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('ad', 'aciklama')  # Ana bilgiler
        }),
        ('Tarih Bilgileri', {
            'fields': ('olusturma_tarihi', 'guncelleme_tarihi'),  # Tarih bilgileri
            'classes': ('collapse',)  # Varsayılan olarak kapalı
        }),
    )

@admin.register(Urun)
class UrunAdmin(admin.ModelAdmin):
    """
    Ürün Modeli için Django Admin Konfigürasyonu
    
    Ürünlerin admin panelinde nasıl görüntüleneceğini ve yönetileceğini tanımlar.
    İlişkili modeller (kategori, ekleyen kullanıcı) ile birlikte optimize edilmiştir.
    """
    
    # Liste görünümünde gösterilecek alanlar
    list_display = [
        'ad',                    # Ürün adı
        'kategori',              # Kategori
        'ekleyen_kullanici',     # Ekleyen kullanıcı
        'fiyat',                 # Fiyat
        'stok',                  # Stok
        'olusturma_tarihi'       # Oluşturma tarihi
    ]
    
    # Filtreleme seçenekleri (sağ tarafta görünür)
    list_filter = [
        'kategori',              # Kategoriye göre filtreleme
        'ekleyen_kullanici',     # Ekleyen kullanıcıya göre filtreleme
        'olusturma_tarihi',      # Oluşturma tarihine göre filtreleme
        'guncelleme_tarihi'      # Güncelleme tarihine göre filtreleme
    ]
    
    # Arama yapılabilecek alanlar
    search_fields = [
        'ad',                    # Ürün adında arama
        'aciklama',              # Açıklamada arama
        'kategori__ad',          # Kategori adında arama
        'ekleyen_kullanici__username'  # Kullanıcı adında arama
    ]
    
    # Varsayılan sıralama
    ordering = ['ad']  # Ürün adına göre sırala
    
    # Düzenleme sayfasında salt okunur alanlar
    readonly_fields = [
        'olusturma_tarihi',      # Otomatik oluşturulur
        'guncelleme_tarihi'      # Otomatik güncellenir
    ]
    
    # Form düzeni (fieldsets)
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('ad', 'kategori', 'ekleyen_kullanici', 'aciklama')  # Ana bilgiler
        }),
        ('Fiyat ve Stok', {
            'fields': ('fiyat', 'stok')  # Fiyat ve stok bilgileri
        }),
        ('Tarih Bilgileri', {
            'fields': ('olusturma_tarihi', 'guncelleme_tarihi'),  # Tarih bilgileri
            'classes': ('collapse',)  # Varsayılan olarak kapalı
        }),
    )
    
    def get_queryset(self, request):
        """
        Performans optimizasyonu için queryset'i özelleştirir
        
        İlişkili modelleri (kategori, ekleyen kullanıcı) tek sorguda getirir.
        Bu, admin panelinde N+1 sorgu problemini önler.
        
        Args:
            request: HTTP request objesi
            
        Returns:
            QuerySet: Optimize edilmiş queryset
        """
        return super().get_queryset(request).select_related('kategori', 'ekleyen_kullanici')
