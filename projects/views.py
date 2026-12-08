from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext
from django.views.decorators.http import require_POST

from achievements.services import evaluate_achievements, register_streak_activity
from .forms import CommentForm, ProjectForm
from .models import Category, Project, ProjectComment, ProjectLike

COMMENT_RATE_LIMIT = 6


def project_list(request):
    queryset = (
        Project.objects.filter(status=Project.Status.PUBLISHED)
        .select_related("owner__profile", "category")
        .annotate(like_count=Count("likes", distinct=True))
    )
    query = request.GET.get("q", "").strip()[:100]
    category_slug = request.GET.get("category", "").strip()[:60]
    sort = request.GET.get("sort", "newest")

    if query:
        queryset = queryset.filter(
            Q(title__icontains=query)
            | Q(summary__icontains=query)
            | Q(tags__icontains=query)
            | Q(category__name__icontains=query)
        )
    if category_slug:
        queryset = queryset.filter(category__slug=category_slug)

    sort_options = {
        "popular": ["-views", "-created_at"],
        "liked": ["-like_count", "-created_at"],
        "title": ["title"],
        "newest": ["-created_at"],
    }
    queryset = queryset.order_by(*sort_options.get(sort, sort_options["newest"]))

    categories = Category.objects.annotate(
        total=Count("projects", filter=Q(projects__status=Project.Status.PUBLISHED))
    )
    paginator = Paginator(queryset, 9)
    page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "projects/list.html",
        {
            "page": page,
            "projects": page.object_list,
            "categories": categories,
            "query": query,
            "category_slug": category_slug,
            "sort": sort,
            "total_count": paginator.count,
        },
    )


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.select_related("owner__profile", "category"),
        slug=slug,
    )
    is_owner = request.user.is_authenticated and (
        request.user == project.owner or request.user.is_staff
    )
    if project.status != Project.Status.PUBLISHED and not is_owner:
        raise Http404("No project matches the given query.")

    view_key = f"nova_viewed_project_{project.pk}"
    if not request.session.get(view_key):
        project.register_view()
        request.session[view_key] = True

    liked = False
    if request.user.is_authenticated:
        liked = ProjectLike.objects.filter(project=project, user=request.user).exists()
    related = (
        Project.objects.filter(status=Project.Status.PUBLISHED, category=project.category)
        .exclude(pk=project.pk)
        .select_related("owner", "category")[:3]
    )
    comments = (
        project.comments.select_related("author")
        .order_by("-created_at")
        .select_related("author__profile")
    )
    return render(
        request,
        "projects/detail.html",
        {
            "project": project,
            "liked": liked,
            "like_count": project.likes.count(),
            "related": related,
            "comments": comments,
            "comment_form": CommentForm(),
        },
    )


@login_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            if not request.user.is_staff:
                project.featured = False
            was_published = False
            project.save()
            project.log_creation()
            if project.status == Project.Status.PUBLISHED and not was_published:
                profile = request.user.profile
                register_streak_activity(request.user)
                profile.refresh_from_db(fields=["streak", "longest_streak", "last_active_date"])
                profile.add_xp(60)
                evaluate_achievements(request.user)
            if project.status == Project.Status.DRAFT:
                messages.success(request, gettext("Draft saved. Only you can see it until you publish."))
            else:
                messages.success(request, gettext("Project published to the NOVA catalog."))
            return redirect(project.get_absolute_url())
    else:
        form = ProjectForm(initial={"status": Project.Status.PUBLISHED}, user=request.user)
    return render(request, "projects/form.html", {"form": form, "editing": False})


@login_required
def project_edit(request, slug):
    project = get_object_or_404(Project, slug=slug)
    if not (request.user == project.owner or request.user.is_staff):
        messages.error(request, gettext("You don't have permission to edit this project."))
        return redirect(project.get_absolute_url())
    was_published = project.status == Project.Status.PUBLISHED
    if request.method == "POST":
        form = ProjectForm(
            request.POST, request.FILES, instance=project, user=request.user
        )
        if form.is_valid():
            project = form.save(commit=False)
            if not request.user.is_staff:
                project.featured = False
            project.save()
            if project.status == Project.Status.PUBLISHED and not was_published:
                profile = request.user.profile
                register_streak_activity(request.user)
                profile.refresh_from_db(fields=["streak", "longest_streak", "last_active_date"])
                profile.add_xp(60)
                evaluate_achievements(request.user)
            if project.status == Project.Status.DRAFT:
                messages.success(request, gettext("Draft updated."))
            else:
                messages.success(request, gettext("Project updated."))
            return redirect(project.get_absolute_url())
    else:
        form = ProjectForm(instance=project, user=request.user)
    return render(
        request, "projects/form.html", {"form": form, "editing": True, "project": project}
    )


@login_required
@require_POST
def project_delete(request, slug):
    project = get_object_or_404(Project, slug=slug)
    if not (request.user == project.owner or request.user.is_staff):
        messages.error(request, gettext("You don't have permission to delete this project."))
        return redirect(project.get_absolute_url())
    title = project.title
    project.delete()
    messages.success(
        request, gettext("“%(title)s” was deleted.") % {"title": title[:60]}
    )
    return redirect("projects:list")


@login_required
@require_POST
def project_like(request, slug):
    project = get_object_or_404(Project, slug=slug, status=Project.Status.PUBLISHED)
    try:
        with transaction.atomic():
            like, created = ProjectLike.objects.get_or_create(
                project=project, user=request.user
            )
            if not created:
                like.delete()
    except IntegrityError:
        # A concurrent double-like loses the race; report the current state.
        created = ProjectLike.objects.filter(project=project, user=request.user).exists()
    return JsonResponse(
        {"liked": created, "count": project.likes.count(), "project": project.slug}
    )


@login_required
@require_POST
def comment_create(request, slug):
    project = get_object_or_404(Project, slug=slug, status=Project.Status.PUBLISHED)
    cache_key = f"nova_comment_limit_{request.user.pk}_{project.pk}"
    if not cache.add(cache_key, 0, 60):
        try:
            if cache.incr(cache_key) > COMMENT_RATE_LIMIT:
                messages.error(request, gettext("Too many comments. Try again shortly."))
                return redirect(f"{project.get_absolute_url()}#comments")
        except ValueError:
            cache.set(cache_key, 1, 60)

    form = CommentForm(request.POST)
    if form.is_valid():
        ProjectComment.objects.create(
            project=project,
            author=request.user,
            body=form.cleaned_data["body"],
        )
        messages.success(request, gettext("Your comment was added."))
    else:
        messages.error(
            request,
            form.errors["body"][0] if "body" in form.errors else gettext("Invalid comment."),
        )
    return redirect(f"{project.get_absolute_url()}#comments")
