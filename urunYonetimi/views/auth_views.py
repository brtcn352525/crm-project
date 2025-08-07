# -*- coding: utf-8 -*-
"""
Kimlik Doğrulama View'ları - CRM Ürün Yönetimi Sistemi

Bu dosya, kullanıcı girişi, çıkışı ve kayıt işlemlerini yöneten view'ları içerir.
Django'nun built-in authentication sistemini kullanır.

İçerik:
- login_view: Kullanıcı girişi
- logout_view: Kullanıcı çıkışı  
- register_view: Yeni kullanıcı kaydı

Yazar: CRM Sistem Geliştirici
Tarih: 2024
"""

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import IntegrityError

def login_view(request):
    """
    Kullanıcı Girişi View'ı
    
    GET: Giriş formunu gösterir
    POST: Kullanıcı bilgilerini doğrular ve giriş yapar
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Giriş sayfası veya dashboard'a yönlendirme
    """
    # Eğer kullanıcı zaten giriş yapmışsa dashboard'a yönlendir
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        # Form verilerini al
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password')
        
        # Kullanıcıyı doğrula
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Giriş başarılı - kullanıcıyı sisteme giriş yaptır
            login(request, user)
            messages.success(request, f'Hoş geldiniz, {user.username}!')
            return redirect('dashboard')
        else:
            # Giriş başarısız - hata mesajı göster
            messages.error(request, 'Kullanıcı adı veya şifre hatalı!')
    
    # GET isteği veya başarısız POST - giriş formunu göster
    return render(request, 'login.html')

@login_required
def logout_view(request):
    """
    Kullanıcı Çıkışı View'ı
    
    Kullanıcıyı sistemden çıkarır ve giriş sayfasına yönlendirir.
    @login_required decorator'ı ile sadece giriş yapmış kullanıcılar erişebilir.
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Giriş sayfasına yönlendirme
    """
    # Admin session'ını temizle
    if 'admin_user_id' in request.session:
        del request.session['admin_user_id']
    if 'admin_username' in request.session:
        del request.session['admin_username']
    if 'admin_full_name' in request.session:
        del request.session['admin_full_name']
    if 'admin_yetki' in request.session:
        del request.session['admin_yetki']
    
    # Kullanıcıyı sistemden çıkar
    logout(request)
    messages.success(request, 'Başarıyla çıkış yaptınız.')
    return redirect('login')

def register_view(request):
    """
    Kullanıcı Kaydı View'ı
    
    GET: Kayıt formunu gösterir
    POST: Yeni kullanıcı oluşturur ve otomatik giriş yapar
    
    Özellikler:
    - Kullanıcı adı, email, şifre validasyonu
    - Şifre eşleşme kontrolü
    - Email format kontrolü
    - Benzersiz kullanıcı adı kontrolü
    - Otomatik giriş yapma
    
    Args:
        request: HTTP request objesi
        
    Returns:
        HttpResponse: Kayıt sayfası veya dashboard'a yönlendirme
    """
    # Eğer kullanıcı zaten giriş yapmışsa dashboard'a yönlendir
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        try:
            # Form verilerini al ve temizle
            username = request.POST.get('username', '').strip()
            email = request.POST.get('email', '').strip()
            password1 = request.POST.get('password1')
            password2 = request.POST.get('password2')
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            
            # Zorunlu alanları kontrol et
            if not all([username, email, password1, password2]):
                messages.error(request, 'Lütfen tüm gerekli alanları doldurun!')
                return render(request, 'register.html')
            
            # Şifre eşleşme kontrolü
            if password1 != password2:
                messages.error(request, 'Şifreler eşleşmiyor!')
                return render(request, 'register.html')
            
            # Şifre uzunluk kontrolü
            if len(password1) < 6:
                messages.error(request, 'Şifre en az 6 karakter olmalıdır!')
                return render(request, 'register.html')
            
            # Email format kontrolü
            if '@' not in email or '.' not in email:
                messages.error(request, 'Geçerli bir email adresi giriniz!')
                return render(request, 'register.html')
            
            # Kullanıcı adı uzunluk kontrolü
            if len(username) < 3:
                messages.error(request, 'Kullanıcı adı en az 3 karakter olmalıdır!')
                return render(request, 'register.html')
            
            # Yeni kullanıcı oluştur
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password1,
                first_name=first_name,
                last_name=last_name
            )
            
            # Kullanıcıyı otomatik giriş yaptır
            login(request, user)
            messages.success(request, f'Hoş geldiniz, {user.username}! Kayıt işleminiz başarıyla tamamlandı.')
            return redirect('dashboard')
            
        except IntegrityError:
            # Aynı kullanıcı adı veya email zaten mevcut
            messages.error(request, 'Bu kullanıcı adı veya email zaten kullanılıyor!')
        except Exception as e:
            # Genel hata durumu
            messages.error(request, f'Kayıt işlemi sırasında hata oluştu: {str(e)}')
    
    # GET isteği - kayıt formunu göster
    return render(request, 'register.html') 