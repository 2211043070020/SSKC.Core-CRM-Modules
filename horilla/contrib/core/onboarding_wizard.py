"""
SaaS Onboarding Wizard for Horilla CRM — Guides new admins through initial setup.

Steps:
1. Company creation (mandatory — name, email, country, currency, timezone)
2. Lead pipeline setup (skippable — auto-creates defaults if skipped)
3. Opportunity pipeline setup (skippable — auto-creates defaults if skipped)
4. Mail server configuration (skippable)
5. Completion screen with summary + quick links
"""
import zoneinfo

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from horilla.contrib.core.models import Company

TIMEZONE_CHOICES = sorted(zoneinfo.available_timezones())


DEFAULT_LEAD_STAGES = [
    {"name": "New Lead", "order": 1, "probability": 10, "is_final": False},
    {"name": "Contacted", "order": 2, "probability": 25, "is_final": False},
    {"name": "Qualified", "order": 3, "probability": 50, "is_final": False},
    {"name": "Converted", "order": 4, "probability": 100, "is_final": True},
]

DEFAULT_OPPORTUNITY_STAGES = [
    {"name": "Prospecting", "order": 1, "probability": 10, "stage_type": "open", "is_final": False},
    {"name": "Qualification", "order": 2, "probability": 25, "stage_type": "open", "is_final": False},
    {"name": "Proposal", "order": 3, "probability": 50, "stage_type": "open", "is_final": False},
    {"name": "Negotiation", "order": 4, "probability": 75, "stage_type": "open", "is_final": False},
    {"name": "Closed Won", "order": 5, "probability": 100, "stage_type": "won", "is_final": True},
    {"name": "Closed Lost", "order": 6, "probability": 0, "stage_type": "lost", "is_final": False},
]


def needs_crm_onboarding(user):
    """Check if the logged-in user needs the SaaS onboarding wizard."""
    if not user.is_authenticated:
        return False
    if not user.is_superuser:
        return False
    if Company.objects.exists():
        return False
    return True


# ── Step 1: Company ──────────────────────────────────────────────────────────

@login_required
def wizard_company(request):
    """Step 1: Create company (mandatory)."""
    if not request.user.is_superuser:
        return redirect("horilla_core:home_view")

    if Company.objects.exists():
        return redirect("horilla_core:crm-onboarding-lead-pipeline")

    from horilla_core.forms import CompanyFormClass

    form = CompanyFormClass()
    if "icon" in form.fields:
        form.fields["icon"].required = False

    if request.method == "POST":
        form = CompanyFormClass(request.POST, request.FILES)
        if "icon" in form.fields:
            form.fields["icon"].required = False
        if form.is_valid():
            company = form.save()
            # time_zone isn't in CompanyFormClass — handle it manually.
            tz = request.POST.get("time_zone", "UTC")
            if tz and tz in zoneinfo.available_timezones():
                company.time_zone = tz
                company.save(update_fields=["time_zone"])
            request.session["crm_onboarding"] = {
                "company_id": company.id,
                "company_name": company.name,
                "lead_stages_created": 0,
                "opportunity_stages_created": 0,
                "mail_configured": False,
            }
            return redirect("horilla_core:crm-onboarding-lead-pipeline")

    return render(request, "onboarding_wizard/crm_step_company.html", {
        "form": form,
        "step": 1,
        "total_steps": 4,
        "timezone_choices": TIMEZONE_CHOICES,
    })


# ── Step 2: Lead Pipeline ────────────────────────────────────────────────────

@login_required
def wizard_lead_pipeline(request):
    """Step 2: Set up lead stages (skippable — auto-creates defaults)."""
    if not request.user.is_superuser:
        return redirect("horilla_core:home_view")
    if not Company.objects.exists():
        return redirect("horilla_core:crm-onboarding-company")

    from horilla_crm.leads.models import LeadStatus

    company = Company.objects.first()
    stages = LeadStatus.objects.filter(company=company).order_by("order")

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "add":
            name = request.POST.get("name", "").strip()
            probability = request.POST.get("probability", "50")
            if name:
                max_order = stages.count() + 1
                try:
                    prob_val = int(probability)
                except (ValueError, TypeError):
                    prob_val = 50
                LeadStatus.objects.create(
                    name=name,
                    order=max_order,
                    probability=prob_val,
                    is_final=False,
                    company=company,
                )
            return redirect("horilla_core:crm-onboarding-lead-pipeline")

        if action == "delete":
            stage_id = request.POST.get("stage_id")
            if stage_id:
                LeadStatus.objects.filter(id=stage_id, company=company).delete()
            return redirect("horilla_core:crm-onboarding-lead-pipeline")

        if action == "skip":
            # Auto-create default stages if none exist
            if not stages.exists():
                for s in DEFAULT_LEAD_STAGES:
                    LeadStatus.objects.create(company=company, **s)
            _update_session(request, lead_stages_created=LeadStatus.objects.filter(company=company).count())
            return redirect("horilla_core:crm-onboarding-opportunity-pipeline")

        if action == "next":
            if not stages.exists():
                for s in DEFAULT_LEAD_STAGES:
                    LeadStatus.objects.create(company=company, **s)
            _update_session(request, lead_stages_created=LeadStatus.objects.filter(company=company).count())
            return redirect("horilla_core:crm-onboarding-opportunity-pipeline")

    return render(request, "onboarding_wizard/crm_step_lead_pipeline.html", {
        "stages": stages,
        "step": 2,
        "total_steps": 4,
    })


# ── Step 3: Opportunity Pipeline ─────────────────────────────────────────────

@login_required
def wizard_opportunity_pipeline(request):
    """Step 3: Set up opportunity/deal stages (skippable — auto-creates defaults)."""
    if not request.user.is_superuser:
        return redirect("horilla_core:home_view")
    if not Company.objects.exists():
        return redirect("horilla_core:crm-onboarding-company")

    from horilla_crm.opportunities.models import OpportunityStage

    company = Company.objects.first()
    stages = OpportunityStage.objects.filter(company=company).order_by("order")

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "add":
            name = request.POST.get("name", "").strip()
            probability = request.POST.get("probability", "50")
            stage_type = request.POST.get("stage_type", "open")
            if name:
                max_order = stages.count() + 1
                try:
                    prob_val = int(probability)
                except (ValueError, TypeError):
                    prob_val = 50
                if stage_type not in ("open", "won", "lost"):
                    stage_type = "open"
                OpportunityStage.objects.create(
                    name=name,
                    order=max_order,
                    probability=prob_val,
                    stage_type=stage_type,
                    is_final=(stage_type == "won"),
                    company=company,
                )
            return redirect("horilla_core:crm-onboarding-opportunity-pipeline")

        if action == "delete":
            stage_id = request.POST.get("stage_id")
            if stage_id:
                OpportunityStage.objects.filter(id=stage_id, company=company).delete()
            return redirect("horilla_core:crm-onboarding-opportunity-pipeline")

        if action in ("skip", "next"):
            if not stages.exists():
                for s in DEFAULT_OPPORTUNITY_STAGES:
                    OpportunityStage.objects.create(company=company, **s)
            _update_session(request, opportunity_stages_created=OpportunityStage.objects.filter(company=company).count())
            return redirect("horilla_core:crm-onboarding-mail")

    return render(request, "onboarding_wizard/crm_step_opportunity_pipeline.html", {
        "stages": stages,
        "step": 3,
        "total_steps": 4,
    })


# ── Step 4: Mail Server ──────────────────────────────────────────────────────

@login_required
def wizard_mail(request):
    """Step 4: Configure mail server (skippable but recommended)."""
    if not request.user.is_superuser:
        return redirect("horilla_core:home_view")
    if not Company.objects.exists():
        return redirect("horilla_core:crm-onboarding-company")

    from horilla_mail.models import HorillaMailConfiguration

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "skip":
            _update_session(request, mail_configured=False)
            return redirect("horilla_core:crm-onboarding-complete")

        host = request.POST.get("host", "").strip()
        port = request.POST.get("port", "587")
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()
        from_email = request.POST.get("from_email", "").strip()
        display_name = request.POST.get("display_name", "").strip()
        use_tls = "use_tls" in request.POST
        use_ssl = "use_ssl" in request.POST

        errors = []
        if not host:
            errors.append("SMTP host is required.")
        if not username:
            errors.append("SMTP username is required.")
        if not from_email:
            errors.append("From email is required.")

        if not errors:
            try:
                port_int = int(port)
            except (ValueError, TypeError):
                port_int = 587

            company = Company.objects.first()
            HorillaMailConfiguration.objects.update_or_create(
                company=company,
                defaults={
                    "type": "mail",
                    "host": host,
                    "port": port_int,
                    "username": username,
                    "password": password,
                    "from_email": from_email,
                    "display_name": display_name or "Horilla CRM",
                    "use_tls": use_tls,
                    "use_ssl": use_ssl,
                    "mail_channel": "outgoing",
                },
            )
            _update_session(request, mail_configured=True)
            return redirect("horilla_core:crm-onboarding-complete")

        return render(request, "onboarding_wizard/crm_step_mail.html", {
            "step": 4, "total_steps": 4, "errors": errors,
            "form_data": request.POST,
        })

    return render(request, "onboarding_wizard/crm_step_mail.html", {
        "step": 4,
        "total_steps": 4,
    })


# ── Step 5: Complete ─────────────────────────────────────────────────────────

@login_required
def wizard_complete(request):
    """Completion screen with summary."""
    if not request.user.is_superuser:
        return redirect("horilla_core:home_view")

    from horilla_crm.leads.models import LeadStatus
    from horilla_crm.opportunities.models import OpportunityStage
    from horilla_mail.models import HorillaMailConfiguration

    company = Company.objects.first()
    summary = request.session.get("crm_onboarding", {})

    summary.update({
        "company_name": company.name if company else "—",
        "lead_stages_count": LeadStatus.objects.filter(company=company).count() if company else 0,
        "opportunity_stages_count": OpportunityStage.objects.filter(company=company).count() if company else 0,
        "mail_configured": HorillaMailConfiguration.objects.filter(company=company).exists() if company else False,
    })

    # Clear session wizard data
    if "crm_onboarding" in request.session:
        del request.session["crm_onboarding"]

    return render(request, "onboarding_wizard/crm_step_complete.html", {
        "summary": summary,
    })


# ── Helpers ──────────────────────────────────────────────────────────────────

def _update_session(request, **kwargs):
    data = request.session.get("crm_onboarding", {})
    data.update(kwargs)
    request.session["crm_onboarding"] = data
