---
name: horilla-crm-pipeline
description: >
  Horilla CRM pipeline and stage management patterns for leads and opportunities.
  Covers LeadStatus/OpportunityStage models, stage ordering, final stages,
  probability, lead scoring, and ECharts visualization. Invoke when user says
  "pipeline", "stage", "kanban stages", "lead scoring", "probability", or
  "opportunity funnel".
---

# CRM Pipeline & Stage Patterns

## MCP Tools to Call First

1. `get_pipeline_flow` — live pipeline stage structure for leads or opportunities
2. `get_model_schema` for `LeadStatus` or `OpportunityStage` — verify fields before modifying
3. `get_signal_flow` for the module — scoring signals are tightly coupled to stages

## Stage Models

### LeadStatus

```python
# horilla_crm/leads/models.py
class LeadStatus(HorillaCoreModel):
    name = models.CharField(max_length=200)
    order = models.IntegerField(default=0)         # Determines column order in kanban
    probability = models.IntegerField(default=0)   # 0-100 % close probability
    is_final = models.BooleanField(default=False)  # Terminal stage (won/lost)
    color = ColorField(default="#000000")
    company = models.ForeignKey("core.Company", ...)

    objects = CompanyFilteredManager()
    all_objects = Manager()

    class Meta:
        ordering = ["order"]                       # Always ordered by 'order' field
```

**Stage ordering** — when reordering stages, update `order` field on all stages atomically:
```python
# Never reorder by deleting and recreating — use bulk_update
LeadStatus.objects.bulk_update(stage_list, ["order"])
```

### OpportunityStage

Same pattern as `LeadStatus` but for opportunities. Uses `probability` for pipeline forecasting.

## Lead Scoring System

Three-tier signal chain:
1. `ScoringRule` has `ScoringCriterion` objects
2. Each criterion has `ScoringCondition` objects
3. When rule/criterion/condition changes → `lead_score` is recalculated on affected leads

```python
# Signals auto-recalculate score — never set lead.lead_score manually
# Just save the ScoringRule/Criterion/Condition and signals handle the rest
```

Scoring signals (all in `horilla_crm/leads/signals.py`):
- `handle_criterion_change` — post_save on ScoringCriterion
- `handle_rule_change` — post_save on ScoringRule
- Condition-level handler — post_save on ScoringCondition

## Custom CRM Signals (Stage-Related)

```python
# horilla_crm/leads/signals.py uses:
from horilla.contrib.core.signals import lead_stage_created, opp_stage_created

# lead_stage_created fires when LeadStatus is first created per company
# opp_stage_created fires when OpportunityStage is first created per company
# These initialize default pipeline stages — send them in post_save if your code
# creates stages programmatically for the first time
```

## Pipeline View (ECharts Funnel)

```python
# In views, pass stage data to template for ECharts funnel chart
class LeadPipelineView(LoginRequiredMixin, HorillaChartView):
    template_name = "leads/lead_pipeline.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        stages = LeadStatus.objects.all().order_by("order")
        ctx["chart_data"] = [
            {
                "name": stage.name,
                "value": Lead.objects.filter(lead_status=stage).count(),
            }
            for stage in stages
        ]
        return ctx
```

ECharts funnel config (in template):
```javascript
const chart = echarts.init(document.getElementById('pipeline-chart'));
chart.setOption({
    series: [{
        type: 'funnel',
        data: {{ chart_data|safe }},
        label: { formatter: '{b}: {c}' }
    }]
});
```

## Currency Cascade

When a company changes its currency, `company_currency_changed` signal fires and updates
`CURRENCY_FIELDS` on Lead, Opportunity, Campaign, and Forecast via `bulk_update`.

If your new model has a `MoneyField`, add it to `CURRENCY_FIELDS`:
```python
class MyModel(HorillaCoreModel):
    CURRENCY_FIELDS = ["deal_value"]
    deal_value = MoneyField(max_digits=14, decimal_places=2, default_currency="USD")
```

The signal handler in `horilla/contrib/core/signals.py` auto-converts the value when the company
currency changes — no extra code needed beyond `CURRENCY_FIELDS`.

## Lead → Opportunity Conversion

```python
# Lead conversion is handled by LeadConvertView
# Key: after conversion, lead.is_convert = True
# Opportunity is created with data from the lead
# Never delete the lead after conversion
lead.is_convert = True
lead.save()
```
