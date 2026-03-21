---
name: horilla-crm-signals
description: >
  Horilla CRM signal patterns for cross-module side effects. Covers signal
  registration, custom CRM signals, automation integration, and Celery tasks.
  Invoke when user says "signal", "post_save", "trigger", "automation".
---

# Horilla CRM Signal Patterns

## Signal Registration

Signals are auto-imported via `AppLauncher`'s `auto_import_modules = ["signals"]`. Just create `signals.py` in your app — no manual `ready()` import needed.

```python
# horilla_crm/module_name/signals.py
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from horilla_crm.module_name.models import MyModel


@receiver(post_save, sender=MyModel)
def my_model_post_save(sender, instance, created, **kwargs):
    if created:
        # New record logic
        pass
```

## Custom CRM Signals

CRM defines custom signals beyond Django's built-ins:

| Signal | Fired When | Use Case |
|--------|-----------|----------|
| `company_currency_changed` | Company changes default currency | Auto-convert MoneyFields via CURRENCY_FIELDS |
| `company_created` | New company created | Initialize default data |
| `lead_stage_created` | New LeadStatus created | Set up pipeline defaults |
| `opp_stage_created` | New OpportunityStage created | Set up pipeline defaults |

## Lead Scoring Signals

3 signal handlers auto-recalculate lead scores when scoring rules change:

```python
@receiver(post_save, sender=ScoringRule)
def recalculate_scores_on_rule_change(sender, instance, **kwargs):
    # Re-scores all leads matching this rule
    ...

@receiver(post_save, sender=ScoringCriterion)
def recalculate_on_criterion_change(sender, instance, **kwargs): ...

@receiver(post_save, sender=ScoringCondition)
def recalculate_on_condition_change(sender, instance, **kwargs): ...
```

## Campaign Metric Signals

4 signal handlers auto-update campaign stats:

```python
@receiver(post_save, sender=CampaignMember)
def update_campaign_members_count(sender, instance, **kwargs): ...

@receiver(post_save, sender=Opportunity)
def update_campaign_revenue(sender, instance, **kwargs): ...
```

## Notification Signals (Channels)

CRM uses Django Channels for real-time notifications:

```python
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

@receiver(post_save, sender=Lead)
def notify_lead_assigned(sender, instance, created, **kwargs):
    if instance.lead_owner:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"user_{instance.lead_owner.id}",
            {
                "type": "notification",
                "message": f"New lead assigned: {instance.title}",
            }
        )
```

## Horilla Automations Integration

CRM's automation system triggers on model changes via ContentType:

- `HorillaAutomation` — trigger on create/update/delete of any model
- `AutomationCondition` — field + operator + value with AND/OR logic
- Delivery: email (HorillaMailManager), notification (Channels), or both
- Scheduled automations: Celery beat schedule for time-based triggers
- `USE_ASYNC_AUTOMATIONS` setting for async execution

New models are automatically available in the automation system — no extra code needed.

## Celery Tasks

For heavy signal handlers, offload to Celery:

```python
from celery import shared_task

@shared_task
def recalculate_lead_scores(lead_ids):
    """Async score recalculation."""
    from horilla_crm.leads.models import Lead
    for lead in Lead.all_objects.filter(id__in=lead_ids):
        lead.calculate_score()
        lead.save(update_fields=["score"])

@receiver(post_save, sender=ScoringRule)
def trigger_recalculation(sender, instance, **kwargs):
    lead_ids = list(Lead.objects.values_list("id", flat=True))
    recalculate_lead_scores.delay(lead_ids)
```

## Best Practices

1. **Keep signals lightweight** — offload heavy work to Celery tasks
2. **Never call `save()` inside `post_save`** without a guard — use `update()` instead
3. **Import models inside handlers** to avoid circular imports between apps
4. **Use `update_fields`** when saving in signals to avoid re-triggering
5. **Use `contextlib.suppress(Exception)`** for non-critical signals (notifications)
