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
                'ALMACEN': 'Almacen',
            }
            group_name = role_to_group_map.get(user.role)
            if group_name:
                group, _ = Group.objects.get_or_create(name=group_name)
                user.groups.add(group)
                
        return user