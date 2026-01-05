class PersonTracker:
    def __init__(self):
        self.next_id = 1
        self.active_ids = set()

    def register(self):
        pid = self.next_id
        self.next_id += 1
        self.active_ids.add(pid)
        return pid

    def deregister(self, pid):
        if pid in self.active_ids:
            self.active_ids.remove(pid)

    def count(self):
        return len(self.active_ids)

