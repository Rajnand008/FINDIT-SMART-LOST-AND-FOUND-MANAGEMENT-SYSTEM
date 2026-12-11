"""
URL configuration for findit project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from django.conf import settings
from django.conf.urls.static import static

from lostfound.views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', RegisterView.as_view()),
    
    path('login/', obtain_auth_token),
    path('profile/', ProfileView.as_view()),
    path('logout/', LogoutView.as_view()),

    path('items/', ItemListView.as_view()),
    path('items/<int:pk>/', ItemDetailView.as_view()),

    path('matches/', MatchListView.as_view()),
    path('matches/<int:pk>/', MatchUpdateView.as_view()),
    path('matches/<int:pk>/messages/', MessageView.as_view()),

    path('notifications/', NotificationListView.as_view()),
    path('notifications/<int:pk>/', NotificationUpdateView.as_view()),

    path('change-password/', ChangePasswordView.as_view()),
    path('my-items/', MyItemsView.as_view()),

]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)