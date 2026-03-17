from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib import messages
from .models import Product, Category, Customer, Order, OrderItem
from .forms import CustomerForm, OrderForm

# Home page - show all products
def product_list(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()
    
    # Filter by category if specified
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    context = {
        'products': products,
        'categories': categories,
        'selected_category': int(category_id) if category_id else None
    }
    return render(request, 'playground/product_list.html', context)

# Product detail page
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, available=True)
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            # Store in session for checkout
            if 'cart' not in request.session:
                request.session['cart'] = []
            
            cart_item = {
                'product_id': product.id,
                'product_name': product.name,
                'quantity': form.cleaned_data['quantity'],
                'price': str(product.price)  # Convert Decimal to string for session
            }
            request.session['cart'].append(cart_item)
            request.session.modified = True
            messages.success(request, f'{product.name} added to cart!')
            return redirect('product_detail', product_id=product.id)
    else:
        form = OrderForm(initial={'product': product})
    
    context = {
        'product': product,
        'form': form
    }
    return render(request, 'playground/product_detail.html', context)

# View cart
def view_cart(request):
    cart = request.session.get('cart', [])
    total = sum(float(item['price']) * item['quantity'] for item in cart)
    
    context = {
        'cart_items': cart,
        'total': total
    }
    return render(request, 'playground/cart.html', context)

# Remove from cart
def remove_from_cart(request, item_index):
    cart = request.session.get('cart', [])
    if 0 <= item_index < len(cart):
        removed_item = cart.pop(item_index)
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, f'{removed_item["product_name"]} removed from cart!')
    return redirect('view_cart')

# Checkout
def checkout(request):
    cart = request.session.get('cart', [])
    if not cart:
        messages.warning(request, 'Your cart is empty!')
        return redirect('product_list')
    
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            # Create or get customer
            customer, created = Customer.objects.get_or_create(
                email=form.cleaned_data['email'],
                defaults={
                    'name': form.cleaned_data['name'],
                    'phone': form.cleaned_data['phone'],
                    'address': form.cleaned_data['address']
                }
            )
            
            # Create order
            order = Order.objects.create(
                customer=customer,
                status='pending'
            )
            
            # Create order items and update stock
            for item in cart:
                product = Product.objects.get(id=item['product_id'])
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item['quantity'],
                    price=float(item['price'])
                )
                # Update stock
                product.stock -= item['quantity']
                product.save()
            
            # Clear cart
            request.session['cart'] = []
            request.session.modified = True
            
            messages.success(request, f'Order #{order.id} placed successfully!')
            return redirect('order_confirmation', order_id=order.id)
    else:
        # Pre-fill form if customer exists in session
        form = CustomerForm()
    
    total = sum(float(item['price']) * item['quantity'] for item in cart)
    context = {
        'form': form,
        'cart_items': cart,
        'total': total
    }
    return render(request, 'playground/checkout.html', context)

# Order confirmation
def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'playground/order_confirmation.html', {'order': order})

# Keep your original say_hello function
def say_hello(request):
    x = 1
    y = 2
    return render(request, 'hello.html', {'name': 'Mosh'})