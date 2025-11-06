from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.db import models
from django.db.models import Sum, F, ExpressionWrapper, IntegerField
from .models import Product, Incoming, Outgoing, Supply
from .forms import IncomingForm, OutgoingForm, SupplyForm, ProductForm, UserRegisterForm, UserEditForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib.auth.decorators import user_passes_test

def handle_transaction(request, product, form_class, redirect_url, template_name, context_extra=None):
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.product = product
            transaction.save()
            return redirect(redirect_url)
    else:
        form = form_class()
    context = {'form': form, 'product': product}
    if context_extra:
        context.update(context_extra)
    return render(request, template_name, context)

@login_required
def product_list(request):
    products = Product.objects.annotate(
        stock=ExpressionWrapper(
            Sum('incoming__quantity') - Sum('outgoing__quantity'),
            output_field=IntegerField()
        )
    )
    for product in products:
        if product.stock is None:
            product.stock = 0
    return render(request, 'inventory/product_list.html', {'products': products})

@login_required
def add_incoming(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return handle_transaction(request, product, IncomingForm, 'product_list', 'inventory/add_transaction.html', {'type': 'Приход'})

@login_required
def add_outgoing(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return handle_transaction(request, product, OutgoingForm, 'product_list', 'inventory/add_transaction.html', {'type': 'Расход'})

@login_required
def add_supply(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return handle_transaction(request, product, SupplyForm, 'product_list', 'inventory/add_supply.html')

def get_product_report_data(product):
    stock = product.get_stock()
    total_incoming = product.incoming.aggregate(models.Sum('quantity'))['quantity__sum'] or 0
    total_supply = product.supplies.aggregate(models.Sum('quantity'))['quantity__sum'] or 0
    total_outgoing = product.outgoing.aggregate(models.Sum('quantity'))['quantity__sum'] or 0
    return {
        'product': product,
        'stock': stock,
        'total_incoming': total_incoming,
        'total_supply': total_supply,
        'total_outgoing': total_outgoing,
    }

@login_required
def report(request):
    products = Product.objects.all()
    report_data = [get_product_report_data(p) for p in products]
    return render(request, 'inventory/report.html', {'report_data': report_data})

@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Добавить товар'})

@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Редактировать товар'})

@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        return redirect('product_list')
    return render(request, 'inventory/product_confirm_delete.html', {'product': product})

#@user_passes_test(lambda u: hasattr(u, 'profile') and u.profile.role == 'admin')
def user_list(request):
    users = User.objects.select_related('profile').all()
    form = UserRegisterForm()
    return render(request, 'users/add_user.html', {'users': users, 'form': form})

#@user_passes_test(lambda u: hasattr(u, 'profile') and u.profile.role == 'admin')
def add_user(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data['role']
            user.profile.role = role
            user.profile.save()
            return redirect('user_list')
    return redirect('users/user_list')

#@user_passes_test(lambda u: hasattr(u, 'profile') and u.profile.role == 'admin')
def edit_user(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            user.profile.role = request.POST.get('role', user.profile.role)
            user.profile.save()
            return redirect('users/user_list')
    else:
        initial = {'role': user.profile.role}
        form = UserEditForm(instance=user, initial=initial)
    return render(request, 'users/edit_user.html', {'form': form, 'user': user})

#@user_passes_test(lambda u: hasattr(u, 'profile') and u.profile.role == 'admin')
def delete_user(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        user.delete()
        return redirect('user_list')
    return render(request, 'users/confirm_delete.html', {'user': user})