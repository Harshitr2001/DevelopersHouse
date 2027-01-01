from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from developersHouse.pagination import paginate

from .forms import ProjectForm, ReviewForm
from .models import Project

PROJECTS_PER_PAGE = 6


def project_list(request):
    query = request.GET.get("search_query", "").strip()
    projects = Project.objects.for_listing().search(query)
    context = {"page": paginate(request, projects, PROJECTS_PER_PAGE), "search_query": query}
    return render(request, "projects/project_list.html", context)


def project_detail(request, pk):
    project = get_object_or_404(Project.objects.for_listing(), id=pk)
    form = ReviewForm(request.POST or None)
    blocked_reason = None

    if request.user.is_authenticated:
        blocked_reason = project.review_blocked_reason(request.user.profile)

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect_to_login(request.path)
        if blocked_reason:
            messages.error(request, blocked_reason)
            return redirect("project", pk=project.id)
        if form.is_valid():
            review = form.save(commit=False)
            review.project = project
            review.owner = request.user.profile
            review.save()
            messages.success(request, "Your review was submitted.")
            return redirect("project", pk=project.id)

    context = {
        "project": project,
        "comments": project.review_set.exclude(body=None)
        .exclude(body="")
        .select_related("owner")
        .order_by("-created"),
        "form": form,
        "blocked_reason": blocked_reason,
    }
    return render(request, "projects/project_detail.html", context)


@login_required
@transaction.atomic
def create_project(request):
    form = ProjectForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save_for(request.user.profile)
        messages.success(request, "Project added.")
        return redirect("account")
    return render(request, "projects/project_form.html", {"form": form, "heading": "Add project"})


@login_required
@transaction.atomic
def update_project(request, pk):
    project = get_object_or_404(request.user.profile.project_set, id=pk)
    form = ProjectForm(request.POST or None, request.FILES or None, instance=project)
    if request.method == "POST" and form.is_valid():
        form.save_for(request.user.profile)
        messages.success(request, "Project updated.")
        return redirect("account")
    return render(request, "projects/project_form.html", {"form": form, "heading": "Edit project"})


@login_required
def delete_project(request, pk):
    project = get_object_or_404(request.user.profile.project_set, id=pk)
    if request.method == "POST":
        project.delete()
        messages.success(request, "Project deleted.")
        return redirect("account")
    return render(request, "confirm_delete.html", {"object": project, "kind": "project"})
