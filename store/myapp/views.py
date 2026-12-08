from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductUpdateForm
from .models import Category, Product, Size, Subcategory

NUMBER_OF_POSTS_PER_PAGE = 10


def paginator(request, product_list, number):
    paginator = Paginator(product_list, number)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def index(request):
    items = Product.objects.all()
    context = {
        'items': items
    }
    return render(request, "myapp/index.html", context)


def categorys(request, slug):
    category = get_object_or_404(Category, slug=slug)
    subcategorys = Subcategory.objects.filter(category=category)
    product_list = Product.objects.filter(subcategory__category=category)
    sizes = Size.objects.filter(product__in=product_list).distinct()
    items = paginator(request, product_list, NUMBER_OF_POSTS_PER_PAGE)
    title = category
    context = {
        'subcategorys': subcategorys,
        'items': items,
        'title': title,
        'sizes': sizes,
        'category': category,
    }
    return render(request, 'myapp/category_list.html', context)


def subcategorys(request, slug):
    subcategory = get_object_or_404(Subcategory, slug=slug)
    product_list = Product.objects.filter(subcategory=subcategory)
    items = paginator(request, product_list, NUMBER_OF_POSTS_PER_PAGE)
    title = subcategory
    context = {
        'items': items,
        'title': title,
        'subcategory': subcategory,
    }
    return render(request, 'myapp/subcategory_list.html', context)


def category_size(request, category_slug, size_slug):
    category = get_object_or_404(Category, slug=category_slug)
    subcategorys = Subcategory.objects.filter(category=category)
    size = get_object_or_404(Size, slug=size_slug)
    product_list = Product.objects.filter(subcategory__in=subcategorys, sizes=size)
    items = paginator(request, product_list, NUMBER_OF_POSTS_PER_PAGE)
    title = size
    context = {
        'items': items,
        'title': title,
        'size': size,
        'category': category,
    }
    return render(request, 'myapp/size_list.html', context)


def contact(request):
    return render(request, "myapp/contact.html")


def cart(request):
    return redirect("users:users_cart")


def product(request, id: int):
    item = get_object_or_404(Product, id=id)
    context = {
        'item': item
    }
    return render(request, "myapp/product.html", context)


@login_required
def update_product(request, product_id: int):
    if not request.user.is_staff:
        raise PermissionDenied

    product = get_object_or_404(Product, id=product_id)
    if request.method == "POST":
        form = ProductUpdateForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Товар успешно обновлён")
            return redirect("myapp:index")
    else:
        form = ProductUpdateForm(instance=product)

    context = {
        "product": product,
        "form": form,
    }
    return render(request, "myapp/update_product.html", context)
