from django.urls import path

from .views import (
    GroupCreateView,
    GroupDetailView,
    GroupMemberListView,
)

urlpatterns = [
    path(
        "groups",
        GroupCreateView.as_view(),
        name="group-create",
    ),
    path(
        "groups/<int:group_id>",
        GroupDetailView.as_view(),
        name="group-detail",
    ),
    path(
        "groups/<int:group_id>/members",
        GroupMemberListView.as_view(),
        name="group-member-list",
    ),
]