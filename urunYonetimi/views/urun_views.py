# -*- coding: utf-8 -*-
"""
Ürün Yönetimi View'ları - CRM Ürün Yönetimi Sistemi

Bu dosya, ürünlerle ilgili tüm CRUD (Create, Read, Update, Delete) işlemlerini
yöneten view'ları içerir. Tüm kullanıcılar ürün ekleyebilir, düzenleyebilir ve silebilir.

İçerik:
- urun_listesi: Ürün listesi (arama ve filtreleme ile)
- urun_ekle: Yeni ürün ekleme
- urun_duzenle: Ürün düzenleme
- urun_sil: Ürün silme

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from ..models.urun import Urun
from ..models.kategori import Kategori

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
        messages.error(request, 'Bu sayfaya erişmek için giriş yapmalısınız!')
        return redirect('login')
    
    return wrapper

@admin_aware_login_required
def urun_listesi(request):
    """
    Ürün Listesi View'ı
    
    Tüm ürünleri listeler ve arama/filtreleme özellikleri sunar.
    
    Özellikler:
    - Tüm ürünleri listeleme
    - Arama (ürün adı, açıklama, kategori adı)
    - Kategori bazında filtreleme
    - Sayfalama desteği (gelecekte eklenebilir)
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Ürün listesi sayfası
    """
    # URL'den arama parametrelerini al
    search_query = request.GET.get('search', '')
    kategori_filter = request.GET.get('kategori', '')
    
    # Tüm ürünleri getir (kategori bilgisi ile birlikte)
    urunler = Urun.objects.select_related('kategori').order_by('-olusturma_tarihi')
    
    # Arama filtresi uygula
    if search_query:
        urunler = urunler.filter(
            Q(ad__icontains=search_query) |  # Ürün adında arama
            Q(aciklama__icontains=search_query) |  # Açıklamada arama
            Q(kategori__ad__icontains=search_query)  # Kategori adında arama
        )
    
    # Kategori filtresi uygula
    if kategori_filter:
        urunler = urunler.filter(kategori_id=kategori_filter)
    
    # Kategorileri getir (filtre dropdown'ı için)
    kategoriler = Kategori.objects.all()
    
    # Template'e gönderilecek context verileri
    context = {
        'urunler': urunler,
        'kategoriler': kategoriler,
        'search_query': search_query,
        'selected_kategori': kategori_filter,
    }
    
    # Admin kullanıcısı ise admin template kullan
    if 'admin_user_id' in request.session:
        return render(request, 'admin/urun_liste.html', context)
    else:
        return render(request, 'urun/liste.html', context)

@admin_aware_login_required
def urun_ekle(request):
    """
    Yeni Ürün Ekleme View'ı
    
    GET: Ürün ekleme formunu gösterir
    POST: Yeni ürün oluşturur ve mevcut kullanıcıyı ekleyen kullanıcı olarak atar
    
    Özellikler:
    - Form validasyonu
    - Fiyat ve stok kontrolü
    - Otomatik kullanıcı atama
    - Hata yönetimi
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Ürün ekleme formu veya ürün listesi
    """
    if request.method == 'POST':
        try:
            # Form verilerini al ve temizle
            kategori_id = request.POST.get('kategori')
            ad = request.POST.get('ad', '').strip()
            aciklama = request.POST.get('aciklama', '').strip()
            fiyat = request.POST.get('fiyat')
            stok = request.POST.get('stok')
            
            # Zorunlu alanları kontrol et
            if not all([kategori_id, ad, fiyat, stok]):
                messages.error(request, 'Lütfen tüm gerekli alanları doldurun!')
                return redirect('urun_ekle')
            
            # Fiyat ve stok değerlerini kontrol et
            try:
                fiyat = float(fiyat)
                stok = int(stok)
                if fiyat < 0 or stok < 0:
                    raise ValueError("Negatif değer olamaz")
            except ValueError:
                messages.error(request, 'Fiyat ve stok geçerli sayılar olmalıdır!')
                return redirect('urun_ekle')
            
            # Kategoriyi bul
            kategori = get_object_or_404(Kategori, id=kategori_id)
            
            # Yeni ürünü oluştur
            urun = Urun.objects.create(
                kategori=kategori,
                ekleyen_kullanici=request.user,  # Mevcut kullanıcıyı ekleyen olarak ata
                ad=ad,
                aciklama=aciklama,
                fiyat=fiyat,
                stok=stok
            )
            
            # Başarı mesajı göster ve ürün listesine yönlendir
            messages.success(request, f'"{urun.ad}" ürünü başarıyla eklendi.')
            return redirect('urun_listesi')
            
        except Exception as e:
            # Genel hata durumu
            messages.error(request, f'Ürün eklenirken hata oluştu: {str(e)}')
    
    # GET isteği - form göster
    kategoriler = Kategori.objects.all()
    context = {
        'kategoriler': kategoriler
    }
    
    return render(request, 'urun/ekle.html', context)

@admin_aware_login_required
def urun_duzenle(request, urun_id):
    """
    Ürün Düzenleme View'ı
    
    GET: Düzenleme formunu gösterir (mevcut ürün bilgileri ile)
    POST: Ürün bilgilerini günceller
    
    Özellikler:
    - Mevcut ürün bilgilerini form'a yükleme
    - Form validasyonu
    - Fiyat ve stok kontrolü
    - Hata yönetimi
    
    Args:
        request: HTTP request objesi
        urun_id: Düzenlenecek ürünün ID'si
        
    Returns:
        HttpResponse: Ürün düzenleme formu veya ürün listesi
    """
    # Ürünü bul (bulunamazsa 404 hatası)
    urun = get_object_or_404(Urun, id=urun_id)
    
    if request.method == 'POST':
        try:
            # Form verilerini al ve temizle
            kategori_id = request.POST.get('kategori')
            ad = request.POST.get('ad', '').strip()
            aciklama = request.POST.get('aciklama', '').strip()
            fiyat = request.POST.get('fiyat')
            stok = request.POST.get('stok')
            
            # Zorunlu alanları kontrol et
            if not all([kategori_id, ad, fiyat, stok]):
                messages.error(request, 'Lütfen tüm gerekli alanları doldurun!')
                return redirect('urun_duzenle', urun_id=urun_id)
            
            # Fiyat ve stok değerlerini kontrol et
            try:
                fiyat = float(fiyat)
                stok = int(stok)
                if fiyat < 0 or stok < 0:
                    raise ValueError("Negatif değer olamaz")
            except ValueError:
                messages.error(request, 'Fiyat ve stok geçerli sayılar olmalıdır!')
                return redirect('urun_duzenle', urun_id=urun_id)
            
            # Kategoriyi bul
            kategori = get_object_or_404(Kategori, id=kategori_id)
            
            # Ürün bilgilerini güncelle
            urun.kategori = kategori
            urun.ad = ad
            urun.aciklama = aciklama
            urun.fiyat = fiyat
            urun.stok = stok
            urun.save()
            
            # Başarı mesajı göster ve ürün listesine yönlendir
            messages.success(request, f'"{urun.ad}" ürünü başarıyla güncellendi.')
            return redirect('urun_listesi')
            
        except Exception as e:
            # Genel hata durumu
            messages.error(request, f'Ürün güncellenirken hata oluştu: {str(e)}')
    
    # GET isteği - form göster (mevcut ürün bilgileri ile)
    kategoriler = Kategori.objects.all()
    context = {
        'urun': urun,
        'kategoriler': kategoriler
    }
    
    return render(request, 'urun/duzenle.html', context)

@admin_aware_login_required
def urun_sil(request, urun_id):
    """
    Ürün Silme View'ı
    
    GET: Silme onay sayfasını gösterir
    POST: Ürünü siler
    
    Özellikler:
    - Silme onayı
    - Güvenli silme işlemi
    - Hata yönetimi
    
    Args:
        request: HTTP request objesi
        urun_id: Silinecek ürünün ID'si
        
    Returns:
        HttpResponse: Silme onay sayfası veya ürün listesi
    """
    # Ürünü bul (bulunamazsa 404 hatası)
    urun = get_object_or_404(Urun, id=urun_id)
    
    if request.method == 'POST':
        try:
            # Ürün adını kaydet (silme sonrası mesaj için)
            urun_ad = urun.ad
            
            # Ürünü sil
            urun.delete()
            
            # Başarı mesajı göster ve ürün listesine yönlendir
            messages.success(request, f'"{urun_ad}" ürünü başarıyla silindi.')
            return redirect('urun_listesi')
            
        except Exception as e:
            # Genel hata durumu
            messages.error(request, f'Ürün silinirken hata oluştu: {str(e)}')
            return redirect('urun_listesi')
    
    # GET isteği - onay sayfası göster
    context = {
        'urun': urun
    }
    
    return render(request, 'urun/sil.html', context) 