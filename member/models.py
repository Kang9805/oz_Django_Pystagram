from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django_extensions.db.models import TimeStampedModel


class UserManager(BaseUserManager):
    """커스텀 유저 모델을 위한 매니저 (유저 생성, 관리)"""
    def create_user(self, email, password):
        # 이메일과 비밀번호로 일반 유저 생성
        if not email:
            raise ValueError("올바른 이메일을 입력하세요.")

        user = self.model(
            email=self.normalize_email(email),
        )
        user.set_password(password)
        user.is_active = False # 이메일 인증을 위해 기본 비활성화
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password):
        # 슈퍼 유저(관리자) 생성하고 권한 부여
        user = self.create_user(email, password)
        user.is_admin = True
        user.is_active = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    """실제 사용자 정보를 담는 커스텀 유저 모델"""
    email = models.EmailField(
        verbose_name='email',
        unique=True
    )
    is_active = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    nickname = models.CharField('nickname', max_length=20, unique=True)
    # 나를 팔로우 하는 사람이 팔로워
    # 내가 팔로우 하는 사람이 팔로잉
    # User N:N User

    # a <=> b symmetrical True / a => b symmetrical False
    following = models.ManyToManyField(
        'self', symmetrical=False, related_name='followers',
        through='UserFollowing', through_fields=('from_user', 'to_user')
    )

    objects = UserManager()

    USERNAME_FIELD = 'email' # 로그인시 사용할 이메일 필드
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = '유저'
        verbose_name_plural = f'{verbose_name} 목록'

    def get_full_name(self):
        return self.nickname

    def get_short_name(self):
        return self.nickname

    def __str__(self):
        return self.nickname

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True

    @property
    def is_staff(self):
        return self.is_admin

    @property
    def is_superuser(self):
        return self.is_admin

class UserFollowing(TimeStampedModel):
    to_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_following')
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_followers')

    class Meta:
        unique_together = ('to_user', 'from_user')
        # to_user: 1, from_user: 2
        # to_user: 1, from_user: 3
        # to_user: 1, from_user: 4

        # 하지만 to_user: 1, from_user: 2 다시 생성하려고 할때 -> 오류