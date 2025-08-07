# -*- coding: utf-8 -*-
"""
Ürün Modeli - CRM Ürün Yönetimi Sistemi

Bu dosya, ürünleri temsil eden Urun modelini tanımlar.
Ürün modeli, kategorilerle ilişkili olup kullanıcılar tarafından eklenebilir.

Özellikler:
- Ürün adı, açıklama, fiyat ve stok bilgileri
- Kategori ile foreign key ilişkisi
- Ekleyen kullanıcı bilgisi (hangi kullanıcının eklediği)
- Oluşturma ve güncelleme tarihleri
- Fiyat ve stok validasyonu

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from .kategori import Kategori

class Urun(models.Model):
    """
    Ürün Modeli
    
    Sistemdeki ürünleri temsil eden ana model.
    Her ürün bir kategoriye ait olmalı ve bir kullanıcı tarafından eklenmiş olmalı.
    """
    
    # Kategori ilişkisi - ürünün hangi kategoriye ait olduğu
    kategori = models.ForeignKey(
        Kategori, 
        on_delete=models.CASCADE, 
        verbose_name="Kategori",
        help_text="Ürünün ait olduğu kategori"
    )
    
    # Ekleyen kullanıcı - ürünü ekleyen kullanıcı bilgisi
    ekleyen_kullanici = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        verbose_name="Ekleyen Kullanıcı", 
        null=True, 
        blank=True,
        help_text="Ürünü ekleyen kullanıcı"
    )
    
    # Ürün adı - zorunlu alan
    ad = models.CharField(
        max_length=200, 
        verbose_name="Ürün Adı",
        help_text="Ürünün adını girin"
    )
    
    # Ürün açıklaması - opsiyonel alan
    aciklama = models.TextField(
        blank=True, 
        null=True, 
        verbose_name="Açıklama",
        help_text="Ürün hakkında detaylı açıklama (opsiyonel)"
    )
    
    # Ürün fiyatı - ondalıklı sayı (10 basamak, 2 ondalık)
    fiyat = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Fiyat",
        help_text="Ürün fiyatı (TL cinsinden)"
    )
    
    # Stok miktarı - varsayılan 0
    stok = models.IntegerField(
        default=0, 
        verbose_name="Stok Miktarı",
        help_text="Mevcut stok miktarı"
    )
    
    # Oluşturma tarihi - otomatik olarak şu anki zaman
    olusturma_tarihi = models.DateTimeField(
        default=timezone.now, 
        verbose_name="Oluşturma Tarihi",
        help_text="Ürünün sisteme eklenme tarihi"
    )
    
    # Güncelleme tarihi - her kayıt güncellemesinde otomatik güncellenir
    guncelleme_tarihi = models.DateTimeField(
        auto_now=True, 
        verbose_name="Güncelleme Tarihi",
        help_text="Ürünün son güncellenme tarihi"
    )
    
    class Meta:
        """
        Model meta verileri
        
        - verbose_name: Django admin panelinde görünecek isim
        - verbose_name_plural: Çoğul isim
        - ordering: Varsayılan sıralama (ürün adına göre)
        - db_table: Veritabanı tablo adı
        """
        verbose_name = "Ürün"
        verbose_name_plural = "Ürünler"
        ordering = ['ad']  # Ürün adına göre sırala
        db_table = 'urunyonetimi_urun'  # Veritabanı tablo adı
    
    def __str__(self):
        """
        Model string temsili
        
        Django admin panelinde ve diğer yerlerde ürün adını gösterir.
        """
        return self.ad
    
    def get_fiyat_display(self):
        """
        Fiyatı formatlanmış şekilde döndürür
        
        Returns:
            str: "XX.XX ₺" formatında fiyat
        """
        return f"{self.fiyat} ₺"
    
    def stok_durumu(self):
        """
        Stok durumunu metin olarak döndürür
        
        Returns:
            str: Stok durumu ("Yüksek", "Düşük", "Tükendi")
        """
        if self.stok > 10:
            return "Yüksek"
        elif self.stok > 0:
            return "Düşük"
        else:
            return "Tükendi"
    
    stok_durumu.short_description = "Stok Durumu"  # Admin panelinde görünecek başlık 