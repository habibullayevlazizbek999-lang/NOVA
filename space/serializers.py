"""Validation for every write performed by the space modules."""
import re

from rest_framework import serializers

from core.world_content import (
    ARTICLE_IDS,
    BODY_IDS,
    CHALLENGE_IDS,
    FACT_IDS,
    GALAXY_IDS,
    MISSION_IDS,
    TOUR_IDS,
)

from .models import LibraryItem, LearningEvent

EVENT_KEYS = {
    LearningEvent.EventType.BODY: set(BODY_IDS),
    LearningEvent.EventType.MISSION: set(MISSION_IDS),
    LearningEvent.EventType.GALAXY: set(GALAXY_IDS),
    LearningEvent.EventType.ARTICLE: set(ARTICLE_IDS),
    LearningEvent.EventType.TOUR: set(TOUR_IDS),
    LearningEvent.EventType.FACT: set(FACT_IDS),
}

LIBRARY_KEYS = {
    LibraryItem.ItemType.PLANET: set(BODY_IDS),
    LibraryItem.ItemType.MISSION: set(MISSION_IDS),
    LibraryItem.ItemType.ARTICLE: set(ARTICLE_IDS),
    LibraryItem.ItemType.DISCOVERY: set(GALAXY_IDS),
}


class LearningEventCreateSerializer(serializers.Serializer):
    event_type = serializers.ChoiceField(choices=LearningEvent.EventType.choices)
    entry_key = serializers.CharField(max_length=80, trim_whitespace=True)

    def validate(self, attrs):
        allowed = EVENT_KEYS[attrs["event_type"]]
        if attrs["entry_key"] not in allowed:
            raise serializers.ValidationError(
                {"entry_key": "This topic is not part of the NOVA catalog."}
            )
        return attrs


class LibraryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = LibraryItem
        fields = ["id", "item_type", "item_key", "title", "note", "created_at", "updated_at"]
        read_only_fields = fields


class LibraryItemCreateSerializer(serializers.Serializer):
    item_type = serializers.ChoiceField(choices=LibraryItem.ItemType.choices)
    item_key = serializers.CharField(max_length=120, trim_whitespace=True)
    title = serializers.CharField(max_length=160, trim_whitespace=True, required=False, allow_blank=False)
    note = serializers.CharField(max_length=4000, trim_whitespace=True, required=False, allow_blank=True)

    def validate(self, attrs):
        item_type = attrs["item_type"]
        item_key = attrs["item_key"]
        if item_type == LibraryItem.ItemType.NOTE:
            if not re.fullmatch(r"note-[A-Za-z0-9_-]{6,80}", item_key):
                raise serializers.ValidationError({"item_key": "Invalid note identifier."})
            if not attrs.get("title"):
                raise serializers.ValidationError({"title": "A note needs a title."})
            if not attrs.get("note"):
                raise serializers.ValidationError({"note": "A note needs some text."})
        else:
            if item_key not in LIBRARY_KEYS[item_type]:
                raise serializers.ValidationError({"item_key": "This item is not part of the NOVA catalog."})
            attrs["title"] = item_key.replace("-", " ").title()
            attrs["note"] = attrs.get("note", "")
        return attrs


class LibraryItemUpdateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=160, trim_whitespace=True, required=False, allow_blank=False)
    note = serializers.CharField(max_length=4000, trim_whitespace=True, required=False, allow_blank=True)

    def validate(self, attrs):
        if self.instance.item_type != LibraryItem.ItemType.NOTE and "title" in attrs:
            raise serializers.ValidationError({"title": "Only personal notes can be renamed."})
        if not attrs:
            raise serializers.ValidationError("No changes were provided.")
        return attrs


class TourCompletionCreateSerializer(serializers.Serializer):
    tour_id = serializers.CharField(max_length=60, trim_whitespace=True)

    def validate_tour_id(self, value):
        if value not in set(TOUR_IDS):
            raise serializers.ValidationError("Unknown guided tour.")
        return value


class DailyChallengeCreateSerializer(serializers.Serializer):
    challenge_key = serializers.CharField(max_length=60, trim_whitespace=True)

    def validate_challenge_key(self, value):
        if value not in set(CHALLENGE_IDS):
            raise serializers.ValidationError("Unknown daily challenge.")
        return value
