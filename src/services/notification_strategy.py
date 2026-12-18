class AllUpdates:
    def include(self, event):
        return True


class RegisteredOnly:
    def include(self, event):
        return bool(event["registered"])


class ClubOnly:
    def include(self, event):
        return bool(event["following"])


def select_strategy(choice):
    if choice == "registered":
        return RegisteredOnly()
    if choice == "clubs":
        return ClubOnly()
    if choice == "all":
        return AllUpdates()
    raise ValueError("Unknown notification preference")
