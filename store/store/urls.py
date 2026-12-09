from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf.urls.static import static
from django.conf import settings

admin.site.site_header = "Wish — управление магазином"
admin.site.site_title = "Wish admin"
admin.site.index_title = "Панель управления"

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='myapp:index', permanent=False)),
    path('admin/', admin.site.urls),
    path('myapp/', include('myapp.urls', namespace='myapp')),
    path('users/', include('users.urls', namespace='users')),
    path('cart/', include('cart.urls', namespace='cart')),
    path('orders/', include('orders.urls', namespace='orders')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
