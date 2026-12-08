# apps/users/forms.py
import re
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError

User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=User.ROLE_CHOICES,
        label="Rol en el Sistema",
        widget=forms.Select(attrs={
            'class': 'block w-full px-4 py-3 border border-white/10 rounded-xl leading-5 bg-[#0b0f19] text-white focus:outline-none focus:ring-1 focus:ring-neonGreen focus:border-neonGreen transition-colors'
        })
    )
    phone = forms.CharField(
        required=False,
        label="Teléfono",
        widget=forms.TextInput(attrs={
            'class': 'block w-full px-4 py-3 border border-white/10 rounded-xl leading-5 bg-darkBg/50 text-white placeholder-gray-500 focus:outline-none focus:ring-1 focus:ring-neonGreen focus:border-neonGreen transition-colors',
            'placeholder': '+51 987654321'
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'role', 'phone')

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        username = self.cleaned_data.get('username')

        if not password:
            return password

        if username and username.lower() in password.lower():
            raise ValidationError("La contraseña no puede contener ni parecerse a tu nombre de usuario.")

        if not re.search(r'[A-Za-z]', password) or not re.search(r'\d', password):
            raise ValidationError("La contraseña debe ser combinada (debe incluir letras y números).")

        if len(password) < 8:
            raise ValidationError("La contraseña debe tener al menos 8 caracteres.")

        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            
            # Asignación automática al Grupo correspondiente de Django
            role_to_group_map = {
                'CAJERO': 'Cajero',
                'TECNICO': 'Tecnico',
                'VENDEDOR': 'Vendedor',
                'ADMIN': 'Administrador',
                'GERENTE': 'Gerente',
                'SUPERVISOR': 'Supervisor de Ventas',
                'ALMACEN': 'Almacen',
                'POSTVENTA': 'Postventa y Garantias',
            }
            group_name = role_to_group_map.get(user.role)
            if group_name:
                group, _ = Group.objects.get_or_create(name=group_name)
                user.groups.add(group)
                
        return user


class UserManagementForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
            'phone',
            'is_active',
        )
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, actor=None, **kwargs):
        self.actor = actor
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        if self.actor and self.instance.pk == self.actor.pk:
            if not cleaned_data.get('is_active'):
                self.add_error('is_active', 'No puedes desactivar tu propia cuenta.')
            if cleaned_data.get('role') != self.instance.role:
                self.add_error('role', 'No puedes cambiar tu propio rol.')
        return cleaned_data


class PasswordResetRequestForm(forms.Form):
    identifier = forms.CharField(
        max_length=254,
        label='Usuario o correo electrónico',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'autocomplete': 'username',
            'placeholder': 'tu_usuario o correo@compugeeks.com',
        }),
    )

    def clean_identifier(self):
        return self.cleaned_data['identifier'].strip()