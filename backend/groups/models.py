from django.db import models

# Create your models here.

from django.db import models
from django.conf import settings


# 1. 모임
class Group(models.Model):

    class GroupType(models.TextChoices):
        ADMIN = 'ADMIN', '관리자형'
        AUTONOMOUS = 'AUTONOMOUS', '자율형'

    class VoteMethod(models.TextChoices):
        MAJORITY = 'MAJORITY', '과반'
        UNANIMOUS = 'UNANIMOUS', '만장일치'

    class SettlementCycle(models.TextChoices):
        WEEKLY = 'WEEKLY', '주간'
        MONTHLY = 'MONTHLY', '월간'

    groups_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=50)
    description = models.CharField(max_length=500, null=True, blank=True)

    type = models.CharField(
        max_length=20,
        choices=GroupType.choices
    )

    vote_method = models.CharField(
        max_length=20,
        choices=VoteMethod.choices
    )

    settlement_cycle = models.CharField(
        max_length=20,
        choices=SettlementCycle.choices
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
    on_delete=models.PROTECT,
    related_name='created_groups',
    db_column='created_by_user_id'
    )

    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
    on_delete=models.PROTECT,
    related_name='received_group_settlements',
    db_column='receiver_user_id'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'groups'


# 2. 모임 멤버
class GroupMember(models.Model):

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', '관리자'
        MEMBER = 'MEMBER', '일반 멤버'

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', '활동 중'
        LEFT = 'LEFT', '탈퇴'
        KICKED = 'KICKED', '강퇴'

    group_members_id = models.BigAutoField(primary_key=True)

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name='members'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='group_memberships'
    )

    role = models.CharField(max_length=20, choices=Role.choices)
    status = models.CharField(max_length=20, choices=Status.choices)

    joined_at = models.DateTimeField(auto_now_add=True)
    left_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'group_members'
        constraints = [
            models.UniqueConstraint(
                fields=['group', 'user'],
                condition=models.Q(status='ACTIVE'),
                name='unique_active_group_member'
            )
        ]


# 3. 정산 수령자 계좌
class GroupAccount(models.Model):

    group_accounts_id = models.BigAutoField(primary_key=True)

    group = models.OneToOneField(
        Group,
        on_delete=models.CASCADE,
        related_name='account'
    )

    bank_name = models.CharField(max_length=30)
    account_number = models.CharField(max_length=30)
    account_holder = models.CharField(max_length=30)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'group_accounts'


# 4. 초대 코드
class GroupInvite(models.Model):

    group_invites_id = models.BigAutoField(primary_key=True)

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name='invites'
    )

    code = models.CharField(max_length=12, unique=True)
    is_active = models.BooleanField(default=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
    on_delete=models.PROTECT,
    related_name='created_group_invites',
    db_column='created_by_user_id'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'group_invites'


# 5. 모임 유형 전환 제안
class TypeProposal(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', '진행 중'
        APPROVED = 'APPROVED', '승인'
        REJECTED = 'REJECTED', '반려'

    type_proposals_id = models.BigAutoField(primary_key=True)

    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name='type_proposals'
    )

    proposer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='proposed_group_conversions',
        db_column='proposer_user_id'
    )

    candidate_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='candidate_group_conversions'
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'type_proposals'


# 6. 모임 유형 전환 투표
class TypeVote(models.Model):

    class Choice(models.TextChoices):
        AGREE = 'AGREE', '찬성'
        DISAGREE = 'DISAGREE', '반대'

    type_votes_id = models.BigAutoField(primary_key=True)

    proposal = models.ForeignKey(
        TypeProposal,
        on_delete=models.CASCADE,
        related_name='votes'
    )

    voter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='type_votes',
        db_column='voter_user_id'
    )

    choice = models.CharField(max_length=20, choices=Choice.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'type_votes'
        constraints = [
            models.UniqueConstraint(
                fields=['proposal', 'voter'],
                name='unique_type_vote_per_user'
            )
        ]
