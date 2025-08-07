# -*- coding: utf-8 -*-
"""
Admin View'ları - CRM Ürün Yönetimi Sistemi

Bu dosya, admin kullanıcıları için giriş, çıkış ve yönetim view'larını içerir.
Admin kullanıcıları özel yetkilere sahip olup sistem yönetimini yapabilir.

İçerik:
- admin_login: Admin girişi
- admin_logout: Admin çıkışı
- admin_dashboard: Admin dashboard'u
- user_management: Kullanıcı yönetimi
- user_edit: Kullanıcı düzenleme
- user_delete: Kullanıcı silme

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from ..models.admin_user import AdminUser
from ..models.urun import Urun
from ..models.kategori import Kategori
import hashlib

def hash_password(password):
    """
    Şifreyi hash'ler
    """
    return hashlib.sha256(password.encode()).hexdigest()

def admin_login(request):
    """
    Admin Girişi View'ı
    
    GET: Admin giriş formunu gösterir
    POST: Admin bilgilerini doğrular ve giriş yapar
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Admin giriş sayfası veya admin dashboard'a yönlendirme
    """
    # Eğer admin zaten giriş yapmışsa admin dashboard'a yönlendir
    # Geçici olarak devre dışı bırakıyoruz
    # if 'admin_user_id' in request.session:
    #     return redirect('admin_dashboard')
    
    if request.method == 'POST':
        # Form verilerini al
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password')
        
        if username and password:
            # Admin kullanıcısını bul
            try:
                admin_user = AdminUser.objects.get(username=username, is_active=True)
                
                # Şifreyi kontrol et
                if admin_user.password == hash_password(password):
                    # Giriş başarılı - session'a admin bilgilerini kaydet
                    request.session['admin_user_id'] = admin_user.id
                    request.session['admin_username'] = admin_user.username
                    request.session['admin_full_name'] = admin_user.get_full_name()
                    request.session['admin_yetki'] = admin_user.yetki_seviyesi
                    
                    messages.success(request, f'Hoş geldiniz, {admin_user.get_full_name()}!')
                    return redirect('admin_dashboard')
                else:
                    messages.error(request, 'Kullanıcı adı veya şifre hatalı!')
            except AdminUser.DoesNotExist:
                messages.error(request, 'Kullanıcı adı veya şifre hatalı!')
        else:
            messages.error(request, 'Lütfen tüm alanları doldurun!')
    
    # GET isteği veya başarısız POST - admin giriş formunu göster
    print("Admin login template rendering...")
    return render(request, 'admin/login.html')

def admin_logout(request):
    """
    Admin Çıkışı View'ı
    
    Admin'i sistemden çıkarır ve admin giriş sayfasına yönlendirir.
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Admin giriş sayfasına yönlendirme
    """
    # Session'dan admin bilgilerini temizle
    if 'admin_user_id' in request.session:
        del request.session['admin_user_id']
    if 'admin_username' in request.session:
        del request.session['admin_username']
    if 'admin_full_name' in request.session:
        del request.session['admin_full_name']
    if 'admin_yetki' in request.session:
        del request.session['admin_yetki']
    
    messages.success(request, 'Başarıyla çıkış yaptınız.')
    return redirect('admin_login')

def admin_required(view_func):
    """
    Admin girişi gerektiren decorator
    """
    def wrapper(request, *args, **kwargs):
        if 'admin_user_id' not in request.session:
            messages.error(request, 'Bu sayfaya erişmek için admin girişi yapmalısınız!')
            return redirect('admin_login')
        return view_func(request, *args, **kwargs)
    return wrapper

@admin_required
def admin_dashboard(request):
    """
    Admin Dashboard View'ı
    
    Admin paneli ana sayfası - sistem genelinde istatistikler ve özet bilgiler gösterir.
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Admin dashboard sayfası
    """
    # Admin kullanıcısını al
    admin_user = get_object_or_404(AdminUser, id=request.session['admin_user_id'])
    
    # İstatistikler
    toplam_urun = Urun.objects.count()
    toplam_kategori = Kategori.objects.count()
    
    # Son eklenen ürünler (son 5)
    son_urunler = Urun.objects.select_related('kategori', 'ekleyen_kullanici').order_by('-olusturma_tarihi')[:5]
    
    # Bu ay eklenen ürün sayısı
    bu_ay_baslangic = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    bu_ay_urun = Urun.objects.filter(olusturma_tarihi__gte=bu_ay_baslangic).count()
    
    # Bu ay eklenen kategori sayısı
    bu_ay_kategori = Kategori.objects.filter(olusturma_tarihi__gte=bu_ay_baslangic).count()
    
    context = {
        'admin_user': admin_user,
        'toplam_urun': toplam_urun,
        'toplam_kategori': toplam_kategori,
        'son_urunler': son_urunler,
        'bu_ay_urun': bu_ay_urun,
        'bu_ay_kategori': bu_ay_kategori,
    }
    
    return render(request, 'admin/dashboard.html', context)

@admin_required
def user_management(request):
    """
    Kullanıcı Yönetimi View'ı
    
    Tüm kullanıcıları listeler ve yönetim işlemleri yapar.
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Kullanıcı yönetimi sayfası
    """
    # Admin kullanıcısını al
    admin_user = get_object_or_404(AdminUser, id=request.session['admin_user_id'])
    
    # Yetki kontrolü
    if not admin_user.can_manage_users():
        messages.error(request, 'Bu sayfaya erişim yetkiniz bulunmamaktadır!')
        return redirect('admin_dashboard')
    
    # Normal kullanıcıları al
    normal_kullanicilar = User.objects.all().order_by('-date_joined')
    
    # Admin kullanıcılarını al
    admin_kullanicilar = AdminUser.objects.all().order_by('-olusturma_tarihi')
    
    # Arama filtresi
    search = request.GET.get('search', '')
    if search:
        normal_kullanicilar = normal_kullanicilar.filter(
            username__icontains=search
        ) | normal_kullanicilar.filter(
            first_name__icontains=search
        ) | normal_kullanicilar.filter(
            last_name__icontains=search
        ) | normal_kullanicilar.filter(
            email__icontains=search
        )
        
        admin_kullanicilar = admin_kullanicilar.filter(
            username__icontains=search
        ) | admin_kullanicilar.filter(
            first_name__icontains=search
        ) | admin_kullanicilar.filter(
            last_name__icontains=search
        ) | admin_kullanicilar.filter(
            email__icontains=search
        )
    
    # İstatistikleri hesapla
    toplam_normal_kullanici = User.objects.count()
    toplam_admin_kullanici = AdminUser.objects.count()
    toplam_kullanici = toplam_normal_kullanici + toplam_admin_kullanici
    
    aktif_normal_kullanici = User.objects.filter(is_active=True).count()
    aktif_admin_kullanici = AdminUser.objects.filter(is_active=True).count()
    aktif_kullanici = aktif_normal_kullanici + aktif_admin_kullanici
    
    pasif_normal_kullanici = User.objects.filter(is_active=False).count()
    pasif_admin_kullanici = AdminUser.objects.filter(is_active=False).count()
    pasif_kullanici = pasif_normal_kullanici + pasif_admin_kullanici
    
    context = {
        'admin_user': admin_user,
        'normal_kullanicilar': normal_kullanicilar,
        'admin_kullanicilar': admin_kullanicilar,
        'search': search,
        'toplam_kullanici': toplam_kullanici,
        'aktif_kullanici': aktif_kullanici,
        'pasif_kullanici': pasif_kullanici,
        'toplam_normal_kullanici': toplam_normal_kullanici,
        'toplam_admin_kullanici': toplam_admin_kullanici,
    }
    
    return render(request, 'admin/user_management.html', context)

@admin_required
def user_edit(request, user_id):
    """
    Kullanıcı Düzenleme View'ı
    
    Args:
        request: HTTP request objesi
        user_id: Düzenlenecek kullanıcının ID'si
        
    Returns:
        HttpResponse: Kullanıcı düzenleme sayfası veya redirect
    """
    # Admin kullanıcısını al
    admin_user = get_object_or_404(AdminUser, id=request.session['admin_user_id'])
    
    # Yetki kontrolü
    if not admin_user.can_manage_users():
        messages.error(request, 'Bu işlem için yetkiniz bulunmamaktadır!')
        return redirect('user_management')
    
    # Kullanıcıyı al
    kullanici = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        # Form verilerini al
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        is_active = request.POST.get('is_active') == '1'
        
        # Kullanıcıyı güncelle
        kullanici.username = username
        kullanici.first_name = first_name
        kullanici.last_name = last_name
        kullanici.email = email
        kullanici.is_active = is_active
        kullanici.save()
        
        messages.success(request, f'{kullanici.username} kullanıcısı başarıyla güncellendi!')
        return redirect('user_management')
    
    context = {
        'admin_user': admin_user,
        'kullanici': kullanici,
    }
    
    return render(request, 'admin/user_edit.html', context)

@admin_required
def user_delete(request, user_id):
    """
    Kullanıcı Silme View'ı
    
    Args:
        request: HTTP request objesi
        user_id: Silinecek kullanıcının ID'si
        
    Returns:
        HttpResponse: Redirect
    """
    # Admin kullanıcısını al
    admin_user = get_object_or_404(AdminUser, id=request.session['admin_user_id'])
    
    # Yetki kontrolü
    if not admin_user.can_manage_users():
        messages.error(request, 'Bu işlem için yetkiniz bulunmamaktadır!')
        return redirect('user_management')
    
    # Kullanıcıyı al
    kullanici = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        # Kullanıcıyı sil
        kullanici_adi = kullanici.username
        kullanici.delete()
        messages.success(request, f'{kullanici_adi} kullanıcısı başarıyla silindi!')
        return redirect('user_management')
    
    context = {
        'admin_user': admin_user,
        'kullanici': kullanici,
    }
    
    return render(request, 'admin/user_delete.html', context)

@admin_required
def user_activate(request, user_id):
    """
    Kullanıcı Aktif Yapma View'ı (AJAX)
    
    Args:
        request: HTTP request objesi
        user_id: Aktif yapılacak kullanıcının ID'si
        
    Returns:
        JsonResponse: İşlem sonucu
    """
    # Admin kullanıcısını al
    admin_user = get_object_or_404(AdminUser, id=request.session['admin_user_id'])
    
    # Yetki kontrolü
    if not admin_user.can_manage_users():
        return JsonResponse({'success': False, 'error': 'Yetkiniz bulunmamaktadır!'})
    
    try:
        kullanici = get_object_or_404(User, id=user_id)
        kullanici.is_active = True
        kullanici.save()
        return JsonResponse({'success': True, 'message': f'{kullanici.username} aktif hale getirildi!'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@admin_required
def user_deactivate(request, user_id):
    """
    Kullanıcı Pasif Yapma View'ı (AJAX)
    
    Args:
        request: HTTP request objesi
        user_id: Pasif yapılacak kullanıcının ID'si
        
    Returns:
        JsonResponse: İşlem sonucu
    """
    # Admin kullanıcısını al
    admin_user = get_object_or_404(AdminUser, id=request.session['admin_user_id'])
    
    # Yetki kontrolü
    if not admin_user.can_manage_users():
        return JsonResponse({'success': False, 'error': 'Yetkiniz bulunmamaktadır!'})
    
    try:
        kullanici = get_object_or_404(User, id=user_id)
        kullanici.is_active = False
        kullanici.save()
        return JsonResponse({'success': True, 'message': f'{kullanici.username} pasif hale getirildi!'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@admin_required
def user_create(request):
    """
    Yeni Kullanıcı Oluşturma View'ı
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Kullanıcı oluşturma sayfası veya redirect
    """
    # Admin kullanıcısını al
    admin_user = get_object_or_404(AdminUser, id=request.session['admin_user_id'])
    
    # Yetki kontrolü
    if not admin_user.can_manage_users():
        messages.error(request, 'Bu işlem için yetkiniz bulunmamaktadır!')
        return redirect('user_management')
    
    if request.method == 'POST':
        # Form verilerini al
        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        is_active = request.POST.get('is_active') == '1'
        user_type = request.POST.get('user_type', 'normal')  # normal veya admin
        
        # Validasyon
        if not username or not email or not password:
            messages.error(request, 'Kullanıcı adı, email ve şifre zorunludur!')
            return render(request, 'admin/user_create.html', {
                'admin_user': admin_user,
                'form_data': request.POST
            })
        
        if password != password_confirm:
            messages.error(request, 'Şifreler eşleşmiyor!')
            return render(request, 'admin/user_create.html', {
                'admin_user': admin_user,
                'form_data': request.POST
            })
        
        if len(password) < 6:
            messages.error(request, 'Şifre en az 6 karakter olmalıdır!')
            return render(request, 'admin/user_create.html', {
                'admin_user': admin_user,
                'form_data': request.POST
            })
        
        # Kullanıcı adı benzersizlik kontrolü
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Bu kullanıcı adı zaten kullanılıyor!')
            return render(request, 'admin/user_create.html', {
                'admin_user': admin_user,
                'form_data': request.POST
            })
        
        # Email benzersizlik kontrolü
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Bu email adresi zaten kullanılıyor!')
            return render(request, 'admin/user_create.html', {
                'admin_user': admin_user,
                'form_data': request.POST
            })
        
        # Admin kullanıcısı için ek kontrol
        if user_type == 'admin':
            if AdminUser.objects.filter(username=username).exists():
                messages.error(request, 'Bu kullanıcı adı admin kullanıcıları arasında zaten kullanılıyor!')
                return render(request, 'admin/user_create.html', {
                    'admin_user': admin_user,
                    'form_data': request.POST
                })
        
        try:
            if user_type == 'admin':
                # Admin kullanıcısı oluştur
                new_admin_user = AdminUser.objects.create(
                    username=username,
                    password=hash_password(password),
                    first_name=first_name,
                    last_name=last_name,
                    email=email,
                    yetki_seviyesi='admin',
                    is_active=is_active
                )
                
                # Normal Django User da oluştur (admin girişi için)
                django_user = User.objects.create_user(
                    username=username,
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    password=password,
                    is_active=is_active
                )
                
                messages.success(request, f'{new_admin_user.username} admin kullanıcısı başarıyla oluşturuldu!')
            else:
                # Normal kullanıcı oluştur
                new_user = User.objects.create_user(
                    username=username,
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                    password=password,
                    is_active=is_active
                )
                
                messages.success(request, f'{new_user.username} kullanıcısı başarıyla oluşturuldu!')
            
            return redirect('user_management')
            
        except Exception as e:
            messages.error(request, f'Kullanıcı oluşturulurken hata oluştu: {str(e)}')
            return render(request, 'admin/user_create.html', {
                'admin_user': admin_user,
                'form_data': request.POST
            })
    
    context = {
        'admin_user': admin_user,
    }
    
    return render(request, 'admin/user_create.html', context)

 