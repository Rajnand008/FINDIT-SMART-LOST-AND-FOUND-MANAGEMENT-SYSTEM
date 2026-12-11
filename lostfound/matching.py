from datetime import timedelta
from .models import Item, Match, Notification


def get_words(item):
    text = (item.name + ' ' + item.description).lower()
    return {word.strip('.,!?') for word in text.split() if len(word) > 3}


def find_matches(item):
    other_type = 'found' if item.report_type == 'lost' else 'lost'
    others = Item.objects.filter(
        report_type=other_type, category=item.category, is_hidden=False,
        status__in=['open', 'possible_match']
    ).exclude(owner=item.owner)

    for other in others:
        lost, found = (item, other) if item.report_type == 'lost' else (other, item)
        if not lost.date <= found.date <= lost.date + timedelta(days=30):
            continue
        same_location = lost.location.lower() == found.location.lower()
        if same_location or get_words(lost) & get_words(found):
            match, created = Match.objects.get_or_create(lost_item=lost, found_item=found)
            if created:
                for owner in (lost.owner, found.owner):
                    Notification.objects.create(user=owner, text=f"Possible match for {lost.name}")
            for matched in (lost, found):
                matched.status = 'possible_match'
                matched.save()