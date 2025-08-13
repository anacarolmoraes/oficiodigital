from django import forms
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView, UpdateView

from .models import User


class LoginView(FormView):
    """
    View for user login using email and password.
    """
    template_name = 'accounts/login.html'
    form_class = AuthenticationForm
    success_url = reverse_lazy('messaging:inbox')
    
    def form_valid(self, form):
        """Log the user in and redirect to the success URL."""
        username = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password')
        user = authenticate(self.request, username=username, password=password)
        
        if user is not None:
            login(self.request, user)
            messages.success(self.request, f'Bem-vindo(a) de volta, {user.get_short_name()}!')
            return super().form_valid(form)
        else:
            messages.error(self.request, 'Credenciais inválidas. Por favor, tente novamente.')
            return self.form_invalid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Entrar'
        return context


class UserRegistrationForm(forms.ModelForm):
    """Form for user registration."""
    password1 = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput,
        help_text='A senha deve ter pelo menos 8 caracteres.'
    )
    password2 = forms.CharField(
        label='Confirmar senha',
        widget=forms.PasswordInput,
        help_text='Digite a mesma senha novamente para verificação.'
    )
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Este email já está em uso.')
        return email
        
    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('As senhas não conferem.')
        return password2
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class RegisterView(FormView):
    """
    View for new user registration.
    """
    template_name = 'accounts/register.html'
    form_class = UserRegistrationForm
    success_url = reverse_lazy('messaging:inbox')
    
    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, f'Bem-vindo(a) ao OficioDigital, {user.get_short_name()}! Sua conta foi criada com sucesso.')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Cadastre-se'
        return context


class ProfileView(LoginRequiredMixin, TemplateView):
    """
    View for displaying user profile information.
    """
    template_name = 'accounts/profile.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Meu Perfil'
        context['user'] = self.request.user
        return context


class UserSettingsForm(forms.ModelForm):
    """Form for updating user settings."""
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone_number']
        labels = {
            'first_name': 'Nome',
            'last_name': 'Sobrenome',
            'phone_number': 'Telefone',
        }
        help_texts = {
            'phone_number': 'Formato: +55 (11) 99999-9999',
        }


class SettingsView(LoginRequiredMixin, UpdateView):
    """
    View for updating user settings.
    """
    model = User
    form_class = UserSettingsForm
    template_name = 'accounts/settings.html'
    success_url = reverse_lazy('accounts:profile')
    
    def get_object(self, queryset=None):
        return self.request.user
    
    def form_valid(self, form):
        messages.success(self.request, 'Suas informações foram atualizadas com sucesso.')
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Configurações'
        return context
