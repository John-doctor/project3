"""blogs 应用的视图：首页列表、文章详情、新建和编辑。"""
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm
from .models import BlogPost


def home(request):
    """首页：按创建时间从新到旧列出所有文章，任何人（含游客）都能看。"""
    posts = BlogPost.objects.order_by('-date_added', '-pk')
    return render(request, 'blogs/home.html', {'posts': posts})


def detail(request, pk):
    """文章详情：公开可读；不存在时返回 404。"""
    post = get_object_or_404(BlogPost, pk=pk)
    return render(request, 'blogs/detail.html', {'post': post})


@login_required
def new_post(request):
    """新建文章：仅登录用户；保存后 owner 设为当前登录用户。"""
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)  # 先别写库，补上作者
            post.owner = request.user
            post.save()
            return redirect('blogs:detail', pk=post.pk)
    else:
        form = PostForm()
    return render(request, 'blogs/edit_post.html', {'form': form, 'is_new': True})


@login_required
def edit_post(request, pk):
    """编辑文章：仅文章作者本人；其他人返回 403。"""
    post = get_object_or_404(BlogPost, pk=pk)
    # 权限检查：登录用户必须就是这篇文章的作者
    if post.owner != request.user:
        # 403：非作者不能编辑；带上有权限提示的文章页
        return render(request, '403.html', {'post': post}, status=403)

    if request.method == 'POST':
        # instance=post 让表单校验通过后更新原来那一行（保持 pk 和作者）
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blogs:detail', pk=post.pk)
    else:
        # GET：用已有文章内容预填表单
        form = PostForm(instance=post)
    return render(request, 'blogs/edit_post.html', {'form': form, 'post': post, 'is_new': False})

