from django.forms import inlineformset_factory

from post.models import Post, PostImage, Comment
from utils.forms import BootstrapModelForm

"""게시글(Post)의 본문(content)을 입력받는 폼"""
class PostForm(BootstrapModelForm):
    class Meta:
        model = Post
        fields = ('content', )


"""게시글에 첨부될 이미지 하나를 입력받는 폼"""
class PostImageForm(BootstrapModelForm):
    class Meta:
        model = PostImage
        fields = ('image', )
# 이미지 폼셋 정의
PostImageFormset = inlineformset_factory(Post, PostImage, form=PostImageForm, extra=1, can_delete=True)


"""댓글의 내용을 입력받는 폼"""
class CommentForm(BootstrapModelForm):
    class Meta:
        model = Comment
        fields = ('content', )
