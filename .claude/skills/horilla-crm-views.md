---
name: horilla-crm-views
description: >
  Horilla CRM class-based view patterns: HorillaListView, HorillaKanbanView,
  HorillaCardView, HorillaDetailView, HorillaGroupByView, and HorillaTimelineView.
  Invoke when user says "CBV", "list view", "kanban", "card view", "detail view", or "timeline".
---

# CRM CBV Patterns

## MCP Tools to Call First

1. `get_coding_conventions` — verify CBV patterns for this module
2. `search_codebase` with "HorillaListView {module}" — find existing CBV patterns
3. `get_model_schema` — field names for columns/export configuration
4. `get_view_permissions` — correct permission string

## Imports

```python
from django.contrib.auth.mixins import LoginRequiredMixin
from horilla.contrib.generics.views import (
    HorillaView,           # Base page view
    HorillaListView,       # List + filter + search + export
    HorillaDetailView,     # Detail page
    HorillaDetailTabView,  # Tabbed detail page
    HorillaSingleFormView, # Single-step form
    HorillaMultiFormView,  # Multi-step wizard form
    HorillaNavView,        # Navigation sidebar
    HorillaCardView,       # Card/deal-board layout
    HorillaChartView,      # ECharts chart page
    HorillaKanbanView,     # Kanban board (stages)
    HorillaGroupByView,    # Group-by view
    HorillaSplitView,      # Split pane (list + detail)
    HorillaTimelineView,   # Activity timeline
)
```

## List View

```python
class LeadListView(LoginRequiredMixin, HorillaListView):
    model = Lead
    filter_class = LeadFilter
    template_name = "leads/lead_list.html"

    # Columns: (header, field_path)
    columns = [
        ("Name", "get_full_name"),
        ("Status", "lead_status__name"),
        ("Source", "lead_source"),
        ("Score", "lead_score"),
    ]

    export_file_name = "leads_export"
    export_columns = [
        ("Name", "get_full_name"),
        ("Email", "email"),
        ("Status", "lead_status__name"),
    ]
```

## Kanban View (Pipeline Board)

Used for leads and opportunities with stage-based pipeline:

```python
class LeadKanbanView(LoginRequiredMixin, HorillaKanbanView):
    model = Lead
    filter_class = LeadFilter
    stage_model = LeadStatus          # Model representing columns
    stage_field = "lead_status"       # FK field on Lead → LeadStatus
    stage_title_field = "name"        # Display name on stage column

    # Fields hidden in kanban cards
    exclude_kanban_fields = ["additional_info", "is_convert", "message_id"]

    template_name = "leads/lead_kanban.html"
```

## Card View (Deal Board)

For grid/card layout without strict stage ordering:

```python
class LeadCardView(LoginRequiredMixin, HorillaCardView):
    model = Lead
    filter_class = LeadFilter
    card_title_field = "get_full_name"
    card_subtitle_field = "lead_status__name"
    template_name = "leads/lead_card.html"
```

## Detail View

```python
class LeadDetailView(LoginRequiredMixin, HorillaDetailView):
    model = Lead
    template_name = "leads/lead_detail.html"

    # Tab sections
    tabs = [
        ("Overview", "leads/tabs/overview.html"),
        ("Activities", "leads/tabs/activities.html"),
        ("Timeline", "leads/tabs/timeline.html"),
    ]
```

## Split View (List + Detail pane)

```python
class LeadSplitView(LoginRequiredMixin, HorillaSplitView):
    model = Lead
    filter_class = LeadFilter
    list_template = "leads/lead_split_list.html"
    detail_template = "leads/lead_split_detail.html"
```

## HTMX-Only Views

```python
from horilla.utils.decorators import htmx_required

class LeadFragmentView(LoginRequiredMixin, HorillaView):
    @htmx_required
    def get(self, request, pk):
        lead = get_object_or_404(Lead, pk=pk)
        return render(request, "leads/_fragment.html", {"lead": lead})
```

## URL Registration

CRM views use namespaced URLs via `app_name` in urls.py:

```python
# horilla_crm/{module}/urls.py
from horilla.urls import path

app_name = "leads"
urlpatterns = [
    path("list/", LeadListView.as_view(), name="lead_list"),
    path("kanban/", LeadKanbanView.as_view(), name="lead_kanban"),
    path("detail/<int:pk>/", LeadDetailView.as_view(), name="lead_detail"),
]
```

Reverse with namespace: `reverse("leads:lead_list")` — always use `app_name`.
