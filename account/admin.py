from django.contrib import admin
from account.models import User, UserProfile

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'username', 'email', 'is_online', 'last_seen', 'created_at']
    list_filter = ['is_online', 'created_at']
    search_fields = ['username', 'email']
    readonly_fields = ['last_seen', 'created_at', 'updated_at']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'phone']
    search_fields = ['user__username', 'phone']

