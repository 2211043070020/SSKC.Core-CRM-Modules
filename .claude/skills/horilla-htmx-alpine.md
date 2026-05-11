---
name: horilla-crm-htmx-alpine
description: >
  Horilla CRM frontend patterns using HTMX, Tailwind, Flowbite, ECharts,
  Select2, and Summernote. Invoke when user says "HTMX", "frontend",
  "dynamic", "interactive", "chart", "dropdown".
---

# Horilla CRM Frontend Patterns

CRM uses HTMX for all dynamic content — NO React, Vue, or raw AJAX.

## HTMX Content Loading

```html
<!-- Load list into container -->
<div hx-get="{% url 'module_name:my_model_list' %}"
     hx-target="#list-container"
     hx-trigger="load"
     hx-swap="innerHTML">
</div>
```

## CBV + HTMX Pattern

CRM views use `@method_decorator(htmx_required)` to ensure fragment-only responses:

```python
@method_decorator(htmx_required, name="dispatch")
class MyModelListView(LoginRequiredMixin, HorillaListView):
    model = MyModel
    filter_class = MyModelFilter
```

## Select2 with AJAX Pagination

CRM uses server-side paginated dropdowns:

```html
<!-- Select2 auto-configured by HorillaFormMixin -->
<!-- AJAX endpoint: /generics/{app}/{model}/select2/?q=search&page=1 -->
```

In forms, Select2 is auto-configured via `HorillaFormMixin`. No manual JS needed.

## ECharts (not ApexCharts)

CRM uses ECharts for all charts:

```javascript
const chart = echarts.init(document.getElementById('chart-container'));
chart.setOption({
    title: { text: 'Pipeline' },
    xAxis: { type: 'category', data: ['Stage 1', 'Stage 2', 'Stage 3'] },
    yAxis: { type: 'value' },
    series: [{ data: [120, 200, 150], type: 'bar' }]
});
```

14 chart types available in CRM.

## Summernote Rich Text

```html
<!-- Auto-configured via django-summernote -->
{{ form.description }}  <!-- Renders as Summernote if TextField -->
```

## Full Calendar

For scheduling widgets:

```javascript
const calendar = new FullCalendar.Calendar(el, {
    initialView: 'dayGridMonth',
    events: '/api/calendar/events/',
});
calendar.render();
```

## Tailwind + Flowbite Components

CRM uses Tailwind CSS with Flowbite component kit:

```html
<!-- Flowbite modal -->
<div data-modal-target="modal" data-modal-toggle="modal">
    <button>Open Modal</button>
</div>

<!-- Flowbite tooltip -->
<button data-tooltip-target="tooltip">Hover me</button>
<div id="tooltip" role="tooltip" class="...">Tooltip text</div>
```

## Empty State

```html
{% if not records %}
<div class="flex flex-col items-center justify-center py-12">
    <img src="{% static 'assets/images/no_records.svg' %}" class="w-48 mb-4">
    <p class="text-gray-500">{% trans "No records found" %}</p>
</div>
{% endif %}
```

## Dark Mode

CRM supports dark mode via `.dark` class on `<html>`:

```html
<div class="bg-white dark:bg-gray-800 text-gray-900 dark:text-white">
    <!-- Content adapts to theme -->
</div>
```

Theme managed by `horilla.contrib.theme` app with dynamic Tailwind config injection.
