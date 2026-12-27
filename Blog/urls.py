"""Blog 项目的总路由：把请求分给 admin、账号登录和 blogs 应用。"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Django 自带的登录/退出（以及 /accounts/password_reset/ 等）
    path('accounts/', include('django.contrib.auth.urls')),
    # 其余路径全部交给 blogs.urls 去匹配
    path('', include('blogs.urls')),
]
