from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.cache import never_cache

from apps.core.models import SiteSettings

from .members_forms import MemberSignupForm
from .models import MembershipApplication


class MemberLoginView(LoginView):
    """Login page for approved members (separate from the staff admin login)."""
    template_name = "members/login.html"
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # Django's LoginView puts its own "site" in the context; put the ZCBS site settings back
        # so the header and footer keep the ZCBS name and logo.
        ctx["site"] = SiteSettings.load()
        return ctx

    def get_success_url(self):
        return self.get_redirect_url() or reverse("members:list")


@never_cache
def member_signup(request):
    """Self sign-up. The new account is inactive until the ZCBS team ticks 'Active' in the admin."""
    if request.user.is_authenticated:
        return redirect("members:list")
    form = MemberSignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Thank you! Your account was created. You can log in as soon as the ZCBS team approves it.")
        return redirect("members:login")
    return render(request, "members/signup.html", {"form": form, "site": SiteSettings.load()})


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
