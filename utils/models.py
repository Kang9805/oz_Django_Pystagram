from django.db import models


class TimestampModel(models.Model):
    """모델 생성 및 수정 시간 자동으로 기록, 다른 모델들이 이 클래스 상속받아 사용"""
    created_at = models.DateTimeField('작성일자', auto_now_add=True) # 최초 생성 시간을 자동으로 기록
    updated_at = models.DateTimeField('수정일자', auto_now=True) # 객체가 수정될 때마다 시간을 자동으로 갱신

    class Meta:
        abstract = True # 실제 데이터베이스 테이블을 만들지 않고 상속용으로 사용