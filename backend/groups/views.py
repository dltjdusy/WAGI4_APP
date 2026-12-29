from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Group, GroupMember
from .serializers import (
    GroupSerializer,
    GroupMemberSerializer,
    GroupUpdateSerializer,
)


class GroupCreateView(APIView):
    permission_classes = [IsAuthenticated]

    # 내가 가입한 모임 목록 조회
    def get(self, request):
        groups = Group.objects.filter(
            members__user=request.user,
            members__status=GroupMember.Status.ACTIVE,
            deleted_at__isnull=True,
        ).distinct()

        serializer = GroupSerializer(groups, many=True)

        return Response(
            {
                "status": 200,
                "message": "내 모임 목록 조회에 성공했습니다.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    # 모임 생성
    @transaction.atomic
    def post(self, request):
        serializer = GroupSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {
                    "status": 400,
                    "message": "입력값이 올바르지 않습니다.",
                    "data": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        group = serializer.save(
            created_by=request.user,
            receiver=request.user,
        )

        GroupMember.objects.create(
            group=group,
            user=request.user,
            role=GroupMember.Role.ADMIN,
            status=GroupMember.Status.ACTIVE,
        )

        return Response(
            {
                "status": 201,
                "message": "모임이 생성되었습니다.",
                "data": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class GroupDetailView(APIView):
    permission_classes = [IsAuthenticated]

    # 특정 모임 정보 조회
    def get(self, request, group_id):
        group = get_object_or_404(
            Group.objects.filter(
                members__user=request.user,
                members__status=GroupMember.Status.ACTIVE,
                deleted_at__isnull=True,
            ),
            groups_id=group_id,
        )

        serializer = GroupSerializer(group)

        return Response(
            {
                "status": 200,
                "message": "모임 정보 조회에 성공했습니다.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    # 모임 정보 수정
    def patch(self, request, group_id):
        group = get_object_or_404(
            Group.objects.filter(
                members__user=request.user,
                members__status=GroupMember.Status.ACTIVE,
                deleted_at__isnull=True,
            ),
            groups_id=group_id,
        )

        membership = GroupMember.objects.get(
            group=group,
            user=request.user,
            status=GroupMember.Status.ACTIVE,
        )

        if group.type == Group.GroupType.ADMIN:
            can_edit = membership.role == GroupMember.Role.ADMIN
        else:
            can_edit = group.created_by_id == request.user.pk

        if not can_edit:
            return Response(
                {
                    "status": 403,
                    "message": "모임 정보를 수정할 권한이 없습니다.",
                    "data": {},
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = GroupUpdateSerializer(
            group,
            data=request.data,
            partial=True,
        )

        if not serializer.is_valid():
            return Response(
                {
                    "status": 400,
                    "message": "입력값이 올바르지 않습니다.",
                    "data": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()

        return Response(
            {
                "status": 200,
                "message": "모임 정보가 수정되었습니다.",
                "data": GroupSerializer(group).data,
            },
            status=status.HTTP_200_OK,
        )
    def delete(self, request, group_id):
        group = get_object_or_404(
            Group.objects.filter(
                members__user=request.user,
                members__status=GroupMember.Status.ACTIVE,
                deleted_at__isnull=True,
            ),
            groups_id=group_id,
        )

        membership = GroupMember.objects.get(
            group=group,
            user=request.user,
            status=GroupMember.Status.ACTIVE,
        )

        if group.type == Group.GroupType.ADMIN:
            can_delete = membership.role == GroupMember.Role.ADMIN
        else:
            can_delete = group.created_by_id == request.user.pk

        if not can_delete:
            return Response(
                {
                    "status": 403,
                    "message": "모임을 삭제할 권한이 없습니다.",
                    "data": {},
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        group.deleted_at = timezone.now()
        group.save(update_fields=["deleted_at", "updated_at"])

        return Response(
            {
                "status": 200,
                "message": "모임이 삭제되었습니다.",
                "data": {},
            },
            status=status.HTTP_200_OK,
        )


class GroupMemberListView(APIView):
    permission_classes = [IsAuthenticated]

    # 특정 모임의 활동 중인 멤버 조회
    def get(self, request, group_id):
        group = get_object_or_404(
            Group.objects.filter(
                members__user=request.user,
                members__status=GroupMember.Status.ACTIVE,
                deleted_at__isnull=True,
            ),
            groups_id=group_id,
        )

        members = GroupMember.objects.filter(
            group=group,
            status=GroupMember.Status.ACTIVE,
        )

        serializer = GroupMemberSerializer(members, many=True)

        return Response(
            {
                "status": 200,
                "message": "모임 멤버 조회에 성공했습니다.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )