from dataclasses import dataclass, field

@dataclass
class AttendanceRecord:
    matricule: str
    etablissement: str

    entries: int = 0
    exits: int = 0
    late: int = 0

    def update(self, event_type, status):
        if event_type == "entry":
            self.entries += 1
        elif event_type == "exit":
            self.exits += 1

        if status == "late-accepted":
            self.late += 1

    def to_dict(self):
        return {
            "matricule": self.matricule,
            "etablissement": self.etablissement,
            "entries": self.entries,
            "exits": self.exits,
            "late_events": self.late,
        }


class AttendanceSystem:
    def __init__(self):
        self.records = {}

    def process(self, event, status):
        key = event.matricule

        if key not in self.records:
            self.records[key] = AttendanceRecord(
                matricule=event.matricule,
                etablissement=event.etablissement
            )

        self.records[key].update(event.event_type, status)