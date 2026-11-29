from django.contrib.auth.views import LogoutView
from django.urls import path, reverse_lazy

from . import members_views as v

app_name = "members"
urlpatterns = [
    path("", v.member_list, name="list"),
    path("login/", v.MemberLoginView.as_view(), name="login"),
    path("signup/", v.member_signup, name="signup"),
    path("logout/", LogoutView.as_view(next_page=reverse_lazy("members:login")), name="logout"),
]
