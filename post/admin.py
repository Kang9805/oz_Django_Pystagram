from django.contrib import admin

from post.models import PostImage, Post


class PostImageInline(admin.TabularInline):
    """Post 모델 관리 페이지에 이미지 첨부"""
    model = PostImage
    fields = ['image']
    extra = 1

@admin.register(Post) # Post 모델을 관리자에 등록, 연결
class PostAdmin(admin.ModelAdmin):
    inlines = [
        PostImageInline,
    ]