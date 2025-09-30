from django.contrib.auth import get_user_model, login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core import signing
from django.core.signing import TimestampSigner, SignatureExpired
from django.http import HttpResponseRedirect, Http404
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import FormView, DetailView
from django.urls import reverse

from member.forms import SignupForm, LoginForm
from member.models import UserFollowing
from utils.email import send_email
from django.conf import settings

User = get_user_model()

class SignupView(FormView):
    """회원가입 폼과 제출을 처리하는 뷰"""
    template_name = 'auth/signup.html'
    form_class = SignupForm

    def form_valid(self, form):
        # 폼 데이터가 유효할 때, 유저를 생성, 이메일 인증 링크 발송
        user = form.save()
        signer = TimestampSigner()
        signed_user_email = signer.sign(user.email)
        signer_dump = signing.dumps(signed_user_email)

        # 이메일 인증 링크 URL 생성
        # http://localhost:8000/verify/?code=asdfsdfsdf
        url = f'{self.request.scheme}://{self.request.META["HTTP_HOST"]}/verify/?code={signer_dump}'
        if settings.DEBUG:
            print(url)
        else:
            subject = '[Pystagram]이메일 인증을 완료해주세요'
            message = f'다음 링크를 클릭해주세요. <br><a href="{url}">{url}</a>'

            send_email(subject, message, user.email)


        # 가입 완료 페이지 렌더링
        return render(
            self.request,
            template_name='auth/signup_done.html',
            context={'user': user}
        )
def verify_email(request):
    """이메일 인증 링크를 통해 유저를 활성화하는 뷰"""
    code = request.GET.get('code', '')
    # None => ''

    signer = TimestampSigner()
    try:
        # 서명된 토큰을 디코딩하고 유효성 및 만료 시간 검사
        decoded_user_email = signing.loads(code)
        email = signer.unsign(decoded_user_email, max_age=60 * 30)
    except (TypeError, SignatureExpired):
        # 만약 유효하지 않거나 만료된 경우 오류 페이지 렌더링
        return render(request, 'auth/not_verified.html')

    # 유저를 찾아 is_active = True로 변경
    user = get_object_or_404(User, email=email, is_active=False)
    user.is_active = True
    user.save()
    from django.urls import reverse
    return redirect(reverse('login'))
    #return render(request, 'auth/email_verified_done.html', {'user': user})


class LoginView(FormView):
    """로그인 폼과 제출 처리하는 뷰"""
    template_name = 'auth/login.html'
    form_class = LoginForm
    success_url = reverse_lazy('main')

    def form_valid(self, form):
        user = form.user
        login(self.request, user)

        next_page = self.request.GET.get('next')
        if next_page:
            return HttpResponseRedirect(next_page)

        return HttpResponseRedirect(self.get_success_url())


class UserProfileView(DetailView):
    model = User
    template_name = 'profile/detail.html'
    slug_field = 'nickname'
    slug_url_kwarg = 'slug'
    queryset = User.objects.all().prefetch_related('post_set', 'post_set__images', 'following', 'followers')

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            data['is_follow'] = UserFollowing.objects.filter(
                to_user=self.object,
                from_user=self.request.user
            )
        return data


class UserFollowingView(LoginRequiredMixin, View):

    def post(self, *args, **kwargs):
        pk = kwargs.get('pk', 0)
        to_user = get_object_or_404(User, pk=pk)

        if to_user == self.request.user:
            raise Http404

        # 이미 팔로우가 되어있으면 팔로우 취소 => UserFollowing row를 삭제

        following, created = UserFollowing.objects.get_or_create(
            to_user=to_user,
            from_user=self.request.user,
        )
        if not created:
            following.delete()

        return HttpResponseRedirect(
            reverse('profile:detail', kwargs={'slug': to_user.nickname})
        )

        # 안되어있으면 팔로우 시작 => UserFollowing row를 생성





