from django.contrib import admin

from .models import Category, Project, ProjectLike


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon", "accent")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "owner", "status", "featured", "views", "created_at")
    list_filter = ("status", "featured", "category", "difficulty")
    search_fields = ("title", "summary", "description", "tags", "owner__username")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("views", "published_at", "created_at", "updated_at")
    filter_horizontal = ()
    date_hierarchy = "created_at"


@admin.register(ProjectLike)
class ProjectLikeAdmin(admin.ModelAdmin):
    list_display = ("user", "project", "created_at")
    search_fields = ("user__username", "project__title")
