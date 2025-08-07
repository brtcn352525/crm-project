# -*- coding: utf-8 -*-
"""
Dashboard View'ları - CRM Ürün Yönetimi Sistemi

Bu dosya, ana dashboard sayfası ile ilgili view'ları içerir.
Dashboard, kullanıcıların sistem genelinde özet bilgileri görebileceği ana sayfadır.

İçerik:
- dashboard: Ana dashboard sayfası

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from ..models.urun import Urun
from ..models.kategori import Kategori
from ..models.admin_user import AdminUser

def admin_aware_login_required(view_func):
    """
    Hem normal kullanıcıları hem de admin kullanıcılarını kabul eden decorator
    """
    def wrapper(request, *args, **kwargs):
        # Normal kullanıcı girişi kontrolü
        if request.user.is_authenticated:
            return view_func(request, *args, **kwargs)
        
        # Admin kullanıcı girişi kontrolü
        if 'admin_user_id' in request.session:
            return view_func(request, *args, **kwargs)
        
        # Hiçbiri değilse giriş sayfasına yönlendir
        from django.contrib import messages
        from django.shortcuts import redirect
        messages.error(request, 'Bu sayfaya erişmek için giriş yapmalısınız!')
        return redirect('login')
    
    return wrapper

@admin_aware_login_required
def dashboard(request):
    """
    Ana Dashboard View'ı
    
    Sistem genelinde istatistikler ve özet bilgiler gösterir:
    - Toplam ürün ve kategori sayısı
    - Son eklenen ürünler (son 5 ürün)
    - Popüler kategoriler (en çok ürün içeren 3 kategori)
    
    @login_required decorator'ı ile sadece giriş yapmış kullanıcılar erişebilir.
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Dashboard sayfası
    """
    # Admin kontrolü artık context processor tarafından yapılıyor
    
    # Toplam ürün sayısını hesapla
    urun_sayisi = Urun.objects.count()
    
    # Toplam kategori sayısını hesapla
    kategori_sayisi = Kategori.objects.count()
    
    # Son eklenen 5 ürünü getir (kategori bilgisi ile birlikte)
    son_urunler = Urun.objects.select_related('kategori').order_by('-olusturma_tarihi')[:5]
    
    # Popüler kategorileri getir (en çok ürün içeren 3 kategori)
    populer_kategoriler = Kategori.objects.annotate(
        urun_sayisi=Count('urun')  # Her kategorinin ürün sayısını hesapla
    ).order_by('-urun_sayisi')[:3]  # En çok ürün içeren 3 kategori
    
    # Template'e gönderilecek context verileri
    context = {
        'urun_sayisi': urun_sayisi,
        'kategori_sayisi': kategori_sayisi,
        'son_urunler': son_urunler,
        'populer_kategoriler': populer_kategoriler,
    }
    
    return render(request, 'dashboard.html', context) 