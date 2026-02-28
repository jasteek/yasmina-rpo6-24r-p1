from .models import Advertisement, Category


def random_ads(request):
    """Context processor that returns 4 random active advertisements."""
    ads = Advertisement.objects.filter(is_active=True).order_by('?')[:4]
    return {'random_ads': ads}


def all_categories(request):
    """Context processor that returns all categories for navigation."""
    categories = Category.objects.all()
    return {'nav_categories': categories}
