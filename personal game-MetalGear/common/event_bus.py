class EventBus:
    def __init__(self):
        self.subs = {}

    def subscribe(self, event_name, callback):
        if event_name not in self.subs:
            self.subs[event_name] = []
        self.subs[event_name].append(callback)

    def emit(self, event_name, *args, **kwargs):
        for cb in self.subs.get(event_name, []):
            cb(*args, **kwargs)
