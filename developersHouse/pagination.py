from django.core.paginator import Paginator


def paginate(request, queryset, per_page):
    """Return the requested page. Bad page numbers fall back to the first or last page."""
    paginator = Paginator(queryset, per_page)
    page = paginator.get_page(request.GET.get("page"))
    page.visible_pages = list(paginator.get_elided_page_range(page.number, on_each_side=1))
    return page
