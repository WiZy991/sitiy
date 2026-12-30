from django.urls import path

from .views import FaqListView, HomeContentView, PageDetailView, PageListView, RobotsView, SitemapView

urlpatterns = [
    path("home/", HomeContentView.as_view()),
    path("faq/", FaqListView.as_view()),
    path("pages/", PageListView.as_view()),
    path("pages/<slug:slug>/", PageDetailView.as_view()),
    path("sitemap.xml", SitemapView.as_view()),
    path("robots.txt", RobotsView.as_view()),
]
