from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "",
        RedirectView.as_view(
            pattern_name="accounts:login",
            permanent=False,
        ),
    ),

    path("", include("accounts.urls")),

    path("employee/", include("employee.urls")),
    path("manager/", include("manager.urls")),
    path("finance/", include("finance.urls")),
    path("hrd/", include("hrd.urls")),
    path("chatbot/", include("chatbot.urls")),
]


urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT,
)