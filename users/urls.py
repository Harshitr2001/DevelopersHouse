from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.UserLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    path("", views.profile_list, name="profiles"),
    path("profile/<uuid:pk>/", views.profile_detail, name="user-profile"),
    path("account/", views.account, name="account"),
    path("edit-account/", views.edit_account, name="edit-account"),
    path("create-skill/", views.create_skill, name="create-skill"),
    path("update-skill/<uuid:pk>/", views.update_skill, name="update-skill"),
    path("delete-skill/<uuid:pk>/", views.delete_skill, name="delete-skill"),
    path("inbox/", views.inbox, name="inbox"),
    path("message/<uuid:pk>/", views.message_detail, name="message"),
    path("create-message/<uuid:pk>/", views.create_message, name="create-message"),
]
