# apps/users/views.py
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.db.models.deletion import ProtectedError, RestrictedError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .decorators import module_access_required
from .forms import (
    CustomUserCreationForm,
    PasswordResetRequestForm,
    UserManagementForm,
)
from .models import PasswordResetRequest

User = get_user_model()

@module_access_required('user_management')
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"¡Usuario {user.username} registrado correctamente como {user.get_role_display()}!")
            return redirect('users:user_list')
        else:
            messages.error(request, "Por favor corrige los errores de seguridad señalados abajo.")
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@module_access_required('user_management')
def user_list_view(request):
    search_query = request.GET.get('q', '').strip()
    users = User.objects.filter(is_superuser=False)
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
        )

    return render(request, 'users/user_list.html', {
        'users': users.order_by('username'),
        'search_query': search_query,
        'password_reset_requests': PasswordResetRequest.objects.filter(
            status='PENDING'
        ).select_related('requested_user'),
    })


@module_access_required('user_management')
def user_edit_view(request, user_id):
    user = get_object_or_404(User, pk=user_id, is_superuser=False)
    form = UserManagementForm(
        request.POST or None,
        instance=user,
        actor=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        new_role = form.cleaned_data['role']
        remains_active_admin = (
            user.role == 'ADMIN'
            and user.is_active
            and (new_role != 'ADMIN' or not form.cleaned_data['is_active'])
        )
        if remains_active_admin and not User.objects.filter(
            role='ADMIN',
            is_active=True,
        ).exclude(pk=user.pk).exists():
            form.add_error(
                None,
                'Debe quedar al menos un administrador activo.',
            )
        else:
            form.save()
            messages.success(request, f"Se actualizaron los datos de {user.username}.")
            return redirect('users:user_list')

    return render(request, 'users/user_form.html', {
        'form': form,
        'managed_user': user,
    })


@module_access_required('user_management')
@require_http_methods(['GET', 'POST'])
def user_delete_view(request, user_id):
    user = get_object_or_404(User, pk=user_id, is_superuser=False)
    if request.method == 'POST':
        if user.pk == request.user.pk:
            messages.error(request, 'No puedes eliminar tu propia cuenta.')
            return redirect('users:user_list')

        if user.role == 'ADMIN' and user.is_active and not User.objects.filter(
            role='ADMIN',
            is_active=True,
        ).exclude(pk=user.pk).exists():
            messages.error(
                request,
                'No puedes eliminar al último administrador activo.',
            )
            return redirect('users:user_list')

        try:
            username = user.username
            user.delete()
        except (ProtectedError, RestrictedError):
            messages.error(
                request,
                'Esta cuenta tiene ventas asociadas y no se puede eliminar. '
                'Desactívala para conservar el historial.',
            )
        else:
            messages.success(request, f"Se eliminó la cuenta {username}.")
        return redirect('users:user_list')

    return render(request, 'users/user_confirm_delete.html', {
        'managed_user': user,
    })


@module_access_required('user_management')
def user_password_view(request, user_id):
    user = get_object_or_404(User, pk=user_id, is_superuser=False)
    reset_request = None
    reset_request_id = request.GET.get('request_id') or request.POST.get('request_id')
    if reset_request_id:
        reset_request = get_object_or_404(
            PasswordResetRequest,
            pk=reset_request_id,
            status='PENDING',
        )
        if reset_request.requested_user_id not in (None, user.pk):
            raise PermissionDenied

    form = SetPasswordForm(user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        if reset_request:
            reset_request.status = 'RESOLVED'
            reset_request.resolved_by = request.user
            reset_request.resolved_at = timezone.now()
            reset_request.save(
                update_fields=('status', 'resolved_by', 'resolved_at')
            )
        messages.success(request, f"Se cambió la contraseña de {user.username}.")
        return redirect('users:user_list')

    return render(request, 'users/user_password_form.html', {
        'form': form,
        'managed_user': user,
        'reset_request': reset_request,
    })


@require_http_methods(['GET', 'POST'])
def password_reset_request_view(request):
    form = PasswordResetRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        remote_address = request.META.get('REMOTE_ADDR', 'unknown')
        cache_key = f'password-reset-request:{remote_address}'
        if cache.add(cache_key, True, timeout=60):
            identifier = form.cleaned_data['identifier']
            requested_user = User.objects.filter(
                is_superuser=False,
            ).filter(
                Q(username__iexact=identifier) | Q(email__iexact=identifier)
            ).first()
            PasswordResetRequest.objects.create(
                identifier=identifier,
                requested_user=requested_user,
            )
        messages.success(
            request,
            'Si la cuenta existe, el administrador revisará la solicitud y '
            'te indicará cómo continuar.',
        )
        return redirect('users:password_reset_request')

    return render(request, 'registration/password_reset_request.html', {
        'form': form,
    })


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('catalog:product_list')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('users:login')