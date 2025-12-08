from django.contrib import admin
from .models import PageView, SearchQuery, UserEvent, ConversionFunnel


@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    list_display = ('user', 'page_url', 'job', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__email', 'page_url')


@admin.register(SearchQuery)
class SearchQueryAdmin(admin.ModelAdmin):
    list_display = ('user', 'query', 'results_count', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__email', 'query')


@admin.register(UserEvent)
class UserEventAdmin(admin.ModelAdmin):
    list_display = ('user', 'event_type', 'created_at')
    list_filter = ('event_type', 'created_at')
    search_fields = ('user__email',)


@admin.register(ConversionFunnel)
class ConversionFunnelAdmin(admin.ModelAdmin):
    list_display = ('user', 'current_step', 'signup_date')
    list_filter = ('current_step', 'signup_date')
    search_fields = ('user__email',)
