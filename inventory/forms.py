from django import forms
from .models import Incoming, Outgoing, Supply, Product
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

class IncomingForm(forms.ModelForm):
    class Meta:
        model = Incoming
        fields = ['quantity']

class OutgoingForm(forms.ModelForm):
    class Meta:
        model = Outgoing
        fields = ['quantity']

class SupplyForm(forms.ModelForm):
    class Meta:
        model = Supply
        fields = ['quantity', 'supplier_name']

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description']

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=Profile.USER_ROLES, label='Роль')

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 'role')

class UserEditForm(forms.ModelForm):
    role = forms.ChoiceField(choices=Profile.USER_ROLES, widget=forms.HiddenInput())

    class Meta:
        model = User
        fields = ['username', 'email']