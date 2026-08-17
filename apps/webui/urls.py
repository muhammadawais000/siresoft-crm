from django.urls import path

from apps.webui.views import (
    accounts,
    activities,
    audit,
    automation,
    billing,
    contacts,
    dashboard,
    data_tools,
    deals,
    documents,
    inbox,
    integrations,
    leads,
    marketing,
    notifications,
    reports,
    support,
)

app_name = "webui"

urlpatterns = [
    path("", dashboard.DashboardView.as_view(), name="dashboard"),

    # Leads
    path("leads/", leads.LeadListView.as_view(), name="lead_list"),
    path("leads/new/", leads.LeadCreateView.as_view(), name="lead_create"),
    path("leads/<int:pk>/", leads.LeadDetailView.as_view(), name="lead_detail"),
    path("leads/<int:pk>/edit/", leads.LeadUpdateView.as_view(), name="lead_update"),
    path("leads/<int:pk>/convert/", leads.LeadConvertView.as_view(), name="lead_convert"),
    path("leads/<int:pk>/assign/", leads.LeadAssignView.as_view(), name="lead_assign"),

    # Accounts
    path("accounts/", accounts.AccountListView.as_view(), name="account_list"),
    path("accounts/new/", accounts.AccountCreateView.as_view(), name="account_create"),
    path("accounts/<int:pk>/", accounts.AccountDetailView.as_view(), name="account_detail"),
    path("accounts/<int:pk>/edit/", accounts.AccountUpdateView.as_view(), name="account_update"),

    # Contacts
    path("contacts/", contacts.ContactListView.as_view(), name="contact_list"),
    path("contacts/new/", contacts.ContactCreateView.as_view(), name="contact_create"),
    path("contacts/<int:pk>/", contacts.ContactDetailView.as_view(), name="contact_detail"),
    path("contacts/<int:pk>/edit/", contacts.ContactUpdateView.as_view(), name="contact_update"),
    path("contacts/<int:pk>/set-primary/", contacts.ContactSetPrimaryView.as_view(), name="contact_set_primary"),

    # Deals
    path("deals/", deals.DealBoardView.as_view(), name="deal_board"),
    path("deals/new/", deals.DealCreateView.as_view(), name="deal_create"),
    path("deals/<int:pk>/", deals.DealDetailView.as_view(), name="deal_detail"),
    path("deals/<int:pk>/edit/", deals.DealUpdateView.as_view(), name="deal_update"),
    path("deals/<int:pk>/move-stage/", deals.DealMoveStageView.as_view(), name="deal_move_stage"),

    # Tasks
    path("tasks/", activities.TaskListView.as_view(), name="task_list"),
    path("tasks/<int:pk>/complete/", activities.TaskCompleteView.as_view(), name="task_complete"),

    # Support (Ticketing)
    path("tickets/", support.TicketListView.as_view(), name="ticket_list"),
    path("tickets/new/", support.TicketCreateView.as_view(), name="ticket_create"),
    path("tickets/<int:pk>/", support.TicketDetailView.as_view(), name="ticket_detail"),
    path("tickets/<int:pk>/edit/", support.TicketUpdateView.as_view(), name="ticket_update"),
    path("tickets/<int:pk>/resolve/", support.TicketResolveView.as_view(), name="ticket_resolve"),
    path("tickets/<int:pk>/close/", support.TicketCloseView.as_view(), name="ticket_close"),
    path("tickets/<int:pk>/comment/", support.TicketAddCommentView.as_view(), name="ticket_add_comment"),

    # Marketing (Campaigns)
    path("campaigns/", marketing.CampaignListView.as_view(), name="campaign_list"),
    path("campaigns/new/", marketing.CampaignCreateView.as_view(), name="campaign_create"),
    path("campaigns/<int:pk>/", marketing.CampaignDetailView.as_view(), name="campaign_detail"),
    path("campaigns/<int:pk>/edit/", marketing.CampaignUpdateView.as_view(), name="campaign_update"),

    # Billing (Quotes)
    path("quotes/", billing.QuoteListView.as_view(), name="quote_list"),
    path("quotes/new/", billing.QuoteCreateView.as_view(), name="quote_create"),
    path("quotes/<int:pk>/", billing.QuoteDetailView.as_view(), name="quote_detail"),
    path("quotes/<int:pk>/edit/", billing.QuoteUpdateView.as_view(), name="quote_update"),
    path("quotes/<int:pk>/line-items/add/", billing.QuoteAddLineItemView.as_view(), name="quote_add_line_item"),
    path("quotes/<int:pk>/send/", billing.QuoteSendView.as_view(), name="quote_send"),
    path("quotes/<int:pk>/accept/", billing.QuoteAcceptView.as_view(), name="quote_accept"),
    path("quotes/<int:pk>/reject/", billing.QuoteRejectView.as_view(), name="quote_reject"),

    # Documents
    path("documents/", documents.DocumentListView.as_view(), name="document_list"),
    path("documents/upload/", documents.DocumentUploadView.as_view(), name="document_upload"),
    path("documents/<int:pk>/delete/", documents.DocumentDeleteView.as_view(), name="document_delete"),

    # Notifications
    path("notifications/", notifications.NotificationListView.as_view(), name="notification_list"),
    path("notifications/<int:pk>/read/", notifications.NotificationMarkReadView.as_view(), name="notification_mark_read"),
    path("notifications/mark-all-read/", notifications.NotificationMarkAllReadView.as_view(), name="notification_mark_all_read"),

    # Automation (Workflow Engine)
    path("automation/", automation.WorkflowRuleListView.as_view(), name="workflow_rule_list"),
    path("automation/new/", automation.WorkflowRuleCreateView.as_view(), name="workflow_rule_create"),
    path("automation/<int:pk>/", automation.WorkflowRuleDetailView.as_view(), name="workflow_rule_detail"),
    path("automation/<int:pk>/edit/", automation.WorkflowRuleUpdateView.as_view(), name="workflow_rule_update"),
    path("automation/<int:pk>/toggle/", automation.WorkflowRuleToggleView.as_view(), name="workflow_rule_toggle"),

    # Audit Log (read-only)
    path("audit-log/", audit.AuditLogListView.as_view(), name="audit_log_list"),
    path("audit-log/<int:pk>/", audit.AuditLogDetailView.as_view(), name="audit_log_detail"),

    # Integrations (Webhooks)
    path("webhooks/", integrations.WebhookEndpointListView.as_view(), name="webhook_list"),
    path("webhooks/new/", integrations.WebhookEndpointCreateView.as_view(), name="webhook_create"),
    path("webhooks/<int:pk>/", integrations.WebhookEndpointDetailView.as_view(), name="webhook_detail"),
    path("webhooks/<int:pk>/edit/", integrations.WebhookEndpointUpdateView.as_view(), name="webhook_update"),
    path("webhooks/<int:pk>/toggle/", integrations.WebhookEndpointToggleView.as_view(), name="webhook_toggle"),

    # Inbox (Communication Hub)
    path("inbox/", inbox.CommunicationLogListView.as_view(), name="communication_list"),
    path("inbox/new/", inbox.CommunicationLogCreateView.as_view(), name="communication_create"),

    # Reports
    path("reports/", reports.SavedReportListView.as_view(), name="report_list"),
    path("reports/new/", reports.SavedReportCreateView.as_view(), name="report_create"),
    path("reports/<int:pk>/", reports.SavedReportDetailView.as_view(), name="report_detail"),

    # Import / Export
    path("imports/", data_tools.ImportJobListView.as_view(), name="import_job_list"),
    path("imports/new/", data_tools.ImportJobCreateView.as_view(), name="import_job_create"),
    path("imports/<int:pk>/", data_tools.ImportJobDetailView.as_view(), name="import_job_detail"),

    # Generic quick-add (Notes / Tasks / Activities) attached to any of the 4 parent types
    path("<str:parent_type>/<int:parent_id>/notes/add/", activities.AddNoteView.as_view(), name="note_add"),
    path("<str:parent_type>/<int:parent_id>/tasks/add/", activities.AddTaskView.as_view(), name="task_add"),
    path(
        "<str:parent_type>/<int:parent_id>/activities/add/",
        activities.AddActivityView.as_view(),
        name="activity_add",
    ),
]
