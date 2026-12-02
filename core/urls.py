from django.urls import path, re_path

from . import views

app_name = "core"

urlpatterns = [
    # Core pages (converted templates)
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("products/", views.products, name="products"),
    path("products/<slug:slug>/", views.product_detail, name="product-detail"),
    path("services/", views.services, name="services"),
    path("contact/", views.contact, name="contact"),
    path("events-and-seminars/", views.events, name="events"),
    path("our-technology/", views.our_technology, name="our-technology"),
    path(
        "daily-update/",
        views.resource_page,
        {"slug": "daily-update"},
        name="daily-update",
    ),
    path(
        "e-tender-school/",
        views.resource_page,
        {"slug": "e-tender-school"},
        name="e-tender-school",
    ),
    path(
        "e-tender-management/",
        views.resource_page,
        {"slug": "e-tender-management"},
        name="e-tender-management",
    ),
    path(
        "learn-and-education/",
        views.resource_page,
        {"slug": "learn-and-education"},
        name="presentations",
    ),
    # Original-URL aliases (old slugs keep working)
    path("product-information/", views.products, name="products-legacy"),
    path("service-support/", views.services, name="services-legacy"),
    path("contact-us/", views.contact, name="contact-legacy"),
    # Local stubs (real delivery/search configured in later phases)
    path("forms/placeholder/", views.form_placeholder, name="form-placeholder"),
    path("newsletter/subscribe/", views.newsletter_subscribe, name="newsletter-subscribe"),
    path("search/", views.search, name="search"),
    # Registry content pages — must stay last
    re_path(r"^(?P<slug>[a-z0-9][a-z0-9-]{0,99})/$", views.page_detail, name="page-detail"),
]
