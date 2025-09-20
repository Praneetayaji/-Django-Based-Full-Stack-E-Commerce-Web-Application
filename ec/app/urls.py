from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_view
from .forms import LoginForm, MyPasswordResetForm

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),

    path("category/<slug:val>/", views.CategoryView.as_view(), name="category"),
    path("category-title/<val>/", views.CategoryTitle.as_view(), name="category-title"),

    path("product-detail/<int:pk>/", views.ProductDetail.as_view(), name="product-detail"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("address/", views.address, name="address"),

    path("add-to-cart/<int:prod_id>/", views.add_to_cart, name="add-to-cart"),
    path("cart/", views.show_cart, name="show_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("paymentdone/", views.payment_done, name="paymentdone"),
    path("orders/", views.orders, name="orders"),

    # 👇 new urls
    path("cart/increase/<int:item_id>/", views.increase_quantity, name="increase_quantity"),
    path("cart/decrease/<int:item_id>/", views.decrease_quantity, name="decrease_quantity"),
    path("cart/remove/<int:item_id>/", views.remove_cart_item, name="remove_cart_item"),

    path("registration/", views.CustomerRegistrationView.as_view(), name="customerregistration"),
    path(
        "accounts/login/",
        auth_view.LoginView.as_view(
            template_name="app/login.html",
            authentication_form=LoginForm,
        ),
        name="login",
    ),
    path(
        "password-reset/",
        auth_view.PasswordResetView.as_view(
            template_name="app/password_reset.html",
            form_class=MyPasswordResetForm,
        ),
        name="password_reset",
    ),
    path("wishlist/", views.wishlist, name="wishlist"),
    path("add-to-wishlist/<int:prod_id>/", views.add_to_wishlist, name="add_to_wishlist"),
    path("remove-from-wishlist/<int:item_id>/", views.remove_from_wishlist, name="remove_from_wishlist"),


    path("buy-now/<int:prod_id>/", views.buy_now, name="buy_now"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
