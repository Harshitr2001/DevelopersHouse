from django.contrib import admin

from .models import Project, Review, Tag


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["title", "owner", "vote_total", "vote_ratio", "created"]
    search_fields = ["title", "owner__name"]
    readonly_fields = ["vote_total", "vote_ratio"]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["project", "owner", "value", "created"]
    list_filter = ["value"]


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ["name"]
