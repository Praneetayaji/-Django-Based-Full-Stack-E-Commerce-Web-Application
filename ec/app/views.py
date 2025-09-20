from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Product, Customer, Cart
from .forms import CustomerRegistrationForm, CustomerProfileForm
import razorpay
from django.db.models import Q 
from django.conf import settings
from .models import Customer, Cart, OrderPlaced, Payment
from .models import Wishlist



def home(request):
    products = Product.objects.all()
    return render(request, "app/home.html", {'products': products})

def about(request):
    return render(request, "app/about.html")

def contact(request):
    return render(request, "app/contact.html")



class CategoryView(View):
    def get(self, request, val):
        product = Product.objects.filter(category=val)
        title = Product.objects.filter(category=val).values('title').distinct()
        return render(request, "app/category.html", {'product': product, 'title': title})


class CategoryTitle(View):
    def get(self, request, val):
        products = Product.objects.filter(title=val)
        if products.exists():
            category = products.first().category
            titles = Product.objects.filter(category=category).values('title').distinct()
        else:
            titles = []
        return render(request, "app/category.html", {'product': products, 'title': titles})



class ProductDetail(View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        return render(request, "app/productdetail.html", {'product': product})



class CustomerRegistrationView(View):
    def get(self, request):
        form = CustomerRegistrationForm()
        return render(request, 'app/customerregistration.html', {'form': form})

    def post(self, request):
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Congratulations! User registered successfully")
            return redirect('home')
        messages.warning(request, "Invalid input data")
        return render(request, 'app/customerregistration.html', {'form': form})



class ProfileView(View):
    def get(self, request):
        form = CustomerProfileForm()
        return render(request, 'app/profile.html', {'form': form})

    def post(self, request):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            reg = Customer(
                user=request.user,
                name=form.cleaned_data['name'],
                locality=form.cleaned_data['locality'],
                city=form.cleaned_data['city'],
                mobile=form.cleaned_data['mobile'],
                state=form.cleaned_data['state'],
                zipcode=form.cleaned_data['zipcode']
            )
            reg.save()
            messages.success(request, "Profile Saved Successfully")
            return redirect('profile')
        messages.warning(request, "Invalid input data")
        return render(request, 'app/profile.html', {'form': form})



def address(request):
    add = Customer.objects.filter(user=request.user)
    return render(request, 'app/address.html', {'add': add})



@login_required
def add_to_cart(request, prod_id):
    user = request.user
    product = get_object_or_404(Product, id=prod_id)

    
    
    cart_item, created = Cart.objects.get_or_create(user=user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('show_cart')  # use URL name instead of hardcoded path

def show_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    total_price = sum(item.total_cost for item in cart_items)

    return render(request, "app/show_cart.html", {
        "cart_items": cart_items,
        "total_price": total_price,
    })


@login_required
def checkout(request):
    user = request.user
    cart_items = Cart.objects.filter(user=user)

    
    total_amount = sum(item.quantity * item.product.discounted_price for item in cart_items)

    
    razoramount = int(total_amount * 100)

    
    client = razorpay.Client(auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET))
    data = {"amount": razoramount, "currency": "INR", "receipt": "order_rcptid_12"}
    payment_response = client.order.create(data=data)
    print(payment_response)
    # Example response:
    # {'amount': 57500, 'amount_due': 57500, 'amount_paid': 0, 'attempts': 0,
    #  'created_at': 1756401343, 'currency': 'INR', 'entity': 'order',
    #  'id': 'order_RApjpqkf2BQizQ', 'notes': [], 'offer_id': None,
    #  'receipt': 'order_rcptid_12', 'status': 'created'}

    order_id = payment_response['id']
    order_status = payment_response['status']
    if order_status == 'created':
        payment = Payment(
            user=user,
            amount=total_amount,  # ✅ fixed typo
            razorpay_order_id=order_id,
            razorpay_payment_status=order_status
        )
        payment.save()

    
    addresses = Customer.objects.filter(user=user)

    return render(request, "app/checkout.html", {
        "cart_items": cart_items,
        "total_amount": total_amount,
        "addresses": addresses,
        "order_id": order_id,  # pass Razorpay order_id to template
        "razorpay_merchant_key": settings.RAZOR_KEY_ID,
        "razoramount": razoramount
    })

def payment_done(request):
    
    order_id = request.GET.get('order_id')
    payment_id = request.GET.get('payment_id')
    cust_id = request.GET.get('cust_id')

    user = request.user
    customer = Customer.objects.get(id=cust_id)

    
    payment = Payment.objects.get(razorpay_order_id=order_id)
    payment.razorpay_payment_id = payment_id
    payment.paid = True
    payment.save()

    
    cart_items = Cart.objects.filter(user=user)
    for c in cart_items:
        OrderPlaced.objects.create(
            user=user,
            customer=customer,
            product=c.product,
            quantity=c.quantity,
            payment=payment
        )
        c.delete()  

    return redirect("orders")   


@login_required
def orders(request):
    orders = OrderPlaced.objects.filter(user=request.user).order_by('-ordered_date')
    return render(request, "app/orders.html", {"orders": orders})

@login_required
def increase_quantity(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    item.quantity += 1
    item.save()
    return redirect("show_cart")

@login_required
def decrease_quantity(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()  # remove item if quantity is 0
    return redirect("show_cart")

@login_required
def remove_cart_item(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    item.delete()
    return redirect("show_cart")

@login_required
def wishlist(request):
    items = Wishlist.objects.filter(user=request.user)
    return render(request, "app/wishlist.html", {"wishlist_items": items})

@login_required
def add_to_wishlist(request, prod_id):
    product = get_object_or_404(Product, id=prod_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    return redirect("wishlist")

@login_required
def remove_from_wishlist(request, item_id):
    item = get_object_or_404(Wishlist, id=item_id, user=request.user)
    item.delete()
    return redirect("wishlist")



@login_required
def buy_now(request, prod_id):
    product = get_object_or_404(Product, id=prod_id)

    # Temporary: simulate checkout page with single product
    context = {
        "product": product,
        "total_price": product.discounted_price
    }
    return render(request, "app/buynow.html", context)