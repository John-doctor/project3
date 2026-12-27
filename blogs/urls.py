"""blogs 应用的路由，由 Blog/urls.py 用 include 挂载。"""
from django.urls import path

from . import views

app_name = 'blogs'

urlpatterns = [
    path('', views.home, name='home'),
    path('posts/new/', views.new_post, name='new_post'),
    # <int:pk> 会匹配 /posts/7/ 并把 7 传给视图的 pk 参数
    path('posts/<int:pk>/', views.detail, name='detail'),
    path('posts/<int:pk>/edit/', views.edit_post, name='edit_post'),
]
