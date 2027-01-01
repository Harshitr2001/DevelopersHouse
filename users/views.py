from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from developersHouse.pagination import paginate

from .forms import LoginForm, MessageForm, ProfileForm, RegisterForm, SkillForm
from .models import Profile

PROFILES_PER_PAGE = 6


class UserLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


def register(request):
    if request.user.is_authenticated:
        return redirect("account")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account was created. Tell people about yourself.")
        return redirect("edit-account")
    return render(request, "users/register.html", {"form": form})


def profile_list(request):
    query = request.GET.get("search_query", "").strip()
    profiles = Profile.objects.search(query).prefetch_related("skill_set")
    context = {"page": paginate(request, profiles, PROFILES_PER_PAGE), "search_query": query}
    return render(request, "users/profile_list.html", context)


def profile_detail(request, pk):
    profile = get_object_or_404(Profile, id=pk)
    without_description = Q(description="") | Q(description=None)
    context = {
        "profile": profile,
        "top_skills": profile.skill_set.exclude(without_description),
        "other_skills": profile.skill_set.filter(without_description),
        "projects": profile.project_set.for_listing(),
    }
    return render(request, "users/profile_detail.html", context)


@login_required
def account(request):
    profile = request.user.profile
    context = {
        "profile": profile,
        "skills": profile.skill_set.all(),
        "projects": profile.project_set.all(),
    }
    return render(request, "users/account.html", context)


@login_required
@transaction.atomic
def edit_account(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user.profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("account")
    return render(request, "users/profile_form.html", {"form": form})


@login_required
def create_skill(request):
    form = SkillForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        skill = form.save(commit=False)
        skill.owner = request.user.profile
        skill.save()
        messages.success(request, "Skill added.")
        return redirect("account")
    return render(request, "users/skill_form.html", {"form": form, "heading": "Add skill"})


@login_required
def update_skill(request, pk):
    skill = get_object_or_404(request.user.profile.skill_set, id=pk)
    form = SkillForm(request.POST or None, instance=skill)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Skill updated.")
        return redirect("account")
    return render(request, "users/skill_form.html", {"form": form, "heading": "Edit skill"})


@login_required
def delete_skill(request, pk):
    skill = get_object_or_404(request.user.profile.skill_set, id=pk)
    if request.method == "POST":
        skill.delete()
        messages.success(request, "Skill deleted.")
        return redirect("account")
    return render(request, "confirm_delete.html", {"object": skill, "kind": "skill"})


@login_required
def inbox(request):
    received = request.user.profile.messages.all()
    context = {
        "received": received,
        "unread_count": received.filter(is_read=False).count(),
    }
    return render(request, "users/inbox.html", context)


@login_required
def message_detail(request, pk):
    message = get_object_or_404(request.user.profile.messages.select_related("sender"), id=pk)
    if not message.is_read:
        message.is_read = True
        message.save(update_fields=["is_read"])
    return render(request, "users/message_detail.html", {"message": message})


def create_message(request, pk):
    recipient = get_object_or_404(Profile, id=pk)
    sender = request.user.profile if request.user.is_authenticated else None
    if sender == recipient:
        messages.error(request, "You cannot send a message to yourself.")
        return redirect("account")

    form = MessageForm(request.POST or None, sender=sender)
    if request.method == "POST" and form.is_valid():
        form.send_to(recipient)
        messages.success(request, "Your message was sent.")
        return redirect("user-profile", pk=recipient.id)
    return render(request, "users/message_form.html", {"form": form, "recipient": recipient})
