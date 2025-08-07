# -*- coding: utf-8 -*-
"""
Context Processors - CRM Ürün Yönetimi Sistemi

Bu dosya, tüm template'lere otomatik olarak gönderilecek context değişkenlerini tanımlar.
"""

def admin_context(request):
    """
    Admin bilgilerini tüm template'lere gönderen context processor
    
    Args:
        request: HTTP request objesi
        
    Returns:
        dict: Admin bilgilerini içeren context
    """
    context = {
        'is_admin': False,
        'admin_user': None,
    }
    
    # Kullanıcı giriş yapmışsa ve admin session'ı varsa
    if request.user.is_authenticated and 'admin_user_id' in request.session:
        try:
            from .models.admin_user import AdminUser
            admin_user_id = request.session['admin_user_id']
            
            admin_user = AdminUser.objects.get(id=admin_user_id)
            context.update({
                'is_admin': True,
                'admin_user': admin_user,
            })
        except Exception as e:
            pass
    
    return context 