from rest_framework import serializers

from .models import Group, GroupMember


class GroupSerializer(serializers.ModelSerializer):
    created_by_user_id = serializers.IntegerField(
        source="created_by_id",
        read_only=True,
    )
    receiver_user_id = serializers.IntegerField(
        source="receiver_id",
        read_only=True,
    )

    class Meta:
        model = Group
        fields = [
            "groups_id",
            "name",
            "description",
            "type",
            "vote_method",
            "settlement_cycle",
            "created_by_user_id",
            "receiver_user_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "groups_id",
            "created_at",
            "updated_at",
        ]


class GroupMemberSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(read_only=True)
    nickname = serializers.CharField(
        source="user.nickname",
        read_only=True,
    )

    class Meta:
        model = GroupMember
        fields = [
            "group_members_id",
            "user_id",
            "nickname",
            "role",
            "status",
            "joined_at",
        ]
        read_only_fields = fields


class GroupUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = [
            "name",
            "description",
            "vote_method",
            "settlement_cycle",
        ]