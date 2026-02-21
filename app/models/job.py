from typing import Optional

class JobModel:
    def __init__(self, title: str, description: Optional[str] = None, status: str = "submitted"):
        self.title = title
        self.description = description
        self.status = status

    def to_dict(self):
        return {
            "title": self.title,
            "description": self.description,
            "status": self.status
        }

