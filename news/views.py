from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, F
from django.core.paginator import Paginator
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DeleteView
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import login as auth_login
from django.contrib import messages
from .models import Post, Category, Comment
from .forms import CommentForm, RegisterForm, PostForm


def index(request):
    latest_news = Post.objects.all().order_by('-created_at')[:8]
    random_news = Post.objects.all().order_by('?')[:4]
    popular_news = Post.objects.all().order_by('-views')[:4]
    return render(request, 'index.html', {
        'latest_news': latest_news,
        'random_news': random_news,
        'popular_news': popular_news
    })


def all_news(request):
    posts_list = Post.objects.all().order_by('-created_at')
    paginator = Paginator(posts_list, 6)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    return render(request, 'all-news.html', {'posts': posts})


def read_news(request, pk):
    Post.objects.filter(pk=pk).update(views=F('views') + 1)
    post = get_object_or_404(Post, pk=pk)

    similar_news = Post.objects.filter(category=post.category).exclude(pk=post.pk).order_by('?')[:4]
    comments = post.comments.filter(is_approved=True)

    if request.method == 'POST':
        form = CommentForm(request.POST, user=request.user)
        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.post = post
            if request.user.is_authenticated:
                new_comment.user = request.user
                new_comment.author_name = request.user.username
            new_comment.save()
            messages.success(request, 'Ваш комментарий успешно добавлен!')
            return redirect('read-news', pk=post.pk)
    else:
        form = CommentForm(user=request.user)

    return render(request, 'read-news.html', {
        'post': post,
        'similar_news': similar_news,
        'comments': comments,
        'form': form,
    })


def news_by_category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    posts_list = Post.objects.filter(category=category).order_by('-created_at')
    paginator = Paginator(posts_list, 6)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    return render(request, 'news-by-category.html', {
        'category': category,
        'posts': posts
    })


def search(request):
    if request.method == "GET" and 'q' in request.GET:
        q = request.GET.get('q', '').strip()
        if q:
            results = Post.objects.filter(Q(title__icontains=q) | Q(content__icontains=q)).order_by('-created_at')
            return render(request, 'search-results.html', {'results': results, 'query': q})
    return render(request, 'search.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('index')

    next_url = request.GET.get('next', request.POST.get('next', ''))

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}! Аккаунт успешно создан.')
            return redirect(next_url if next_url else 'index')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form, 'next': next_url})


@login_required
@require_POST
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    post_pk = comment.post.pk
    if comment.user == request.user or request.user.is_staff:
        comment.delete()
        messages.success(request, 'Комментарий удалён.')
    return redirect('read-news', pk=post_pk)


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

class PostCreateView(StaffRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'post_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Статья успешно опубликована!')
        return response

    def get_success_url(self):
        return reverse_lazy('read-news', kwargs={'pk': self.object.pk})

class PostUpdateView(StaffRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'post_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Статья успешно обновлена!')
        return response

    def get_success_url(self):
        return reverse_lazy('read-news', kwargs={'pk': self.object.pk})

class PostDeleteView(StaffRequiredMixin, DeleteView):
    model = Post
    template_name = 'post_confirm_delete.html'
    success_url = reverse_lazy('index')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Статья удалена.')
        return super().delete(request, *args, **kwargs)
