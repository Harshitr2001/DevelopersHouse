from django.urls import path

from . import views

urlpatterns = [
    path("", views.project_list, name="projects"),
    path("project/<uuid:pk>/", views.project_detail, name="project"),
    path("create-project/", views.create_project, name="create-project"),
    path("update-project/<uuid:pk>/", views.update_project, name="update-project"),
    path("delete-project/<uuid:pk>/", views.delete_project, name="delete-project"),
]
