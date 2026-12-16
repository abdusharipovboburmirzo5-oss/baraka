from rest_framework import permissions


class IsDonorOrReadOnly(permissions.BasePermission):
    """Oʻqish hamma uchun, oʻzgartirish va oʻchirish faqat eʼlon egasi uchun."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.donor_id == request.user.id
