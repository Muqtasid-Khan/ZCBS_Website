from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render
from django.urls import reverse, reverse_lazy
from django.views.decorators.cache import never_cache

from .models import MembershipApplication


class MemberLoginView(LoginView):
    """Login page for approved members (separate from the staff admin login)."""
    template_name = "members/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or reverse("members:list")


@never_cache
@login_required(login_url=reverse_lazy("members:login"))
def member_list(request):
    """Only approved members; only name, program and semester are ever shown."""
    members = (MembershipApplication.objects
               .filter(status=MembershipApplication.APPROVED)
               .order_by("full_name")
               .only("full_name", "program", "semester"))
    resp = render(request, "members/list.html", {"members": members})
    resp["X-Robots-Tag"] = "noindex, nofollow"
    return resp
