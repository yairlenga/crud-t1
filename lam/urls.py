from django.urls import path

from . import views


urlpatterns = [
    path("", views.entity_page, name="home"),
    path("create/<str:entity>/", views.create_record, name="create_record"),
    path("update/<str:entity>/<path:pk>/", views.update_record, name="update_record"),
    path("workflow/<str:entity>/<path:pk>/", views.workflow_record, name="workflow_record"),
]
