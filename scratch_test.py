from nodes import intent_classifier
from graph import route_by_intent
s = {'user_request': 'Book the 10:30 slot'}
s.update(intent_classifier(s))
print(f"Intent: {s.get('intent')}")
print(f"Next Route: {route_by_intent(s)}")
