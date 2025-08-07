# -*- coding: utf-8 -*-
"""
Kategori Modeli - CRM Ürün Yönetimi Sistemi

Bu dosya, ürün kategorilerini temsil eden Kategori modelini tanımlar.
Kategori modeli, ürünlerin sınıflandırılması için kullanılır.

Özellikler:
- Kategori adı (benzersiz olmalı)
- Açıklama (opsiyonel)
- Oluşturma ve güncelleme tarihleri
- Ürünlerle one-to-many ilişkisi

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.db import models
from django.utils import timezone

class Kategori(models.Model):
    """
    Kategori Modeli
    
    Ürünleri kategorilere ayırmak için kullanılan model.
    Her kategori birden fazla ürün içerebilir.
    """
    
    # Kategori adı - benzersiz ve zorunlu alan
    ad = models.CharField(
        max_length=100, 
        verbose_name="Kategori Adı",
        help_text="Kategori adını girin (örn: Elektronik, Giyim, Kitap)"
    )
    
    # Kategori açıklaması - opsiyonel alan
    aciklama = models.TextField(
        blank=True, 
        null=True, 
        verbose_name="Açıklama",
        help_text="Kategori hakkında açıklama (opsiyonel)"
    )
    
    # Oluşturma tarihi - otomatik olarak şu anki zaman
    olusturma_tarihi = models.DateTimeField(
        default=timezone.now, 
        verbose_name="Oluşturma Tarihi",
        help_text="Kategorinin oluşturulma tarihi"
    )
    
    # Güncelleme tarihi - her kayıt güncellemesinde otomatik güncellenir
    guncelleme_tarihi = models.DateTimeField(
        auto_now=True, 
        verbose_name="Güncelleme Tarihi",
        help_text="Kategorinin son güncellenme tarihi"
    )
    
    class Meta:
        """
        Model meta verileri
        
        - verbose_name: Django admin panelinde görünecek isim
        - verbose_name_plural: Çoğul isim
        - ordering: Varsayılan sıralama (kategori adına göre)
        - db_table: Veritabanı tablo adı
        """
        verbose_name = "Kategori"
        verbose_name_plural = "Kategoriler"
        ordering = ['ad']  # Kategori adına göre sırala
        db_table = 'urunyonetimi_kategori'  # Veritabanı tablo adı
    
    def __str__(self):
        """
        Model string temsili
        
        Django admin panelinde ve diğer yerlerde kategori adını gösterir.
        """
        return self.ad
    
    def urun_sayisi(self):
        """
        Kategorideki ürün sayısını döndürür
        
        Returns:
            int: Kategorideki toplam ürün sayısı
        """
        return self.urun_set.count()
    
    urun_sayisi.short_description = "Ürün Sayısı"  # Admin panelinde görünecek başlık 