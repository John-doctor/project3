"""把 BlogPost 注册到 /admin/ 管理后台。"""
from django.contrib import admin

from .models import BlogPost

admin.site.register(BlogPost)
