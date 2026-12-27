"""blogs 应用的数据模型：一篇文章 = 数据库表里的一行。"""
from django.conf import settings
from django.db import models


class BlogPost(models.Model):
    """一篇博客文章。"""

    # 标题：最多 160 个字符，必填
    title = models.CharField(max_length=160)
    # 正文：任意长文本，必填
    text = models.TextField()
    # 创建时间：第一次保存时自动写入，之后不随编辑改变
    date_added = models.DateTimeField(auto_now_add=True)
    # 作者：连接到 Django 的用户表；作者账号被删时级联删除其文章
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )

    def __str__(self):
        return self.title
