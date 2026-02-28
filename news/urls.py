from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('all-news/', views.all_news, name='all-news'),
    path('post/<int:pk>/', views.read_news, name='read-news'),
    path('category/<slug:category_slug>/', views.news_by_category, name='news-by-category'),
    path('search/', views.search, name='search'),
    path('register/', views.register, name='register'),
    path('comment/<int:pk>/delete/', views.delete_comment, name='delete-comment'),
    path('post/new/', views.PostCreateView.as_view(), name='post-create'),
    path('post/<int:pk>/edit/', views.PostUpdateView.as_view(), name='post-update'),
    path('post/<int:pk>/delete/', views.PostDeleteView.as_view(), name='post-delete'),
]
