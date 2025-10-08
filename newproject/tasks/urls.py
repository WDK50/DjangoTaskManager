from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework_simplejwt.views import TokenVerifyView
from django.views.generic import TemplateView
from . import views
from .views import task_api

urlpatterns = [
    path("", views.index, name="index"),
    path("tasks/", views.tasker, name="tasker"),
    path("home/", views.home, name="home"),
    path("register/", views.sign_up, name="register"),
    path("login/", views.sign_in, name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("test/", views.test, name="test"),
    path("update/<int:id>/", views.update_task, name="update_task"),
    path("del/<str:item_id>", views.remove, name="del"),
    path("test/", TemplateView.as_view(template_name="test.html")),
    path("api/taskapi/", task_api, name="task_api"),
    path("api/taskapi/<int:id>/", task_api, name="task_detail"),
    path("tester/", views.tester, name="tester"),
    path("api/token/verify/", TokenVerifyView.as_view(), name="token_verify"),
    path("api/loggin/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]