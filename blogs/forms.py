"""新建和编辑文章共用的表单。

ModelForm 只让用户填写 title 和 text；date_added 自动生成、owner 由视图赋给当前用户。
"""
from django import forms

from .models import BlogPost


class PostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ['title', 'text']
