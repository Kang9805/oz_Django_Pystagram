from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseRedirect, JsonResponse, Http404
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import ListView, CreateView, UpdateView
from django.urls import reverse

from post.forms import PostForm, PostImageFormset, CommentForm
from post.models import Post, Like

User = get_user_model()


"""게시글 목록을 보여주는 제네릭 뷰"""
class PostListView(ListView):

    # 데이터베이스에서 모든 게시글 가져오고, 유저 정보도 미리 불러와 최적화
    queryset = Post.objects.all().select_related('user').prefetch_related('images', 'comments', 'likes')
    template_name = 'post/list.html'
    paginate_by = 5
    ordering = ('-created_at', )

    def get_context_data(self, *args ,**kwargs):
        data = super().get_context_data(*args ,**kwargs)
        data['comment_form'] = CommentForm()
        return data


"""새 게시글 생성하는 뷰(로그인 필요)"""
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    template_name = 'post/form.html'
    form_class = PostForm

    def get_context_data(self, **kwargs): # 폼셋 객체 생성 및 템플릿에 전달
        data = super().get_context_data(**kwargs)
        data['formset'] = PostImageFormset()
        return data

    def form_valid(self, form): # 임시로 폼 저장, 작성자를 현재 유저로 설정
        self.object = form.save(commit=False)
        self.object.user = self.request.user
        self.object.save()

        # 이미지 폼셋 처리하고 저장
        image_formset = PostImageFormset(self.request.POST, self.request.FILES, instance=self.object)
        if image_formset.is_valid():
            image_formset.save()

        return HttpResponseRedirect(reverse('main'))


"""기존 게시글 수정하는 뷰(로그인 필요)"""
class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = Post
    template_name = 'post/form.html'
    form_class = PostForm

    def get_context_data(self, **kwargs): # 기존 이미지 정보를 폼셋에 미리 불러와서 저장
        data = super().get_context_data(**kwargs)
        data['formset'] = PostImageFormset(instance=self.object)
        return data

    def form_valid(self, form): # 게시글 폼 저장
        self.object = form.save()

        # 이미지 폼셋을 처리하고 저장 (추가/수정/삭제)
        image_formset = PostImageFormset(self.request.POST, self.request.FILES, instance=self.object)
        if image_formset.is_valid():
            image_formset.save()

        return HttpResponseRedirect(reverse('main'))

    def get_queryset(self): # 현재 유저가 작성한 게시글만 수정 가능하게 만듬
        queryset = super().get_queryset()
        return queryset.filter(user=self.request.user)


""" 좋아요 토글 핵심 기능 (AJAX API 역할)"""
@csrf_exempt
@login_required()
def toggle_like(request):
    post_pk = request.POST.get('post_pk')
    if not post_pk:
        raise Http404

    post = get_object_or_404(Post, pk=post_pk)
    user = request.user

    like, created = Like.objects.get_or_create(user=user, post=post)

    if not created:
        like.delete()

    return JsonResponse({'created': created})


def search(request):
    search_type = request.GET.get('type') # user, tag
    q = request.GET.get('q', '')

    if search_type in ['user', 'tag'] and q:
        if search_type == 'user':
            object_list = User.objects.filter(nickname__icontains=q)
        else:
            object_list = Post.objects.filter(tags__tag=q)

        context = {
            'object_list': object_list,
        }

        return render(request, f'search/search_{search_type}.html', context)

    return render(request, 'search/search.html')