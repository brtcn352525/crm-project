# -*- coding: utf-8 -*-
"""
Kategori Yönetimi View'ları - CRM Ürün Yönetimi Sistemi

Bu dosya, kategorilerle ilgili tüm CRUD (Create, Read, Update, Delete) işlemlerini
yöneten view'ları içerir. Sadece admin kullanıcılar kategori ekleyebilir, düzenleyebilir ve silebilir.

İçerik:
- kategori_listesi: Kategori listesi (arama ile)
- kategori_ekle: Yeni kategori ekleme (sadece admin)
- kategori_duzenle: Kategori düzenleme (sadece admin)
- kategori_sil: Kategori silme (sadece admin)

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from ..models.kategori import Kategori
from ..models.urun import Urun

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
def kategori_listesi(request):
    """
    Kategori Listesi View'ı
    
    Tüm kategorileri listeler ve arama özelliği sunar.
    Her kategorinin ürün sayısını da gösterir.
    
    Özellikler:
    - Tüm kategorileri listeleme
    - Her kategorinin ürün sayısını gösterme
    - Arama (kategori adı, açıklama)
    - Admin olmayan kullanıcılar için sadece görüntüleme
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Kategori listesi sayfası
    """
    # URL'den arama parametresini al
    search_query = request.GET.get('search', '')
    
    # Kategorileri getir (ürün sayısı ile birlikte)
    kategoriler = Kategori.objects.annotate(
        urun_sayisi=Count('urun')  # Her kategorinin ürün sayısını hesapla
    ).order_by('-olusturma_tarihi')
    
    # Arama filtresi uygula
    if search_query:
        kategoriler = kategoriler.filter(
            Q(ad__icontains=search_query) |  # Kategori adında arama
            Q(aciklama__icontains=search_query)  # Açıklamada arama
        )
    
    # Template'e gönderilecek context verileri
    context = {
        'kategoriler': kategoriler,
        'search_query': search_query,
    }
    
    # Admin kullanıcısı ise admin template kullan
    if 'admin_user_id' in request.session:
        return render(request, 'admin/kategori_liste.html', context)
    else:
        return render(request, 'kategori/liste.html', context)

@admin_aware_login_required
def kategori_ekle(request):
    """
    Yeni Kategori Ekleme View'ı (Sadece Admin)
    
    GET: Kategori ekleme formunu gösterir
    POST: Yeni kategori oluşturur
    
    Özellikler:
    - Sadece admin kullanıcılar erişebilir
    - Form validasyonu
    - Benzersiz kategori adı kontrolü
    - Hata yönetimi
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Kategori ekleme formu veya kategori listesi
    """
    # Sadece admin kullanıcılar kategori ekleyebilir
    if not request.user.is_staff:
        messages.error(request, 'Kategori ekleme yetkiniz bulunmamaktadır. Sadece admin kullanıcılar kategori ekleyebilir.')
        return redirect('kategori_listesi')
    
    if request.method == 'POST':
        try:
            # Form verilerini al ve temizle
            ad = request.POST.get('ad', '').strip()
            aciklama = request.POST.get('aciklama', '').strip()
            
            # Kategori adı zorunlu alan kontrolü
            if not ad:
                messages.error(request, 'Kategori adı gereklidir!')
                return redirect('kategori_ekle')
            
            # Aynı isimde kategori var mı kontrol et (büyük/küçük harf duyarsız)
            if Kategori.objects.filter(ad__iexact=ad).exists():
                messages.error(request, 'Bu isimde bir kategori zaten mevcut!')
                return redirect('kategori_ekle')
            
            # Yeni kategoriyi oluştur
            kategori = Kategori.objects.create(
                ad=ad,
                aciklama=aciklama
            )
            
            # Başarı mesajı göster ve kategori listesine yönlendir
            messages.success(request, f'"{kategori.ad}" kategorisi başarıyla eklendi.')
            return redirect('kategori_listesi')
            
        except Exception as e:
            # Genel hata durumu
            messages.error(request, f'Kategori eklenirken hata oluştu: {str(e)}')
    
    # GET isteği - form göster
    return render(request, 'kategori/ekle.html')

@admin_aware_login_required
def kategori_duzenle(request, kategori_id):
    """
    Kategori Düzenleme View'ı (Sadece Admin)
    
    GET: Düzenleme formunu gösterir (mevcut kategori bilgileri ile)
    POST: Kategori bilgilerini günceller
    
    Özellikler:
    - Sadece admin kullanıcılar erişebilir
    - Mevcut kategori bilgilerini form'a yükleme
    - Form validasyonu
    - Benzersiz kategori adı kontrolü
    - Hata yönetimi
    
    Args:
        request: HTTP request objesi
        kategori_id: Düzenlenecek kategorinin ID'si
        
    Returns:
        HttpResponse: Kategori düzenleme formu veya kategori listesi
    """
    # Sadece admin kullanıcılar kategori düzenleyebilir
    if not request.user.is_staff:
        messages.error(request, 'Kategori düzenleme yetkiniz bulunmamaktadır. Sadece admin kullanıcılar kategori düzenleyebilir.')
        return redirect('kategori_listesi')
    
    # Kategoriyi bul (bulunamazsa 404 hatası)
    kategori = get_object_or_404(Kategori, id=kategori_id)
    
    if request.method == 'POST':
        try:
            # Form verilerini al ve temizle
            ad = request.POST.get('ad', '').strip()
            aciklama = request.POST.get('aciklama', '').strip()
            
            # Kategori adı zorunlu alan kontrolü
            if not ad:
                messages.error(request, 'Kategori adı gereklidir!')
                return redirect('kategori_duzenle', kategori_id=kategori_id)
            
            # Aynı isimde başka kategori var mı kontrol et (kendisi hariç)
            if Kategori.objects.filter(ad__iexact=ad).exclude(id=kategori_id).exists():
                messages.error(request, 'Bu isimde başka bir kategori zaten mevcut!')
                return redirect('kategori_duzenle', kategori_id=kategori_id)
            
            # Kategori bilgilerini güncelle
            kategori.ad = ad
            kategori.aciklama = aciklama
            kategori.save()
            
            # Başarı mesajı göster ve kategori listesine yönlendir
            messages.success(request, f'"{kategori.ad}" kategorisi başarıyla güncellendi.')
            return redirect('kategori_listesi')
            
        except Exception as e:
            # Genel hata durumu
            messages.error(request, f'Kategori güncellenirken hata oluştu: {str(e)}')
    
    # GET isteği - form göster (mevcut kategori bilgileri ile)
    context = {
        'kategori': kategori
    }
    
    return render(request, 'kategori/duzenle.html', context)

@admin_aware_login_required
def kategori_sil(request, kategori_id):
    """
    Kategori Silme View'ı (Sadece Admin)
    
    GET: Silme onay sayfasını gösterir
    POST: Kategoriyi siler (ilişkili ürünlerle birlikte)
    
    Özellikler:
    - Sadece admin kullanıcılar erişebilir
    - Silme onayı
    - İlişkili ürünlerle birlikte silme
    - Güvenli silme işlemi
    - Hata yönetimi
    
    Args:
        request: HTTP request objesi
        kategori_id: Silinecek kategorinin ID'si
        
    Returns:
        HttpResponse: Silme onay sayfası veya kategori listesi
    """
    # Sadece admin kullanıcılar kategori silebilir
    if not request.user.is_staff:
        messages.error(request, 'Kategori silme yetkiniz bulunmamaktadır. Sadece admin kullanıcılar kategori silebilir.')
        return redirect('kategori_listesi')
    
    # Kategoriyi bul (bulunamazsa 404 hatası)
    kategori = get_object_or_404(Kategori, id=kategori_id)
    
    if request.method == 'POST':
        try:
            # Kategori adını ve ürün sayısını kaydet (silme sonrası mesaj için)
            kategori_ad = kategori.ad
            urun_sayisi = kategori.urun_set.count()
            
            # Kategoriyi sil (ilişkili ürünler de silinecek - CASCADE)
            kategori.delete()
            
            # Başarı mesajı göster ve kategori listesine yönlendir
            if urun_sayisi > 0:
                messages.success(request, f'"{kategori_ad}" kategorisi ve {urun_sayisi} ürünü başarıyla silindi.')
            else:
                messages.success(request, f'"{kategori_ad}" kategorisi başarıyla silindi.')
                
            return redirect('kategori_listesi')
            
        except Exception as e:
            # Genel hata durumu
            messages.error(request, f'Kategori silinirken hata oluştu: {str(e)}')
            return redirect('kategori_listesi')
    
    # GET isteği - onay sayfası göster
    # Kategorinin ürün sayısını hesapla
    urun_sayisi = kategori.urun_set.count()
    
    context = {
        'kategori': kategori,
        'urun_sayisi': urun_sayisi,
    }
    
    return render(request, 'kategori/sil.html', context) 